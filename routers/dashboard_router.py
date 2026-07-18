from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from models import Employee,Department,Attendance,LeaveRequest
from auth import require_role,Role,get_current_user
from database import get_db
from schemas import AdminDashboard, ManagerDashboard, EmployeeDashboard
from sqlalchemy import func
from datetime import date,datetime


router=APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get("/admin", response_model=AdminDashboard, status_code=status.HTTP_200_OK)
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_role([Role.ADMIN]))
):
    total_employees = db.query(func.count(Employee.id)).scalar()
    total_departments = db.query(func.count(Department.id)).scalar()
    employees_present = db.query(func.count(Attendance.id)).filter(
        Attendance.date == date.today()
    ).scalar()
    employees_on_leave = db.query(func.count(func.distinct(LeaveRequest.employee_id))).filter(
        LeaveRequest.status == "Approved",
        LeaveRequest.start_date <= date.today(),
        LeaveRequest.end_date >= date.today()
    ).scalar()
    pending_leave_requests = db.query(func.count(LeaveRequest.id)).filter(
        LeaveRequest.status == "Pending"
    ).scalar()

    return {
        "total_employees": total_employees,
        "total_departments": total_departments,
        "employees_present": employees_present,
        "employees_on_leave": employees_on_leave,
        "pending_leave_requests": pending_leave_requests
    }

@router.get("/manager", response_model=ManagerDashboard)
def manager_dashboard(
    db: Session = Depends(get_db),
    user=Depends(require_role(Role.MANAGER))
):

    employees = db.query(Employee).filter(
        Employee.department_id == user.department_id
    ).count()

    present = db.query(Attendance).join(Employee).filter(
        Employee.department_id == user.department_id,
        Attendance.date == date.today()
    ).count()

    pending_leave = db.query(LeaveRequest).join(Employee).filter(
        Employee.department_id == user.department_id,
        LeaveRequest.status == "Pending"
    ).count()

    return {
        "employees_in_department": employees,
        "present_today": present,
        "pending_leave_requests": pending_leave
    }

@router.get("/employee", response_model=EmployeeDashboard)
def employee_dashboard(
    db:Session=Depends(get_db),
    current_user:Employee=Depends(require_role(Role.EMPLOYEE))
):  
    today_record = db.query(Attendance).filter(
        Attendance.employee_id == current_user.id,
        Attendance.date == date.today()
    ).first()

    today_attendance = None
    if today_record:
        today_attendance = today_record.status

    attendance_summary = db.query(func.count(Attendance.id)).filter(
        Attendance.employee_id == current_user.id
    ).scalar()

    approved_leave_days = db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == current_user.id,
        LeaveRequest.status == "Approved"
    ).all()
    approved_days = sum(
        ((leave.end_date - leave.start_date).days + 1)
        for leave in approved_leave_days
    )

    remaining_leave_balance = max(0, 20 - approved_days)

    recent_leave_requests = len(
        db.query(LeaveRequest).filter(
            LeaveRequest.employee_id == current_user.id
        ).order_by(LeaveRequest.applied_date.desc()).limit(5).all()
    )

    return {
        "today_attendance": today_attendance,
        "attendance_summary": attendance_summary,
        "remaining_leave_balance": remaining_leave_balance,
        "recent_leave_requests": recent_leave_requests
    }
