from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime

# ----------- Request Schemas -----------

class UserSignup(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# ----------- Response Schemas -----------

class UserResponse(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True
