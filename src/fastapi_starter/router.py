
from fastapi import APIRouter,HTTPException
from sqlmodel import func, select
from .model import Employee, SkillEmployee
from .database import SessionDep
from .schema import EmployeeCreate,EmployeeResponse,EmployeeSkillResponse,EmployeeUppdate,EmployeeUppdate1
router = APIRouter()


@router.post("/Employee",response_model=EmployeeResponse)
def put_Employee(employee : EmployeeCreate,session:SessionDep):
    data = Employee.model_validate(employee)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data

@router.get("/Employee/skills", response_model=list[EmployeeSkillResponse])
def get_employees_with_skills(session: SessionDep):
    statement = (
        select(
            Employee.id.label("employee_id"),
            Employee.name,
            Employee.position,
            func.group_concat(SkillEmployee.Skill).label("skill"),
        )
        .join(SkillEmployee, Employee.id == SkillEmployee.Employee_id)
        .group_by(Employee.id, Employee.name, Employee.position)
    )
    rows = session.exec(statement).all()
    return [
        EmployeeSkillResponse(
            employee_id=row.employee_id,
            name=row.name,
            position=row.position,
            skill=row.skill,
        )
        for row in rows
    ]


@router.get("/Employee/{emp_id}",response_model=EmployeeResponse)
def get_Employee(emp_id:int,session:SessionDep):
    data = session.get(Employee,emp_id)
    if not data:
        raise HTTPException(status_code=404,detail="Employee not found")
    return data

@router.get("/Employee",response_model=list[EmployeeResponse])
def gets_Employee(session:SessionDep):
    data = session.exec(select(Employee)).all()
    if not data:
        raise HTTPException(status_code=404,detail="Employee not found")
    return data


@router.put("/Employee/{emp_id}",response_model=EmployeeResponse)
def put_Employee(emp_id:int,employee:EmployeeUppdate,session:SessionDep):
    data = session.get(Employee,emp_id)
    if not data:
        raise HTTPException(status_code=404,detail="Employee not found")
    data1 = employee.model_dump(exclude_unset= True)
    data.sqlmodel_update(data1)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data

@router.patch("/Employee/{emp_id}",response_model=EmployeeResponse)
def patch_Employee(emp_id:int,employee:EmployeeUppdate1,session:SessionDep):
    data = session.get(Employee,emp_id)
    if not data:
        raise HTTPException(status_code=404,detail="Employee not found")
    data1 = employee.model_dump()
    data.sqlmodel_update(data1)
    session.add(data)
    session.commit()
    session.refresh(data)
    return data

@router.delete("/Employee/{emp_id}",response_model=EmployeeResponse)
def dalete_Employee(emp_id:int,session:SessionDep):
    data = session.get(Employee,emp_id)
    if not data:
        raise HTTPException(status_code=404,detail="Employee not found")
    session.delete(data)
    session.commit()
    return data
