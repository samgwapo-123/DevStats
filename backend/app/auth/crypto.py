"""Fernet encryption helpers for GitHub tokens stored by DevStats."""

from cryptography.fernet import Fernet, InvalidToken


class TokenCipher:
    """Encrypt and decrypt tokens with a URL-safe Fernet key."""

    def __init__(self, key: str) -> None:
        try:
            self._fernet = Fernet(key.encode("ascii"))
        except (ValueError, UnicodeEncodeError) as exc:
            raise ValueError("TOKEN_ENCRYPTION_KEY must be a valid Fernet key") from exc

    def encrypt(self, token: str) -> str:
        """Return the encrypted token as URL-safe text."""
        if not token:
            raise ValueError("Token must not be empty")
        return self._fernet.encrypt(token.encode("utf-8")).decode("ascii")

    def decrypt(self, encrypted_token: str) -> str:
        """Decrypt a token, raising ValueError if it was altered or uses another key."""
        try:
            return self._fernet.decrypt(encrypted_token.encode("ascii")).decode("utf-8")
        except (InvalidToken, UnicodeEncodeError, UnicodeDecodeError) as exc:
            raise ValueError("Encrypted token is invalid or cannot be decrypted") from exc
