from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.controllers.user_controllers import UserController
from src.middleware.auth_middleware import get_current_user
from src.db.session import get_db

router = APIRouter()


@router.get(
    "/profile",
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
    responses={
        200: {"description": "Profile retrieved successfully"},
        401: {"description": "Unauthorized - invalid or missing token"},
        404: {"description": "User not found"},
        500: {"description": "Internal server error"}
    }
)
async def get_profile(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await UserController.profile(current_user, db)


@router.put(
    "/profile",
    status_code=status.HTTP_200_OK,
    summary="Update current user profile",
    responses={
        200: {"description": "Profile updated successfully"},
        401: {"description": "Unauthorized - invalid or missing token"},
        404: {"description": "User not found"},
        422: {"description": "Validation error"},
        500: {"description": "Internal server error"}
    }
)
async def update_profile(
    profile_data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update the profile of the currently authenticated user."""
    return await UserController.update_profile(current_user, db, profile_data)


@router.delete(
    "/account",
    status_code=status.HTTP_200_OK,
    summary="Delete user account",
    responses={
        200: {"description": "Account deleted successfully"},
        401: {"description": "Unauthorized - invalid or missing token"},
        404: {"description": "User not found"},
        500: {"description": "Internal server error"}
    }
)
async def delete_account(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete the account of the currently authenticated user."""
    return await UserController.delete_account(current_user, db)


@router.get(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    summary="Get user by ID",
    responses={
        200: {"description": "User retrieved successfully"},
        404: {"description": "User not found"},
        422: {"description": "Invalid user ID format"},
        500: {"description": "Internal server error"}
    }
)
async def get_user_by_id(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get user information by user ID (public endpoint)."""
    return await UserController.get_user_by_id(user_id, db)


@router.get(
    "",
    status_code=status.HTTP_200_OK,
    summary="Get all users",
    responses={
        200: {"description": "Users retrieved successfully"},
        500: {"description": "Internal server error"}
    }
)
async def get_all_users(
    db: AsyncSession = Depends(get_db)
):
    """Get all users (public endpoint)."""
    return await UserController.get_all_users(db)

