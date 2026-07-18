from dotenv import load_dotenv
import os

load_dotenv()


class Settings:

    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./management_system.db")

    SECRET_KEY = os.getenv("SECRET_KEY", "employee_management_system_secret_key_change_in_production")

    ALGORITHM = os.getenv("ALGORITHM", "HS256")

    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
    )

    REFRESH_TOKEN_EXPIRE_DAYS = int(
        os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7)
    )

    SMTP_SERVER = os.getenv("SMTP_SERVER")

    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))

    SMTP_TLS = os.getenv("SMTP_TLS", "True").strip().lower() in ("1", "true", "yes")

    SMTP_USERNAME = os.getenv("SMTP_USERNAME")

    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")


settings = Settings()