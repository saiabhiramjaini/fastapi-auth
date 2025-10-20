from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.controllers.auth_controllers import AuthController
from src.schemas.user import UserSignup, UserLogin
from src.db.session import get_db

router = APIRouter()


@router.post(
    "/signup",
    status_code=status.HTTP_201_CREATED,
    summary="User registration",
    responses={
        201: {"description": "User created successfully with access token"},
        409: {"description": "Email already registered"},
        422: {"description": "Validation error in request body"},
        500: {"description": "Internal server error"}
    }
)
async def signup(
    user_data: UserSignup,
    db: AsyncSession = Depends(get_db)
):
    """Register a new user account."""
    return await AuthController.signup(user_data, db)


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    summary="User login",
    responses={
        200: {"description": "Login successful with access token"},
        401: {"description": "Invalid email or password"},
        422: {"description": "Validation error in request body"},
        500: {"description": "Internal server error"}
    }
)
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """Authenticate user and receive access token."""
    return await AuthController.login(user_data, db)


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="User logout",
    responses={
        200: {"description": "Logout successful"},
        500: {"description": "Internal server error"}
    }
)
async def logout():
    """Logout user (stateless - client deletes token)."""
    return await AuthController.logout()
