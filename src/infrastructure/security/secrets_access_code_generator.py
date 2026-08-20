"""Secure access-code generator."""

import secrets

from src.application.ports.security.access_code_generator import (
    AccessCodeGenerator,
)


ACCESS_CODE_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"


class SecretsAccessCodeGenerator(AccessCodeGenerator):
    """Generate readable access codes using cryptographic randomness."""

    def __init__(
        self,
        part_length: int = 4,
        parts_count: int = 2,
    ) -> None:
        if (
            not isinstance(part_length, int)
            or isinstance(part_length, bool)
            or part_length <= 0
        ):
            raise ValueError(
                "part_length должен быть положительным целым числом"
            )

        if (
            not isinstance(parts_count, int)
            or isinstance(parts_count, bool)
            or parts_count <= 0
        ):
            raise ValueError(
                "parts_count должен быть положительным целым числом"
            )

        self.__part_length = part_length
        self.__parts_count = parts_count

    def generate(self) -> str:
        """Generate a random access code separated by hyphens."""

        parts = []

        for _ in range(self.__parts_count):
            part = "".join(
                secrets.choice(ACCESS_CODE_ALPHABET)
                for _ in range(self.__part_length)
            )
            parts.append(part)

        return "-".join(parts)