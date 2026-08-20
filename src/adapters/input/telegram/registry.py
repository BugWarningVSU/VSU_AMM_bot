"""Телеграмм регистрация """

from aiogram import Dispatcher

from src.adapters.input.telegram.handlers.access_code_handlers import (
    create_access_code_router,
)
from src.bootstrap.container import ApplicationContainer


def create_dispatcher(
    container: ApplicationContainer,
) -> Dispatcher:
    """Create a dispatcher and register Telegram routers."""

    dispatcher = Dispatcher()

    access_code_router = create_access_code_router(
        generate_student_access_code=(
            container.generate_student_access_code
        ),
        register_student_by_access_code=(
            container.register_student_by_access_code
        ),
    )
    dispatcher.include_router(
        access_code_router
    )

    return dispatcher