"""Auth service: registration and login."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories import users as users_repo
from app.schemas.auth import TokenResponse


class DuplicateEmailError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


def register_user(db: Session, *, email: str, password: str) -> User:
    if users_repo.get_user_by_email(db, email) is not None:
        raise DuplicateEmailError(email)
    return users_repo.create_user(db, email=email, password_hash=hash_password(password))


def authenticate_user(db: Session, *, email: str, password: str) -> TokenResponse:
    user = users_repo.get_user_by_email(db, email)
    if user is None or not verify_password(password, user.password_hash):
        raise InvalidCredentialsError(email)
    token = create_access_token(user.id)
    return TokenResponse(access_token=token, user=user)


def duplicate_email_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists"
    )


def invalid_credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
    )
