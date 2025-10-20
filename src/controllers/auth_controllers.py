from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.models.user import User
from src.schemas.user import UserSignup, UserLogin, UserResponse
from src.utils.password import hash_password, verify_password
from src.utils.jwt import create_access_token

class AuthController:

    @staticmethod
    async def signup(user_data: UserSignup, db: AsyncSession):
        try:
            result = await db.execute(select(User).where(User.email == user_data.email))
            existing_user = result.scalar_one_or_none()

            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Account with this email already exists"
                )

            hashed_password = hash_password(user_data.password)

            new_user = User(
                name=user_data.name,
                email=user_data.email,
                hashed_password=hashed_password
            )

            db.add(new_user)
            await db.commit()
            await db.refresh(new_user)

            access_token = create_access_token({"sub": str(new_user.id)})

            return {
                "status": "success",
                "message": "Signup successful",
                "data": {
                    "user": UserResponse.model_validate(new_user),
                    "access_token": access_token,
                    "token_type": "bearer"
                }
            }

        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Something went wrong during signup"
            ) from e

    @staticmethod
    async def login(user_data: UserLogin, db: AsyncSession):
        try:
            result = await db.execute(select(User).where(User.email == user_data.email))
            user = result.scalar_one_or_none()

            if not user or not verify_password(user_data.password, user.hashed_password):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )

            access_token = create_access_token({"sub": str(user.id)})

            return {
                "status": "success",
                "message": "Login successful",
                "data": {
                    "user": UserResponse.model_validate(user),
                    "access_token": access_token,
                    "token_type": "bearer"
                }
            }

        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Something went wrong during login"
            ) from e

    @staticmethod
    async def logout():
        # Stateless JWT → logout is handled on frontend by deleting token
        return {
            "status": "success",
            "message": "User logged out successfully"
        }
    