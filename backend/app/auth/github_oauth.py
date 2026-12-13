"""GitHub App web authorization flow helpers."""

from collections.abc import Mapping
from urllib.parse import urlencode

import httpx
from pydantic import BaseModel, PositiveInt, SecretStr


AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
ACCESS_TOKEN_URL = "https://github.com/login/oauth/access_token"
USER_URL = "https://api.github.com/user"


class GitHubOAuthError(RuntimeError):
    """Raised when GitHub rejects or cannot complete an authorization request."""


class RefreshRejected(GitHubOAuthError):
    """GitHub explicitly rejected the user's refresh token."""


class TokenPair(BaseModel):
    access_token: SecretStr
    refresh_token: SecretStr
    expires_in: PositiveInt
    refresh_token_expires_in: PositiveInt


async def refresh_tokens(refresh_token: str, *, client_id: str, client_secret: str) -> TokenPair:
    """Keep credentials in the request body and upstream error payloads out of logs."""
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(
                ACCESS_TOKEN_URL,
                headers={"Accept": "application/json"},
                data={
                    "grant_type": "refresh_token",
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token,
                },
            )
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError
        if response.status_code in (200, 400, 401, 422) and payload.get("error") in (
            "bad_refresh_token", "invalid_grant"
        ):
            raise RefreshRejected
        response.raise_for_status()
        if payload.get("error"):
            raise ValueError
        pair = TokenPair.model_validate(payload)
        if not pair.access_token or not pair.refresh_token:
            raise ValueError
        return pair
    except (httpx.HTTPError, ValueError):
        raise GitHubOAuthError("GitHub token renewal failed") from None


def authorization_url(client_id: str, state: str, redirect_uri: str) -> str:
    """Create the GitHub authorization URL with a CSRF state and exact callback."""
    query = urlencode({"client_id": client_id, "redirect_uri": redirect_uri, "state": state})
    return f"{AUTHORIZE_URL}?{query}"


async def exchange_code(
    code: str,
    *,
    client_id: str,
    client_secret: str,
    redirect_uri: str,
    http_client: httpx.AsyncClient | None = None,
) -> Mapping[str, object]:
    """Exchange a one-time authorization code for a GitHub user token pair."""
    owns_client = http_client is None
    client = http_client or httpx.AsyncClient(timeout=httpx.Timeout(15.0))
    try:
        response = await client.post(
            ACCESS_TOKEN_URL,
            headers={"Accept": "application/json"},
            data={
                "client_id": client_id,
                "client_secret": client_secret,
                "code": code,
                "redirect_uri": redirect_uri,
            },
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or payload.get("error") or not payload.get("access_token"):
            raise GitHubOAuthError("GitHub did not return an access token")
        return payload
    except (httpx.HTTPError, ValueError) as exc:
        raise GitHubOAuthError("GitHub token exchange failed") from exc
    finally:
        if owns_client:
            await client.aclose()


async def fetch_user(
    access_token: str,
    *,
    http_client: httpx.AsyncClient | None = None,
) -> Mapping[str, object]:
    """Fetch the authenticated GitHub user's public identity fields."""
    owns_client = http_client is None
    client = http_client or httpx.AsyncClient(timeout=httpx.Timeout(15.0))
    try:
        response = await client.get(
            USER_URL,
            headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {access_token}"},
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or not isinstance(payload.get("id"), int) or not payload.get("login"):
            raise GitHubOAuthError("GitHub returned an invalid user profile")
        return payload
    except (httpx.HTTPError, ValueError) as exc:
        raise GitHubOAuthError("GitHub user lookup failed") from exc
    finally:
        if owns_client:
            await client.aclose()
