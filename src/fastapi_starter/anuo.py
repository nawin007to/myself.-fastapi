"""Authentication routes for username/password login and JWT sessions."""
# เป็นไลบาลี่ของไพทอน
import os
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from sqlmodel import select

from .database import SessionDep
from .model import User


SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("Set the SECRET_KEY environment variable before starting the app")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
router = APIRouter(prefix="/auth", tags=["auth"])


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str


class UserRegister(BaseModel):
    username: str = Field(min_length=1, max_length=40)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def clean_username(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Username cannot be blank")
        return value


def unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password, or invalid access token",
        headers={"WWW-Authenticate": "Bearer"},
    )


@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, session: SessionDep) -> User:
    username = user_data.username
    email = str(user_data.email)
    existing_user = session.exec(
        select(User).where(or_(User.username == username, User.email == email))
    ).first()
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email is already registered",
        )

    user = User(
        username=username,
        email=email,
        password_hash=password_hash.hash(user_data.password),
    )
    try:
        session.add(user)
        session.commit()
        session.refresh(user)
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email is already registered",
        ) from exc
    return user


@router.post("/login", response_model=Token)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
) -> Token:
    user = session.exec(
        select(User).where(User.username == form_data.username)
    ).first()
    if user is None:
        raise unauthorized()

    try:
        password_is_valid = password_hash.verify(
            form_data.password, user.password_hash
        )
    except (HashVerificationError, UnknownHashError, TypeError, ValueError):
        password_is_valid = False

    if not password_is_valid:
        raise unauthorized()

    expires_at = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.encode(
        {"sub": user.username, "exp": expires_at},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    return Token(access_token=access_token)


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: SessionDep,
) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except InvalidTokenError:
        raise unauthorized() from None

    username = payload.get("sub")
    if not isinstance(username, str) or not username:
        raise unauthorized()

    user = session.exec(select(User).where(User.username == username)).first()
    if user is None:
        raise unauthorized()
    return user


def require_admin(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role is required",
        )
    return current_user


@router.get("/me", response_model=UserPublic)
def read_current_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    return current_user
