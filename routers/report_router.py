from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from database import get_db
from models import Employee, Attendance, LeaveRequest
from services.report_service import generate_employee_report, generate_attendance_report, generate_leave_report, generate_department_attendance_report, generate_department_leave_report
from auth import require_role, Role

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)

@router.get("/employees", response_class=StreamingResponse)
def download_employee_report(
    db: Session = Depends(get_db),
    user=Depends(require_role(Role.ADMIN))
):
    employees = db.query(Employee).all()
    report_stream = generate_employee_report(employees)
    return StreamingResponse(
        report_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=employee_report.xlsx"}
    )

@router.get("/attendance", response_class=StreamingResponse)
def attendance_report(
    db: Session = Depends(get_db),
    user=Depends(require_role(Role.ADMIN))
):
    attendances = db.query(Attendance).all()
    report_stream = generate_attendance_report(attendances)
    return StreamingResponse(
        report_stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=attendance_report.xlsx"}
    )

@router.get("/leaves")
def leave_report(
    db: Session = Depends(get_db),
    user=Depends(require_role(Role.ADMIN))
):

    leaves = db.query(LeaveRequest).all()

    excel_file = generate_leave_report(leaves)

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=leave_report.xlsx"
        }
    )

@router.get("/department-attendance")
def department_attendance_report(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.MANAGER))
):

    manager = current_user

    if not manager:
        raise HTTPException(
            status_code=404,
            detail="Manager not found"
        )

    attendances = (
        db.query(Attendance)
        .join(Employee)
        .filter(Employee.department_id == manager.department_id)
        .all()
    )

    excel_file = generate_department_attendance_report(attendances)

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=department_attendance.xlsx"
        }
    )

@router.get("/department-leaves")
def department_leave_report(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.MANAGER))
):

    manager = current_user

    if not manager:
        raise HTTPException(
            status_code=404,
            detail="Manager not found"
        )

    leaves = (
        db.query(LeaveRequest)
        .join(Employee)
        .filter(Employee.department_id == manager.department_id)
        .all()
    )

    excel_file = generate_department_leave_report(leaves)

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=department_leave_report.xlsx"
        }
    )
