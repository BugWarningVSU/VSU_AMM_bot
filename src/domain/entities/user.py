'''
Этот модуль содержит определение класса User, который представляет пользователя в системе. Класс User включает 
в себя атрибуты, такие как chat_id, username, role, group, subgroup и newsletter_enabled.

Конструктор
def __init__(self, chat_id:int, username:str | None, role :Role, group: StudentGroup | None=None, subgroup:int | None = None, newsletter_enabled: bool = True,) -> None:
Геттеры
def chat_id(self) -> int:
def username(self) -> str | None:
def role(self) -> Role:
def group(self) -> StudentGroup | None:
def subgroup(self) -> int | None:
def newsletter_enabled(self) -> bool:
Методы для управления рассылкой
def enable_newsletter(self) -> None:
def disable_newsletter(self) -> None:
Методы для изменения роли, группы и подгруппы пользователя
def change_role(self, new_role: Role,  group: StudentGroup | None = None, subgroup: int | None = None) -> None:
def change_group(self, new_group: StudentGroup) -> None:
def change_subgroup(self, new_subgroup: int ) -> None:
'''     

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
        if not isinstance(role, Role):
            raise InvalidUserStateError("Роль должна быть экземпляром класса Role")
        
        if not isinstance(chat_id, int) or chat_id <=0:
            raise InvalidUserStateError("chat_id должен быть положительным числом")
        
        if group is not None and not (isinstance(group, StudentGroup)):
            raise InvalidUserStateError("group должен быть экземпляром класса StudentGroup или None")
        
        if role in GROUP_ROLES:
            if group is None:
                raise InvalidUserStateError("Пользователи с ролью STUDENT или ELDER должны иметь группу")
            if (not isinstance(subgroup, int) or isinstance(subgroup, bool) or not 1 <= subgroup <= 10):
                raise InvalidSubgroupError("subgroup должен быть целым числом от 1 до 10") 
        elif subgroup is not None:
            raise InvalidSubgroupError("Пользователи без роли STUDENT или ELDER не могут иметь подгруппу")
        if username is not None and not isinstance(username, str):
            raise InvalidUserStateError("username должен быть строкой или None")
        if username is not None:
            username = username.strip() or None
        if not isinstance(newsletter_enabled, bool):
            raise InvalidUserStateError("newsletter_enabled должен быть bool")

        self.__chat_id = chat_id
        self.__username = username
        self.__role = role
        self.__group = group
        self.__subgroup = subgroup
        self.__newsletter_enabled = newsletter_enabled

    @property
    def chat_id(self) -> int:
        return self.__chat_id

    @property
    def username(self) -> str | None:
        return self.__username

    @property
    def role(self) -> Role:
        return self.__role

    @property
    def group(self) -> StudentGroup | None:
        return self.__group

    @property
    def subgroup(self) -> int | None:
        return self.__subgroup

    @property
    def newsletter_enabled(self) -> bool:
        return self.__newsletter_enabled
    '''
    Разрешение на получение рассылки
    '''
    def enable_newsletter(self) -> None:
        self.__newsletter_enabled = True
    '''
    Запрет на получение рассылки
    '''
    def disable_newsletter(self) -> None:
        self.__newsletter_enabled = False
    '''
    Изменение роли пользователя'''
    def change_role(self, new_role: Role,  group: StudentGroup | None = None, subgroup: int | None = None) -> None:
        if not isinstance(new_role, Role):
            raise InvalidUserStateError("new_role должен быть экземпляром класса Role")
        if new_role in GROUP_ROLES:
            if not isinstance(group, StudentGroup):
                raise InvalidUserStateError("Пользователи с ролью STUDENT или ELDER должны иметь группу")
            if not isinstance(subgroup, int) or isinstance(subgroup, bool)or not 1 <= subgroup <= 10:
                raise InvalidSubgroupError("new_subgroup должен быть числом от 1 до 10 или None")
        else:
            if group is not None:
                raise InvalidUserStateError("Эта роль не может иметь учебную группу")
            if subgroup is not None:
                raise InvalidSubgroupError("Эта роль не может иметь подгруппу")

        self.__role = new_role
        self.__group = group
        self.__subgroup = subgroup
    '''
    Изменение учебной группы пользователя
    '''
    def change_group(self, new_group: StudentGroup) -> None:
        if self.__role not in GROUP_ROLES:
            raise InvalidUserStateError("Менять группу могут только студент и староста")
        if  not isinstance(new_group, StudentGroup):
            raise InvalidUserStateError("new_group должен быть экземпляром класса StudentGroup")
        self.__group = new_group
    '''
    Изменение подгруппы пользователя
    '''
    def change_subgroup(self, new_subgroup: int ) -> None:
        if self.__role not in GROUP_ROLES:
            raise InvalidSubgroupError("Менять подгруппу могут только студент и староста")
        if not isinstance(new_subgroup, int) or isinstance(new_subgroup, bool)or not 1 <= new_subgroup <= 10:
            raise InvalidSubgroupError("new_subgroup должен быть числом от 1 до 10")
        self.__subgroup = new_subgroup

    def change_username(self,new_username: str | None,) -> None:
        """Change the current Telegram username."""

        if (new_username is not None and not isinstance(new_username, str)):
            raise InvalidUserStateError(
                "new_username должен быть строкой или None"
            )

        if new_username is not None:
            new_username = new_username.strip() or None

        self.__username = new_username
        

        

            