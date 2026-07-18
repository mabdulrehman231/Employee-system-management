import sys
from pathlib import Path
from database import SessionLocal
from models import Employee
from auth import hash_password

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI
from database import Base,engine
import models
from routers.auth_router import router as auth_router
from routers.department_router import router as department_router
from routers.employe_router import router as employee_router
from routers.attendance_router import router as attendance_router
from routers.dashboard_router import router as dashboard_router
from routers.leave_router import router as leave_router
from routers.report_router import router as report_router
import logging

logging.basicConfig(level=logging.INFO,format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

app=FastAPI(title="Employe Management system",version="1.0.0")

app.get("/")
def home():
    logging.info("Home endpoint accessed")
    return {
        "message":"Employe Management system"
            }

Base.metadata.create_all(bind=engine)
def create_default_admin():
    db = SessionLocal()

    admin = db.query(Employee).filter(
        Employee.role == "admin"
    ).first()

    if not admin:

        admin = Employee(
            employee_id="EMP001",
            first_name="System",
            last_name="Admin",
            email="admin@gmail.com",
            hashed_password=hash_password("Admin123@"),
            phone="03001234567",
            address="Head Office",
            dob="1995-01-01",
            gender="Male",
            job_title="Administrator",
            department_id=None,
            manager_id=None,
            joining_date="2026-01-01",
            status="Active",
            role="admin",
            is_active=True,
            is_deleted=False
        )

        db.add(admin)
        db.commit()

        print(" Default Admin Created")

    db.close()
app.include_router(employee_router)
app.include_router(auth_router)
app.include_router(department_router)
app.include_router(attendance_router)
app.include_router(dashboard_router)
app.include_router(leave_router)
app.include_router(report_router)
