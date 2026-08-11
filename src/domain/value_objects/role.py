from enum import StrEnum


class Role(StrEnum):
    GUEST = "guest"
    STUDENT = "student"
    ELDER = "elder"
    TEACHER = "teacher"
    EDITOR = "editor"
    ADMIN = "admin"
