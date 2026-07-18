from database import SessionLocal
from models import Employee, Department
from datetime import date
import bcrypt


def hash_password_direct(password: str) -> str:
    """Hash password using bcrypt directly. Truncate to 72 bytes (bcrypt limit)."""
    truncated = password[:72]
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(truncated.encode(), salt).decode()


def seed_database():
    """Populate database with test data for development."""
    db = SessionLocal()
    try:
        # Check if data already exists
        if db.query(Employee).count() > 0:
            print("✅ Database already seeded. Skipping...")
            return

        # Create or get test department
        dept = db.query(Department).filter(Department.name == "IT").first()
        if not dept:
            dept = Department(
                name="IT",
                description="Information Technology"
            )
            db.add(dept)
            db.commit()
            db.refresh(dept)

        # Create test employees
        employees = [
            {
                "employee_id": "EMP001",
                "first_name": "Admin",
                "last_name": "User",
                "email": "admin@gmail.com",
                "password": "admin123",
                "phone": "1234567890",
                "address": "123 Main St",
                "dob": date(1990, 1, 1),
                "gender": "Male",
                "job_title": "Administrator",
                "department_id": dept.id,
                "joining_date": date(2024, 1, 1),
                "role": "admin"
            },
            {
                "employee_id": "EMP002",
                "first_name": "Manager",
                "last_name": "User",
                "email": "manager@gmail.com",
                "password": "manager123",
                "phone": "0987654321",
                "address": "456 Oak Ave",
                "dob": date(1992, 5, 15),
                "gender": "Female",
                "job_title": "Manager",
                "department_id": dept.id,
                "joining_date": date(2024, 2, 1),
                "role": "manager"
            },
            {
                "employee_id": "EMP003",
                "first_name": "John",
                "last_name": "Doe",
                "email": "john@gmail.com",
                "password": "john123",
                "phone": "5555555555",
                "address": "789 Pine Rd",
                "dob": date(1995, 8, 20),
                "gender": "Male",
                "job_title": "Developer",
                "department_id": dept.id,
                "joining_date": date(2024, 3, 1),
                "role": "employee"
            }
        ]

        for emp_data in employees:
            password = emp_data.pop("password")
            emp = Employee(
                **emp_data,
                hashed_password=hash_password_direct(password),
                is_active=True
            )
            db.add(emp)

        db.commit()
        print(f"✅ Seeded database with {len(employees)} test employees and 1 department")

    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
