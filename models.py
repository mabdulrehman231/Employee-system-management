from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Boolean,
    ForeignKey,
    Text,
    Float
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base



class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, unique=True, nullable=False)

    description = Column(Text)

    manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    employees = relationship(
        "Employee",
        foreign_keys="Employee.department_id",
        back_populates="department"
    )

    manager = relationship(
        "Employee",
        foreign_keys=[manager_id]
    )



class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(String, unique=True, nullable=False)

    first_name = Column(String, nullable=False)

    last_name = Column(String, nullable=False)

    email = Column(String, unique=True, nullable=False)

    phone = Column(String)

    address = Column(Text)

    dob = Column(Date)

    gender = Column(String)

    job_title = Column(String)

    joining_date = Column(Date)

    status = Column(
        String,
        default="Active"
    )

    role = Column(
        String,
        default="employee"
    )

    hashed_password = Column(String, nullable=False)

    department_id = Column(
        Integer,
        ForeignKey("departments.id")
    )

    manager_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=True
    )

    emergency_contact = Column(String)

    is_active = Column(
        Boolean,
        default=True
    )

    is_deleted = Column(
        Boolean,
        default=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    department = relationship(
        "Department",
        foreign_keys=[department_id],
        back_populates="employees"
    )

    manager = relationship(
        "Employee",
        remote_side=[id]
    )

    attendance = relationship(
        "Attendance",
        back_populates="employee"
    )

    leaves = relationship(
        "LeaveRequest",
        back_populates="employee"
    )

    emergency_contact = Column(
    String,
    nullable=True
    )



class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id")
    )

    date = Column(Date)

    check_in = Column(DateTime)

    check_out = Column(DateTime)

    total_hours = Column(Float)

    status = Column(String)

    employee = relationship(
        "Employee",
        back_populates="attendance"
    )



class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id")
    )

    leave_type = Column(String)

    start_date = Column(Date)

    end_date = Column(Date)

    reason = Column(Text)

    status = Column(
        String,
        default="Pending"
    )

    applied_date = Column(
        DateTime,
        default=datetime.utcnow
    )

    employee = relationship(
        "Employee",
        back_populates="leaves"
    )


class OTP(Base):
    __tablename__ = "otp_codes"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    code = Column(String, nullable=False)
    purpose = Column(String, default="login")
    is_used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)

    employee = relationship(
        "Employee"
    )


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id")
    )

    token = Column(String, unique=True)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    expires_at = Column(DateTime)