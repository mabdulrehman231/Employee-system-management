from datetime import date,datetime,time
from models import Employee, Attendance
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from auth import require_role, Role
from schemas import AttendanceResponse
from enums import AttendanceStatus


router=APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)

@router.post("/check-in")
def check_in(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.EMPLOYEE))
):

    employee = current_user

    today = date.today()

    attendance = db.query(Attendance).filter(
        Attendance.employee_id == employee.id,
        Attendance.date == today
    ).first()

    if attendance:
        raise HTTPException(
            status_code=400,
            detail="Already checked in today"
        )

    current_time = datetime.now().time()

    office_time = time(9, 0)      

    if current_time > office_time:
        attendance_status = AttendanceStatus.LATE.value
    else:
        attendance_status = AttendanceStatus.PRESENT.value
    
    attendance = Attendance(
    employee_id=employee.id,
    date=today,
    check_in=datetime.now(),
    status=attendance_status
    )

    db.add(attendance)
    db.commit()
    db.refresh(attendance)

    return attendance

@router.post("/check-out")
def check_out(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.EMPLOYEE))
):

    employee = current_user

    today = date.today()

    attendance = db.query(Attendance).filter(
        Attendance.employee_id == employee.id,
        Attendance.date == today
    ).first()

    if not attendance:
        raise HTTPException(
            status_code=400,
            detail="You haven't checked in today"
        )

    if attendance.check_out:
        raise HTTPException(
            status_code=400,
            detail="Already checked out today"
        )

    attendance.check_out = datetime.now()
    duration = attendance.check_out - attendance.check_in
    attendance.total_hours = round(duration.total_seconds() / 3600, 2)
    db.commit()
    db.refresh(attendance)

    return attendance

@router.get("/my-history", response_model=list[AttendanceResponse])
def my_attendance_history(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.EMPLOYEE))
):

    employee = current_user

    attendance_records = db.query(Attendance).filter(
        Attendance.employee_id == employee.id
    ).all()

    return attendance_records


@router.get("/department")
def department_attendance(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.MANAGER))
):

    manager = current_user

    employees = db.query(Employee).filter(
        Employee.department_id == manager.department_id
    ).all()

    employee_ids = [e.id for e in employees]

    return db.query(Attendance).filter(
        Attendance.employee_id.in_(employee_ids)
    ).all()

@router.get("/all")
def get_all_attendance(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.ADMIN))
):
    return db.query(Attendance).all()

@router.put("/{attendance_id}")
def edit_attendance(
    attendance_id: int,
    check_in: datetime,
    check_out: datetime,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.ADMIN))
):

    attendance = db.query(Attendance).filter(
        Attendance.id == attendance_id
    ).first()

    if not attendance:
        raise HTTPException(
            status_code=404,
            detail="Attendance not found"
        )

    attendance.check_in = check_in
    attendance.check_out = check_out

    duration = check_out - check_in

    attendance.total_hours = round(
        duration.total_seconds() / 3600,
        2
    )

    db.commit()

    return attendance
    

