"""HMAC-based access-code hasher."""

import hashlib
import hmac

from src.application.ports.security.code_hasher import CodeHasher


MIN_SECRET_LENGTH = 32


class HmacCodeHasher(CodeHasher):
    def __init__(self, secret: str | bytes)  -> None:
        if isinstance(secret, str):
            secret_bytes = secret.encode("utf-8")
        elif isinstance(secret, bytes):
            secret_bytes = secret
        else:
            raise ValueError("секрет должен быть строкой или bytes")

        if len(secret_bytes) < MIN_SECRET_LENGTH:
            raise  ValueError("секрет должен быть меньше 32 байт")

        self.__secret = secret_bytes

    def hash_code(self, raw_code: str) -> str:
        """Return a deterministic HMAC-SHA256 hexadecimal digest."""

        self.__validate_raw_code(raw_code)

        return hmac.new(
            key=self.__secret,
            msg=raw_code.encode("utf-8"),
            digestmod=hashlib.sha256,
        ).hexdigest()

    def verify(
            self,
            raw_code: str,
            code_hash: str,
        ) -> bool:
        """Securely compare a plain code with its stored hash."""

        self.__validate_raw_code(raw_code)

        if not isinstance(code_hash, str):
            raise ValueError(
                "code_hash должен быть строкой"
            )

        expected_hash = self.hash_code(raw_code)

        return hmac.compare_digest(
            expected_hash,
            code_hash,
        )

    @staticmethod
    def __validate_raw_code(raw_code: str) -> None:
        if not isinstance(raw_code, str):
            raise ValueError(
                "raw_code должен быть строкой"
            )

        if not raw_code:
            raise ValueError(
                "raw_code не может быть пустым"
            )
