from io import BytesIO
from openpyxl import Workbook
from models import Employee,Attendance,LeaveRequest


def generate_employee_report(employees):

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Employees"

    sheet.append([
        "Employee ID",
        "First Name",
        "Last Name",
        "Email",
        "Phone",
        "Department",
        "Role",
        "Status"
    ])

    for employee in employees:

        sheet.append([
            employee.id,
            employee.first_name,
            employee.last_name,
            employee.email,
            employee.phone,
            employee.department.name if employee.department else "",
            employee.role,
            employee.status
        ])



    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    return output

def generate_attendance_report(attendances):

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Attendance Report"

    sheet.append([
        "Attendance ID",
        "Employee",
        "Date",
        "Check In",
        "Check Out",
        "Working Hours",
        "Status"
    ])

    for attendance in attendances:

        sheet.append([
            attendance.id,
            f"{attendance.employee.first_name} {attendance.employee.last_name}",
            attendance.date,
            attendance.check_in,
            attendance.check_out,
            attendance.total_hours,
            attendance.status
        ])

    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    return output

def generate_leave_report(leaves):

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Leave Report"

    sheet.append([
        "Leave ID",
        "Employee",
        "Leave Type",
        "Start Date",
        "End Date",
        "Reason",
        "Status",
        "Applied Date"
    ])

    for leave in leaves:

        sheet.append([
            leave.id,
            f"{leave.employee.first_name} {leave.employee.last_name}",
            leave.leave_type,
            leave.start_date,
            leave.end_date,
            leave.reason,
            leave.status,
            leave.applied_date
        ])

    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    return output

def generate_department_attendance_report(attendances):

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Department Attendance"

    sheet.append([
        "Employee",
        "Department",
        "Date",
        "Check In",
        "Check Out",
        "Working Hours",
        "Status"
    ])

    for attendance in attendances:

        sheet.append([
            f"{attendance.employee.first_name} {attendance.employee.last_name}",
            attendance.employee.department.name,
            attendance.date,
            attendance.check_in,
            attendance.check_out,
            attendance.total_hours,
            attendance.status
        ])

    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    return output

def generate_department_leave_report(leaves):

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Department Leave Report"

    sheet.append([
        "Leave ID",
        "Employee",
        "Department",
        "Leave Type",
        "Start Date",
        "End Date",
        "Reason",
        "Status",
        "Applied Date"
    ])

    for leave in leaves:

        sheet.append([
            leave.id,
            f"{leave.employee.first_name} {leave.employee.last_name}",
            leave.employee.department.name,
            leave.leave_type,
            leave.start_date,
            leave.end_date,
            leave.reason,
            leave.status,
            leave.applied_date
        ])

    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    return output