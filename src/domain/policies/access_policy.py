'''
Этот модуль содержит политику доступа, которая определяет, какие разрешения доступны для каждой роли пользователя 
и предоставляет методы для проверки доступа к определенным действиям на основе роли пользователя.
class AccessPolicy:
    Этот класс реализует политику доступа, определяя, какие разрешения доступны для каждой 
    роли пользователя и предоставляя методы для проверки доступа к определенным действиям на основе роли пользователя.
def permissions_for(self, role: Role) -> frozenset[Permission]:
        Этот метод возвращает множество разрешений, доступных для указанной роли пользователя.
        Если роль не является экземпляром класса Role или не настроена в словаре ROLE_PERMISSIONS, 
        вызывается исключение InvalidUserStateError.
def is_allowed(self, user: User, permission: Permission) -> bool:
        Этот метод проверяет, имеет ли указанный пользователь доступ к определенному разрешению.    
        Если пользователь не является экземпляром класса User или разрешение не является экземпляром класса Permission,
        вызывается исключение InvalidUserStateError.
def require(self, user: User, permission: Permission) -> None: 
        Этот метод проверяет, имеет ли указанный пользователь доступ к определенному разрешению. 
        Если доступ запрещен, вызывается исключение AccessDeniedError с указанием запрещенного разрешения.

'''
from src.domain.entities.user import User
from src.domain.exceptions import (
    AccessDeniedError,
    InvalidUserStateError,
)
from src.domain.value_objects.permission import Permission
from src.domain.value_objects.role import Role

ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.GUEST: frozenset(),
    Role.STUDENT: frozenset(
        {Permission.VIEW_SCHEDULE, Permission.VIEW_FILES, Permission.JOIN_QUEUE}
    ),
    Role.ELDER: frozenset({Permission.VIEW_SCHEDULE, 
                           Permission.VIEW_FILES, 
                           Permission.JOIN_QUEUE, 
                           Permission.MANAGE_QUEUE,
                           Permission.SEND_GROUP_MAILING,
                           Permission.GENERATE_STUDENT_CODE,
                           Permission.DELETE_FILES,
                           Permission.UPLOAD_FILES,
                           Permission.MANAGE_GROUP}),
    Role.EDITOR: frozenset(Permission),
    Role.ADMIN: frozenset(Permission),
    
}

class AccessPolicy:

    def permissions_for(self,role: Role) -> frozenset[Permission]:
        if not isinstance(role, Role):
            raise InvalidUserStateError("role должен быть экземпляром Role")

        if role not in ROLE_PERMISSIONS:
            raise InvalidUserStateError(f"Для роли {role} не настроены разрешения")

        return ROLE_PERMISSIONS[role]

    def is_allowed(self,user: User,permission: Permission) -> bool:
        if not isinstance(user, User):
            raise InvalidUserStateError("user должен быть экземпляром User")

        if not isinstance(permission, Permission):
            raise InvalidUserStateError("permission должен быть экземпляром Permission")

        permissions = self.permissions_for(user.role)

        return permission in permissions

    def require(self,user: User,permission: Permission) -> None:
        if not self.is_allowed(user, permission):
            raise AccessDeniedError(permission)