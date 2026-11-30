from sqlmodel import Field, SQLModel


class Employee(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, index=True)
    age: int = Field(ge=0)
    position: str = Field(min_length=1)
    gender: str | None = None

class SkillEmployee(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    Skill: str = Field(min_length=1, index=True)
    Employee_id: int = Field(foreign_key="employee.id", index=True)
