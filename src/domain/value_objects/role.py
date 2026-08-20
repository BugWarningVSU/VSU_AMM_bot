'''
Этот файл отвечает за перечисление ролей в Боте. 
ADMIN -- имеет полный доступ
STUDENT -- имеет доступ к функция для студентов 
ELDER -- имеет доступ к функциям для старост
GUEST -- имеет доступ к функциям для гостей 
EDITOR -- имеет доступ к функциям для редакторов(надо обдумать это)
'''
from enum import StrEnum

class Role(StrEnum):
    ADMIN = "admin"
    STUDENT = "student"
    ELDER = "elder"
    GUEST = "guest"
    EDITOR = "editor"

