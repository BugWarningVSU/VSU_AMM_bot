'''
Этот файл определяет класс StudentGroup, который представляет группу студентов в учебном заведении.
Класс содержит три атрибута: course (курс), direction (направление) и groupNumber (номер группы).
При создании экземпляра класса StudentGroup, проверяется корректность значений атрибутов

Конструктор 
def __init__(self, course: int, direction: str, groupNumber: str) -> None:
Геттеры
def course(self) -> int:
def direction(self) -> str:
def groupNumber(self) -> str:
Сравнение объектов
def __eq__(self, other):
Хеширование объектов
def __hash__(self):
Представление объекта в виде строки
def __repr__(self) -> str:
'''

from src.domain.exceptions import InvalidStudentGroupError


class StudentGroup:
    def __init__(self, course: int, direction: str, groupNumber: str) -> None:
        if  not (1 <= course <= 5): 
            raise InvalidStudentGroupError("Курс должен быть в диапозоне от 1 до 5")
        
        direction = direction.strip()
        if len(direction) == 0:
            raise InvalidStudentGroupError("Направление не может быть пустым")

        groupNumber = groupNumber.strip()
        if len(groupNumber) == 0:
            raise InvalidStudentGroupError("Номер группы не может быть пустым")

        self.__course = course
        self.__direction = direction
        self.__groupNumber = groupNumber

    @property
    def course(self) -> int:
        return self.__course

    @property
    def direction(self) -> str:
        return self.__direction

    @property
    def groupNumber(self) -> str:
        return self.__groupNumber

    def __eq__(self, other):
        if not isinstance(other, StudentGroup):
            return False
        return (self.course == other.course and
                self.direction == other.direction and
                self.groupNumber == other.groupNumber)

    def __hash__(self):
        return hash((self.course, self.direction, self.groupNumber))

    def __repr__(self) -> str:
        return (
            "StudentGroup("
            f"course={self.course!r}, "
            f"direction={self.direction!r}, "
            f"number={self.groupNumber!r})"
        )

        
