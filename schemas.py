from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, datetime
from enums import LeaveStatus
from auth import Role
import re
from pydantic import field_validator


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    employee_id: str
    role: Optional[str] = "employee"
    phone: Optional[str] = None
    address: Optional[str] = None
    dob: Optional[date] = None
    gender: Optional[str] = None
    job_title: Optional[str] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    joining_date: Optional[date] = None
    employment_status: Optional[str] = "Active"
    @field_validator("password")
    @classmethod
    def validate_password(cls, value):

        if len(value) < 8:
            raise ValueError(
                "Password must contain at least 8 characters."
            )

        if not re.search("[A-Z]", value):
            raise ValueError(
                "Password must contain at least one uppercase letter."
            )

        if not re.search("[a-z]", value):
            raise ValueError(
                "Password must contain at least one lowercase letter."
            )

        if not re.search("[0-9]", value):
            raise ValueError(
                "Password must contain at least one number."
            )

        if not re.search(r"[@#$%^&*!]", value):
            raise ValueError(
                "Password must contain at least one special character."
            )

        return value

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp_code: str

class ForgetPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    email:EmailStr
    otp_code:str
    new_password:str

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


class DepartmentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    manager_id: Optional[int] = None


class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    manager_id: Optional[int] = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    manager_id: Optional[int]

    class Config:
        from_attributes = True




class EmployeeCreate(BaseModel):

    employee_id: str
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    phone: Optional[str] = None
    address: Optional[str] = None
    dob: Optional[date] = None
    gender: Optional[str] = None
    job_title: Optional[str] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    joining_date: Optional[date] = None
    employment_status: Optional[str] = "Active"
    role: Role


class EmployeeUpdate(BaseModel):

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    dob: Optional[date] = None
    gender: Optional[str] = None
    job_title: Optional[str] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    employment_status: Optional[str] = None
    role: Optional[Role] = None


class EmployeeProfileUpdate(BaseModel):

    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None


class EmployeeResponse(BaseModel):

    id: int
    employee_id: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str]
    address: Optional[str]
    dob: Optional[date]
    gender: Optional[str]
    job_title: Optional[str]
    department_id: Optional[int]
    manager_id: Optional[int]
    joining_date: Optional[date]
    status: Optional[str]
    role: str
    class Config:
        from_attributes = True




class AttendanceCheckIn(BaseModel):
    pass


class AttendanceCheckOut(BaseModel):
    pass


class AttendanceResponse(BaseModel):

    id: int
    employee_id: int
    date: date
    check_in: Optional[datetime]
    check_out: Optional[datetime]
    total_hours: Optional[float]
    status: Optional[str]
    class Config:
        from_attributes = True


class LeaveCreate(BaseModel):
    leave_type: str
    start_date: date
    end_date: date
    reason: str


class LeaveUpdate(BaseModel):

    status: LeaveStatus


class LeaveResponse(BaseModel):

    id: int
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: str
    status: str
    applied_date: datetime

    class Config:
        from_attributes = True




class AdminDashboard(BaseModel):

    total_employees: int
    total_departments: int
    employees_present: int
    employees_on_leave: int
    pending_leave_requests: int


class ManagerDashboard(BaseModel):

    employees_in_department: int
    present_today: int
    pending_leave_requests: int


class EmployeeDashboard(BaseModel):

    today_attendance: Optional[str]
    attendance_summary: int
    remaining_leave_balance: int
    recent_leave_requests: int




class EmployeeListResponse(BaseModel):
    total:int
    page:int
    size:int
    items:list[EmployeeResponse]