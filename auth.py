from datetime import datetime, timedelta
from enums import Enum
from typing import Sequence, Union

import secrets
import bcrypt
from jose import JWTError, jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from database import get_db
from services.email_service import send_otp_email
from models import Employee, RefreshToken, OTP
from config import settings
import logging


logger= logging.getLogger(__name__)


SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS




oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)




class Role(str, Enum):

    ADMIN = "admin"

    MANAGER = "manager"

    EMPLOYEE = "employee"




def hash_password(password: str) -> str:
    """Hash password using bcrypt. Truncates to 72-byte limit."""
    truncated = password[:72]
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(truncated.encode(), salt).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash using bcrypt. Truncates to 72-byte limit."""
    truncated = plain_password[:72]
    try:
        return bcrypt.checkpw(truncated.encode(), hashed_password.encode())
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False


def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def create_refresh_token(data: dict):

    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def save_refresh_token(db: Session, employee_id: int, token: str):
    expires = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_token = RefreshToken(
        employee_id=employee_id,
        token=token,
        expires_at=expires
    )
    db.add(refresh_token)
    db.commit()
    db.refresh(refresh_token)
    return refresh_token


def validate_refresh_token(db: Session, token: str):
    refresh_token = db.query(RefreshToken).filter(
        RefreshToken.token == token,
        RefreshToken.expires_at >= datetime.utcnow()
    ).first()

    if refresh_token is None:
        return None

    payload = decode_token(token)
    if payload is None or payload.get("id") != refresh_token.employee_id:
        return None

    return refresh_token


def generate_otp_code(length: int = 6):
    return f"{secrets.randbelow(10 ** length):0{length}d}"


def create_otp_for_employee(db: Session, employee_id: int):

    db.query(OTP).filter(
        OTP.expires_at < datetime.utcnow()
    ).delete()

    db.query(OTP).filter(
        OTP.employee_id == employee_id
    ).delete()

    db.commit()

    otp = generate_otp_code()

    otp_record = OTP(
        employee_id=employee_id,
        code=otp,
        expires_at=datetime.utcnow() + timedelta(minutes=5),
        is_used=False
    )

    db.add(otp_record)
    db.commit()

    print(f"OTP: {otp}")

    return otp, False
    



def validate_otp(db: Session, employee_id: int, code: str, purpose: str = "login"):
    otp = db.query(OTP).filter(
        OTP.employee_id == employee_id,
        OTP.code == code,
        OTP.purpose == purpose,
        OTP.is_used == False
    ).order_by(OTP.created_at.desc()).first()

    if otp is None or otp.expires_at < datetime.utcnow():
        return None

    otp.is_used = True
    db.commit()
    db.refresh(otp)
    return otp


def decode_token(token: str):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except JWTError:

        return None



def get_current_user(

        token: str = Depends(oauth2_scheme),

        db: Session = Depends(get_db)

):

    credentials_exception = HTTPException(

        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Invalid token"

    )

    payload = decode_token(token)

    if payload is None:

        raise credentials_exception

    employee_id = payload.get("id")

    if employee_id is None:

        raise credentials_exception

    employee = db.query(Employee).filter(

        Employee.id == employee_id

    ).first()

    if employee is None:

        raise credentials_exception

    return employee


get_current_user_no_password_check = get_current_user


def require_role(role: Union[Role, Sequence[Role], str, Sequence[str]]):

    if isinstance(role, (Role, str)):
        allowed_roles = [role.value if isinstance(role, Role) else role]
    else:
        allowed_roles = [r.value if isinstance(r, Role) else r for r in role]

    def checker(

        current_user: Employee = Depends(get_current_user)

    ):

        if current_user.role not in allowed_roles:

            raise HTTPException(

                status_code=403,

                detail="Permission Denied"

            )

        return current_user

    return checker