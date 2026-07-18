from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import Employee, LeaveRequest
from schemas import LeaveCreate, LeaveResponse, LeaveUpdate
from auth import require_role, Role

router=APIRouter(
    prefix="/leave-requests",
    tags=["Leave Requests"]
    )

@router.post("/", response_model=LeaveResponse)
def create_leave_request(
    data: LeaveCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.EMPLOYEE))
):
    if data.start_date > data.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start date cannot be after end date"
        )
    leave_request = LeaveRequest(
        employee_id=current_user.id,
        start_date=data.start_date,
        leave_type=data.leave_type,
        end_date=data.end_date,
        reason=data.reason,
        status="Pending"
    )
    db.add(leave_request)
    db.commit()
    db.refresh(leave_request)

    return leave_request

@router.get("/my", response_model=list[LeaveResponse])
def get_my_leave_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.EMPLOYEE))
):
    leave_requests = db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == current_user.id
    ).all()
    return leave_requests

@router.delete("/{leave_request_id}")
def delete_leave_request(
    leave_request_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.EMPLOYEE))
):
    leave = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_request_id,
        LeaveRequest.employee_id == current_user.id
    ).first()

    if not leave:
        raise HTTPException(404, "Leave not found")

    if leave.status != "Pending":
        raise HTTPException(
            400,
            "Only pending leave can be cancelled"
        )

    db.delete(leave)
    db.commit()

    return {
        "message": "Leave cancelled successfully"
    }

@router.get("/department", response_model=list[LeaveResponse])
def get_department_leave_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.MANAGER))
):
    leave_requests = db.query(LeaveRequest).join(Employee).filter(
        Employee.department_id == current_user.department_id
    ).all()
    return leave_requests

@router.put("/{leave_request_id}", response_model=LeaveResponse)
def update_leave_request(
    leave_request_id: int,
    data: LeaveUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role([Role.MANAGER, Role.ADMIN]))
):
    leave_request = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_request_id
    ).first()

    if not leave_request:
        raise HTTPException(404, "Leave request not found")

    if current_user.role == Role.MANAGER.value and leave_request.employee.department_id != current_user.department_id:
        raise HTTPException(403, "Not authorized to update this leave request")

    if data.status is not None:
        leave_request.status = data.status

    db.commit()
    db.refresh(leave_request)

    return leave_request

@router.get("/all", response_model=list[LeaveResponse])
def get_all_leave_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.ADMIN))
):
    leave_requests = db.query(LeaveRequest).all()
    return leave_requests


@router.put("/admin/{leave_request_id}", response_model=LeaveResponse)
def admin_update_leave_request(
    leave_request_id: int,
    data: LeaveUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(Role.ADMIN))
):
    leave_request = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_request_id
    ).first()

    if not leave_request:
        raise HTTPException(404, "Leave request not found")

    if data.status is not None:
        leave_request.status = data.status

    db.commit()
    db.refresh(leave_request)

    return leave_request