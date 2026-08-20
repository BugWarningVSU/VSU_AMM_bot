"""Application entry point."""

import asyncio
import logging

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from src.adapters.input.telegram.registry import (
    create_dispatcher,
)
from src.bootstrap.container import ApplicationContainer
from src.bootstrap.settings import Settings


async def run() -> None:
    """Build and run the Telegram application."""

    settings = Settings.from_environment()

    container = ApplicationContainer(
        database_url=settings.database_url,
        access_code_hmac_secret=(
            settings.access_code_hmac_secret
        ),
    )

    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
        ),
    )

    dispatcher = create_dispatcher(
        container
    )

    try:
        await dispatcher.start_polling(
            bot,
            allowed_updates=(
                dispatcher.resolve_used_update_types()
            ),
        )
    finally:
        await bot.session.close()


def main() -> None:
    """Configure logging and start the application."""

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
    )

    asyncio.run(
        run()
    )


if __name__ == "__main__":
    main()