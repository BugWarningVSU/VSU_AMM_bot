"""Application dependency container."""

from datetime import timedelta

import psycopg

from src.adapters.output.postgres.unit_of_work import (
    PostgresUnitOfWork,
)
from src.application.use_cases.access_codes.generate_student_access_code import (
    GenerateStudentAccessCode,
)
from src.application.use_cases.access_codes.register_student_by_access_code import (
    RegisterStudentByAccessCode,
)
from src.infrastructure.security.hmac_code_hasher import (
    HmacCodeHasher,
)
from src.infrastructure.security.secrets_access_code_generator import (
    SecretsAccessCodeGenerator,
)
from src.infrastructure.time.system_clock import SystemClock


class ApplicationContainer:
    """Create and store application dependencies."""

    def __init__(
        self,
        database_url: str,
        access_code_hmac_secret: str,
    ) -> None:
        if not isinstance(database_url, str) or not database_url.strip():
            raise ValueError(
                "database_url должен быть непустой строкой"
            )

        if (
            not isinstance(access_code_hmac_secret, str)
            or not access_code_hmac_secret.strip()
        ):
            raise ValueError(
                "access_code_hmac_secret должен быть непустой строкой"
            )

        normalized_database_url = database_url.strip()

        def connection_factory():
            return psycopg.connect(
                normalized_database_url
            )

        def unit_of_work_factory():
            return PostgresUnitOfWork(
                connection_factory
            )

        clock = SystemClock()
        code_hasher = HmacCodeHasher(
            access_code_hmac_secret
        )
        code_generator = SecretsAccessCodeGenerator()

        self.generate_student_access_code = (
            GenerateStudentAccessCode(
                unit_of_work_factory=unit_of_work_factory,
                code_generator=code_generator,
                code_hasher=code_hasher,
                clock=clock,
                code_lifetime=timedelta(hours=24),
            )
        )

        self.register_student_by_access_code = (
            RegisterStudentByAccessCode(
                unit_of_work_factory=unit_of_work_factory,
                code_hasher=code_hasher,
                clock=clock,
            )
        )