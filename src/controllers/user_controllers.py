import logging
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from src.models.user import User
from src.schemas.user import UserResponse

logger = logging.getLogger(__name__)


class UserController:

    @staticmethod
    async def profile(current_user: dict, db: AsyncSession):
        try:
            user_id = UUID(current_user["user_id"])
            
            # Fetch user from database
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if not user:
                logger.warning(f"User not found: {user_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            return {
                "status": "success",
                "message": "User profile retrieved successfully",
                "data": UserResponse.model_validate(user)
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error fetching user profile: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve user profile"
            ) from e

    @staticmethod
    async def update_profile(current_user: dict, db: AsyncSession, profile_data: dict):
        try:
            user_id = UUID(current_user["user_id"])
            
            # Validate input
            if "name" in profile_data:
                name = profile_data.get("name", "").strip()
                if not name or len(name) == 0:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Name cannot be empty"
                    )
                if len(name) > 100:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Name must be less than 100 characters"
                    )
            
            # Fetch user
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Update user fields
            if "name" in profile_data:
                user.name = profile_data["name"].strip()
            
            db.add(user)
            await db.commit()
            await db.refresh(user)
            
            logger.info(f"User profile updated: {user_id}")
            
            return {
                "status": "success",
                "message": "User profile updated successfully",
                "data": UserResponse.model_validate(user)
            }
            
        except HTTPException:
            await db.rollback()
            raise
        except Exception as e:
            await db.rollback()
            logger.error(f"Error updating user profile: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user profile"
            ) from e

    @staticmethod
    async def delete_account(current_user: dict, db: AsyncSession):
        try:
            user_id = UUID(current_user["user_id"])
            
            # Fetch user
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Delete user
            await db.delete(user)
            await db.commit()
            
            logger.info(f"User account deleted: {user_id}")
            
            return {
                "status": "success",
                "message": "User account deleted successfully"
            }
            
        except HTTPException:
            await db.rollback()
            raise
        except Exception as e:
            await db.rollback()
            logger.error(f"Error deleting user account: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete user account"
            ) from e

    @staticmethod
    async def get_user_by_id(user_id: str, db: AsyncSession):
        try:
            # Validate UUID format
            try:
                user_uuid = UUID(user_id)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Invalid user ID format"
                )
            
            # Fetch user
            result = await db.execute(select(User).where(User.id == user_uuid))
            user = result.scalar_one_or_none()
            
            if not user:
                logger.warning(f"User not found: {user_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            return {
                "status": "success",
                "message": f"User retrieved successfully",
                "data": UserResponse.model_validate(user)
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error fetching user: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve user"
            ) from e

    @staticmethod
    async def get_all_users(db: AsyncSession):
        try:
            # Fetch all users
            result = await db.execute(select(User))
            users = result.scalars().all()
            
            logger.info(f"Retrieved {len(users)} users")
            
            return {
                "status": "success",
                "message": f"Retrieved {len(users)} users",
                "data": [UserResponse.model_validate(user) for user in users]
            }
            
        except Exception as e:
            logger.error(f"Error fetching all users: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve users"
            ) from e
        


