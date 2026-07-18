from database import get_db
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from models import Employee
from schemas import EmployeeCreate, EmployeeResponse, EmployeeUpdate, EmployeeProfileUpdate,EmployeeListResponse
from auth import require_role, Role, get_current_user, hash_password
from fastapi import Query
from sqlalchemy import or_


router=APIRouter(
    prefix="/employees",
    tags=["Employees"]
)

@router.post("/", response_model=EmployeeResponse)
def create_employee(

    data: EmployeeCreate,

    db: Session = Depends(get_db),

    user=Depends(require_role(Role.ADMIN))

):

    existing = db.query(Employee).filter(
        Employee.email == data.email
    ).first()

    if existing:

        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    existing_employee_id = db.query(Employee).filter(
        Employee.employee_id == data.employee_id).first()

    if existing_employee_id:

        raise HTTPException(
            status_code=400,
            detail="Employee ID already exists"
        )

    employee = Employee(

        employee_id=data.employee_id,

        first_name=data.first_name,

        last_name=data.last_name,

        email=data.email,

        hashed_password=hash_password(data.password),

        phone=data.phone,

        address=data.address,

        dob=data.dob,

        gender=data.gender,

        job_title=data.job_title,

        department_id=data.department_id,

        manager_id=data.manager_id,

        joining_date=data.joining_date,

        status=data.employment_status,

        role=data.role.value

    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee

@router.get("/", response_model=EmployeeListResponse)
def get_employees(

    search: str = Query(None),

    department_id: int = Query(None),

    role: str = Query(None),

    employment_status: str = Query(None),

    sort_by: str = Query("id"),

    order: str = Query("asc"),

    skip: int = 0,

    limit: int = 10,

    db: Session = Depends(get_db),

    current_user: Employee = Depends(require_role([Role.ADMIN, Role.MANAGER]))

):

    query = db.query(Employee).filter(
        Employee.is_deleted == False
    )

    if search:

        query = query.filter(

            or_(

                Employee.first_name.ilike(f"%{search}%"),

                Employee.last_name.ilike(f"%{search}%"),

                Employee.email.ilike(f"%{search}%")

            )

        )

    if department_id:

        query = query.filter(
            Employee.department_id == department_id
        )

    if role:

        query = query.filter(
            Employee.role == role
        )

    if employment_status:
        
        query = query.filter(
            Employee.status == employment_status
        )

    if current_user.role == Role.MANAGER.value:
        if department_id is not None and department_id != current_user.department_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this department"
            )
        query = query.filter(Employee.department_id == current_user.department_id)

    if hasattr(Employee, sort_by):


        column = getattr(Employee, sort_by)

        if order.lower() == "desc":

            query = query.order_by(column.desc())
        else:

            query = query.order_by(column.asc())


        total = query.count()

        employees = query.offset(skip).limit(limit).all()

        return {
            "total": total,
            "page": (skip // limit) + 1,
            "size": limit,
            "items": employees
        }


    

@router.get("/search", response_model=list[EmployeeResponse])
def search_employee(
    name: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN, Role.MANAGER]))
):
    query = db.query(Employee).filter(
        Employee.is_deleted == False,
        or_(
            Employee.first_name.contains(name),
            Employee.last_name.contains(name),
            Employee.email.contains(name)
        )
    )

    if current_user.role == Role.MANAGER.value:
        query = query.filter(Employee.department_id == current_user.department_id)

    return query.all()

@router.get("/department/{department_id}", response_model=list[EmployeeResponse])
def employees_by_department(
    department_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN, Role.MANAGER]))
):
    if current_user.role == Role.MANAGER.value and department_id != current_user.department_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this department"
        )

    return db.query(Employee).filter(
        Employee.department_id == department_id,
        Employee.is_deleted == False
    ).all()

@router.put("/{employee_id}")

def update_employee(

    employee_id: int,

    data: EmployeeUpdate,

    db: Session = Depends(get_db),

    user=Depends(require_role(Role.ADMIN))

):

    employee = db.query(Employee).filter(

        Employee.id == employee_id

    ).first()

    if not employee:

        raise HTTPException(404, "Employee not found")

    for key, value in data.dict(exclude_unset=True).items():

        setattr(employee, key, value)

    db.commit()

    db.refresh(employee)

    return employee

@router.delete("/{employee_id}")

def delete_employee(

    employee_id: int,

    db: Session = Depends(get_db),

    user=Depends(require_role(Role.ADMIN))

):

    employee = db.query(Employee).filter(

        Employee.id == employee_id

    ).first()

    if not employee:

        raise HTTPException(404, "Employee not found")

    employee.is_deleted = True

    db.commit()

    return {

        "message":"Employee deleted successfully"

    }

@router.put("/{employee_id}/status")

def change_status(

    employee_id:int,

    active:bool,

    db:Session=Depends(get_db),

    user=Depends(require_role(Role.ADMIN))

):

    employee=db.query(Employee).filter(

        Employee.id==employee_id

    ).first()

    if not employee:

        raise HTTPException(404,"Employee not found")

    employee.is_active=active

    db.commit()

    return {

        "message":"Status Updated"

    }


@router.put("/me/profile")

def update_profile(

    data:EmployeeProfileUpdate,

    current_user:Employee=Depends(get_current_user),

    db:Session=Depends(get_db)

):

    for key,value in data.dict(exclude_unset=True).items():

        setattr(current_user,key,value)

    db.commit()

    db.refresh(current_user)

    return current_user

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN, Role.MANAGER]))
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.is_deleted == False
    ).first()

    if not employee:
        raise HTTPException(404, "Employee not found")

    if current_user.role == Role.MANAGER.value and employee.department_id != current_user.department_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this employee"
        )

    return employee