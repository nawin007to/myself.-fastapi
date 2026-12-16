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

class User(SQLModel,table = True):
    id: int | None = Field(default=None,primary_key=True)
    username: str = Field(unique=True,min_length=1, max_length=40 ,index=True)
    email: str = Field(unique=True,index=True)
    password_hash: str = Field(min_length=1, max_length=255)
    role: str = Field(default="user",max_length=10)
