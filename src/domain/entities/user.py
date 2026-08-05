from src.domain.exceptions import (
    InvalidSubgroupError,
    InvalidUserStateError,
)
from src.domain.value_objects.role import Role
from src.domain.value_objects.student_group import StudentGroup

GROUP_ROLES ={
    Role.STUDENT,
    Role.ELDER,
}

class User:
    def __init__(self, chat_id:int, username:str | None, role :Role, group: StudentGroup | None=None, subgroup:int | None = None, newsletter_enabled: bool = True,) -> None:
        if isinstance(role, Role):
            raise InvalidUserStateError("Роль должна быть экземпляром класса Role")
        
        if isinstance(chat_id, int) and chat_id <=0:
            raise InvalidUserStateError("chat_id должен быть положительным числом")
        
        if group is not None and isinstance(group, StudentGroup):
            raise InvalidUserStateError("group должен быть экземпляром класса StudentGroup или None")
        
        if role in GROUP_ROLES:
            if group is None:
                raise InvalidUserStateError("Пользователи с ролью STUDENT или ELDER должны иметь группу")
            if subgroup not in (1,2,3,4,5,6,7,8,9,10):
                raise InvalidSubgroupError("subgroup должен быть числом от 1 до 10")
        elif subgroup is not None:
            raise InvalidUserStateError("Пользователи без роли STUDENT или ELDER не могут иметь подгруппу")
        
        if username is not None and not isinstance(username, str):
            raise InvalidUserStateError("username должен быть строкой или None")

        self.__chat_id = chat_id
        self.__username = username
        self.__role = role
        self.__group = group
        self.__subgroup = subgroup
        self.__newsletter_enabled = newsletter_enabled
        
        
    
            