'''
Этот файл определяет перечисление Permission, которое представляет различные разрешения в системе. 
Каждое разрешение связано с определенной строкой, которая описывает действие, которое пользователь может 
выполнять.
'''

from enum import StrEnum


class Permission(StrEnum):
    VIEW_SCHEDULE = "view_schedule"
    VIEW_FILES = "view_files"
    UPLOAD_FILES = "upload_files"
    DELETE_FILES = "delete_files"

    JOIN_QUEUE = "join_queue"
    MANAGE_QUEUE = "manage_queue"

    MANAGE_GROUP = "manage_group"
    GENERATE_STUDENT_CODE = "generate_student_code"

    SEND_GROUP_MAILING = "send_group_mailing"
    SEND_GLOBAL_MAILING = "send_global_mailing"

    MANAGE_USERS = "manage_users"