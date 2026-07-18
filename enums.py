from enum import Enum

class AttendanceStatus(str,Enum):
    PRESENT="Present"
    LATE="Late"
    ABSENT="Absent"
    HALF_DAY="half day"

class LeaveStatus(str,Enum):
    PENDING="Pending"
    APPROVED="Approved"
    REJECTED="Rejected"