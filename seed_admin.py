from datetime import date

from database import SessionLocal
from models import Employee
from auth import hash_password


def create_default_admin():
    db = SessionLocal()

    try:
        admin = db.query(Employee).filter(
            Employee.role == "admin"
        ).first()

        if admin:
            print(" Admin already exists.")
            return

        admin = Employee(
            employee_id="EMP001",
            first_name="System",
            last_name="Admin",
            email="admin@gmail.com",
            hashed_password=hash_password("Admin123@"),
            phone="03001234567",
            address="Head Office",
            dob=date(1995, 1, 1),
            gender="Male",
            job_title="Administrator",
            joining_date=date.today(),
            status="Active",
            role="admin",
            is_active=True,
            is_deleted=False
        )

        db.add(admin)
        db.commit()

        print(" Default Admin Created Successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    create_default_admin()