from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import RefreshToken

from database import get_db
from models import Employee, RefreshToken

from schemas import (
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    OTPRequest,
    OTPVerifyRequest,
    ChangePasswordRequest,
    EmployeeResponse
)

from auth import (
    verify_password,
    hash_password,
    create_access_token,
    create_refresh_token,
    save_refresh_token,
    validate_refresh_token,
    create_otp_for_employee,
    validate_otp,
    get_current_user
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)




@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):

    employee = db.query(Employee).filter(
        Employee.email == data.email
    ).first()

    if not employee:
        raise HTTPException(
            status_code=401,
            detail="Invalid Email or Password"
        )

    if employee.is_deleted:
        raise HTTPException(
            status_code=403,
            detail="Account has been deleted"
        )
    if not employee.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account has been deactivated"
        )

    if not verify_password(
        data.password,
        employee.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid Email or Password"
        )
        

    access_token = create_access_token(
        {
            "id": employee.id,
            "role": employee.role
        }
    )

    refresh_token = create_refresh_token(
        {
            "id": employee.id
        }
    )

    save_refresh_token(db, employee.id, refresh_token)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }




@router.get(
    "/me",
    response_model=EmployeeResponse
)
def my_profile(
    current_user: Employee = Depends(get_current_user)
):

    return current_user




@router.post("/change-password")
def change_password(

        data: ChangePasswordRequest,

        current_user: Employee = Depends(get_current_user),

        db: Session = Depends(get_db)

):

    if not verify_password(
            data.old_password,
            current_user.hashed_password
    ):

        raise HTTPException(
            status_code=400,
            detail="Old password is incorrect"
        )

    current_user.hashed_password = hash_password(
        data.new_password
    )
    db.query(RefreshToken).filter(
    RefreshToken.employee_id == current_user.id
    ).delete()


    db.commit()

    return {
        "message": "Password Changed Successfully"
    }




@router.post("/refresh")
def refresh_token(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    refresh = validate_refresh_token(db, data.refresh_token)
    if not refresh:
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    employee = db.query(Employee).filter(
        Employee.id == refresh.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    access_token = create_access_token(
        {
            "id": employee.id,
            "role": employee.role
        }
    )

    return {
        "access_token": access_token,
        "refresh_token": data.refresh_token
    }


@router.post("/request-otp")
def request_otp(
    data: OTPRequest,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.email == data.email
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    otp, email_sent = create_otp_for_employee(db, employee.id)

    if email_sent:
        return {
            "message": "OTP generated successfully and sent to your email."
        }

    return {
        "message": "OTP generated successfully. Check server logs for the OTP code."
    }


@router.post("/verify-otp", response_model=TokenResponse)
def verify_otp(
    data: OTPVerifyRequest,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.email == data.email
    ).first()

    if not employee:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or OTP"
        )

    otp = validate_otp(db, employee.id, data.otp_code)
    if not otp:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired OTP"
        )

    access_token = create_access_token(
        {
            "id": employee.id,
            "role": employee.role
        }
    )

    refresh_token = create_refresh_token(
        {
            "id": employee.id
        }
    )

    save_refresh_token(db, employee.id, refresh_token)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }


@router.post("/login-with-otp", response_model=TokenResponse)
def login_with_otp(
    data: OTPVerifyRequest,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.email == data.email
    ).first()

    if not employee:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or OTP"
        )

    otp = validate_otp(db, employee.id, data.otp_code)
    if not otp:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired OTP"
        )

    access_token = create_access_token(
        {
            "id": employee.id,
            "role": employee.role
        }
    )

    refresh_token = create_refresh_token(
        {
            "id": employee.id
        }
    )

    save_refresh_token(db, employee.id, refresh_token)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }


@router.post("/logout")
def logout(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    refresh = db.query(RefreshToken).filter(
        RefreshToken.token == data.refresh_token
    ).first()

    if not refresh:
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    db.delete(refresh)
    db.commit()

    return {
        "message": "Logged out successfully"
    }

@router.post("/logout-all")
def logout_all(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):

    db.query(RefreshToken).filter(
        RefreshToken.employee_id == current_user.id
    ).delete()

    db.commit()

    return {
        "message": "Logged out from all devices successfully."
    }

@router.post("/forgot-password")
def forgot_password(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):

    employee = db.query(Employee).filter(
        Employee.email == data.email
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    create_otp_for_employee(
        db,
        employee.id,
        purpose="forgot_password"
    )

    return {
        "message": "OTP sent successfully"
    }

@router.post("/reset-password")
def reset_password(
    data:ResetPasswordRequest,
    db:Session=Depends(get_db())
):  
