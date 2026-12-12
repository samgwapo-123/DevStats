from cryptography.fernet import Fernet
import pytest

from app.auth.crypto import TokenCipher


def test_token_cipher_round_trip_and_randomized_ciphertext() -> None:
    cipher = TokenCipher(Fernet.generate_key().decode("ascii"))
    token = "ghu_example_secret_value"

    encrypted = cipher.encrypt(token)

    assert encrypted != token
    assert cipher.decrypt(encrypted) == token
    assert cipher.encrypt(token) != encrypted


def test_token_cipher_rejects_wrong_key_and_tampered_value() -> None:
    first = TokenCipher(Fernet.generate_key().decode("ascii"))
    second = TokenCipher(Fernet.generate_key().decode("ascii"))
    encrypted = first.encrypt("secret")

    with pytest.raises(ValueError):
        second.decrypt(encrypted)
    with pytest.raises(ValueError):
        first.decrypt(encrypted[:-2] + "xx")


def test_token_cipher_rejects_invalid_key_and_empty_token() -> None:
    with pytest.raises(ValueError, match="Fernet key"):
        TokenCipher("not-a-fernet-key")
    cipher = TokenCipher(Fernet.generate_key().decode("ascii"))
    with pytest.raises(ValueError, match="empty"):
        cipher.encrypt("")
