"""Телеграмм ручки для получения кода"""

import asyncio

from aiogram import Router
from aiogram.filters import Command
from aiogram.filters.command import CommandObject
from aiogram.types import Message

from src.application.exceptions import (
    AccessCodeGenerationError,
    AccessCodeNotFoundError,
    InvalidAccessCodeInputError,
    UserAlreadyRegisteredError,
    UserNotFoundError,
)
from src.application.use_cases.access_codes.generate_student_access_code import (
    GenerateStudentAccessCode,
)
from src.application.use_cases.access_codes.register_student_by_access_code import (
    RegisterStudentByAccessCode,
)
from src.domain.exceptions import (
    AccessCodeAlreadyUsedError,
    AccessCodeExpiredError,
    AccessDeniedError,
    InvalidSubgroupError,
)


def create_access_code_router(
    generate_student_access_code: GenerateStudentAccessCode,
    register_student_by_access_code: RegisterStudentByAccessCode,
) -> Router:
    """Create a router for access-code commands."""

    router = Router(name="access_codes")

    @router.message(Command("generate_student_code"))
    async def generate_student_code(
        message: Message,
    ) -> None:
        """Generate a student registration code."""

        telegram_user = message.from_user

        if telegram_user is None:
            await message.answer(
                "Не удалось определить пользователя."
            )
            return

        try:
            raw_code = await asyncio.to_thread(
                generate_student_access_code.execute,
                telegram_user.id,
            )

        except UserNotFoundError:
            await message.answer(
                "Вы ещё не зарегистрированы в системе."
            )
            return

        except AccessDeniedError:
            await message.answer(
                "У вас нет прав для создания кодов регистрации."
            )
            return

        except AccessCodeGenerationError:
            await message.answer(
                "Не удалось создать код регистрации. "
                "Попробуйте позже."
            )
            return

        await message.answer(
            "Код регистрации студента:\n"
            f"<code>{raw_code}</code>\n\n"
            "Передайте его студенту."
        )

    @router.message(Command("register"))
    async def register_student(
        message: Message,
        command: CommandObject,
    ) -> None:
        """Register a student using an access code."""

        telegram_user = message.from_user

        if telegram_user is None:
            await message.answer(
                "Не удалось определить пользователя."
            )
            return

        if command.args is None:
            await message.answer(
                "Укажите код и подгруппу:\n"
                "<code>/register ABCD-EFGH 1</code>"
            )
            return

        arguments = command.args.split()

        if len(arguments) != 2:
            await message.answer(
                "Неверный формат команды.\n"
                "Используйте:\n"
                "<code>/register ABCD-EFGH 1</code>"
            )
            return

        raw_code, subgroup_text = arguments

        try:
            subgroup = int(subgroup_text)
        except ValueError:
            await message.answer(
                "Подгруппа должна быть целым числом."
            )
            return

        try:
            registered_user = await asyncio.to_thread(
                register_student_by_access_code.execute,
                telegram_user.id,
                telegram_user.username,
                raw_code,
                subgroup,
            )

        except AccessCodeNotFoundError:
            await message.answer(
                "Код регистрации не найден."
            )
            return

        except InvalidAccessCodeInputError:
            await message.answer(
                "Код регистрации имеет неверный формат."
            )
            return

        except AccessCodeAlreadyUsedError:
            await message.answer(
                "Этот код уже был использован."
            )
            return

        except AccessCodeExpiredError:
            await message.answer(
                "Срок действия кода истёк."
            )
            return

        except UserAlreadyRegisteredError:
            await message.answer(
                "Вы уже зарегистрированы."
            )
            return

        except InvalidSubgroupError:
            await message.answer(
                "Указана недопустимая подгруппа."
            )
            return

        await message.answer(
            "Регистрация прошла успешно.\n"
            f"Ваша роль: <b>{registered_user.role.value}</b>."
        )

    return router