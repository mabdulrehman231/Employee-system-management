from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from database import get_db
from models import Employee,Department

from schemas import (DepartmentCreate, DepartmentResponse, DepartmentUpdate)

from auth import (require_role, Role)

router=APIRouter(
    prefix="/departments",
    tags=["Departments"]
)

@router.post("/", response_model=DepartmentResponse)
def create_department(
    data: DepartmentCreate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN]))
):
    existing = db.query(Department).filter(Department.name == data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Department with this name already exists"
        )

    if data.manager_id:

        manager = db.query(Employee).filter(
            Employee.id == data.manager_id
        ).first()

        if not manager:
            raise HTTPException(
                status_code=404,
                detail="Manager not found"
            )

        if manager.role != Role.MANAGER.value:
            raise HTTPException(
                status_code=400,
                detail="Selected employee is not a manager"
            )

    department = Department(
        name=data.name,
        description=data.description,
        manager_id=data.manager_id
    )
    db.add(department)
    try:
        db.commit()
        db.refresh(department)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to create department due to database constraint"
        )

    return department


@router.get("/", response_model=list[DepartmentResponse])
def get_departments(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN, Role.MANAGER]))
):
    departments=db.query(Department).all()
    return departments


@router.get("/{department_id}", response_model=DepartmentResponse)
def get_department(
    department_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN, Role.MANAGER]))
):
    department=db.query(Department).filter(Department.id==department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    return department

@router.put("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: int,
    data: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN]))
):
    department=db.query(Department).filter(Department.id==department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    if data.name is not None:
        department.name=data.name
    if data.description is not None:
        department.description=data.description
    if data.manager_id is not None:

        manager = db.query(Employee).filter(
            Employee.id == data.manager_id
        ).first()

        if not manager:
            raise HTTPException(
                status_code=404,
                detail="Manager not found"
            )

        if manager.role != Role.MANAGER.value:
            raise HTTPException(
                status_code=400,
                detail="Selected employee is not a manager"
            )

        department.manager_id = data.manager_id

    db.commit()
    db.refresh(department)
    return department

@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_department(
    department_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN]))
):
    department=db.query(Department).filter(Department.id==department_id).first()
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found"
        )
    db.delete(department)
    db.commit()
    return {"Message": "Department deleted successfully"}