
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field

from app.auth import (
    register_user,
    verify_user,
    create_access_token
)

router = APIRouter()


# Signup request model
class SignupRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


# Login request model
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


# Signup API
@router.post("/api/signup")
def signup(request: SignupRequest):

    username = request.username.strip()
    email = str(request.email).lower().strip()
    password = request.password

    if not username:
        raise HTTPException(
            status_code=400,
            detail="Username is required."
        )

    success, message = register_user(
        username,
        email,
        password
    )

    if not success:
        raise HTTPException(
            status_code=409,
            detail=message
        )

    return {
        "message": "Account created successfully!"
    }


# Login API
@router.post("/api/login")
def login(request: LoginRequest):

    email = str(request.email).lower().strip()

    user = verify_user(
        email,
        request.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    token = create_access_token(user["id"])

    return {
        "message": "Login successful!",
        "access_token": token,
        "token_type": "bearer",
        "username": user["username"]
    }
