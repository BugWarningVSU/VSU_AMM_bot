"""Application settings loaded from environment variables."""

import os


class Settings:
    """Store validated application settings."""

    def __init__(
        self,
        telegram_bot_token: str,
        database_url: str,
        access_code_hmac_secret: str,
    ) -> None:
        self.__telegram_bot_token = self.__validate(
            telegram_bot_token,
            "TELEGRAM_BOT_TOKEN",
        )
        self.__database_url = self.__validate(
            database_url,
            "DATABASE_URL",
        )
        self.__access_code_hmac_secret = self.__validate(
            access_code_hmac_secret,
            "ACCESS_CODE_HMAC_SECRET",
        )

    @property
    def telegram_bot_token(self) -> str:
        return self.__telegram_bot_token

    @property
    def database_url(self) -> str:
        return self.__database_url

    @property
    def access_code_hmac_secret(self) -> str:
        return self.__access_code_hmac_secret

    @classmethod
    def from_environment(cls) -> "Settings":
        """Create settings from process environment variables."""

        return cls(
            telegram_bot_token=os.getenv(
                "TELEGRAM_BOT_TOKEN",
                "",
            ),
            database_url=os.getenv(
                "DATABASE_URL",
                "",
            ),
            access_code_hmac_secret=os.getenv(
                "ACCESS_CODE_HMAC_SECRET",
                "",
            ),
        )

    @staticmethod
    def __validate(
        value: str,
        variable_name: str,
    ) -> str:
        if not isinstance(value, str) or not value.strip():
            raise RuntimeError(
                f"Не задана переменная окружения {variable_name}"
            )

        return value.strip()