from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    """Схема для создания пользователя"""
    first_name: str = Field(..., min_length=1, max_length=255)
    last_name: str = Field(..., min_length=1, max_length=255)
    login: str = Field(..., min_length=3, max_length=20)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=255)

    class Config:
        json_schema_extra = {
            "example": {
                "first_name": "Иван",
                "last_name": "Иванов",
                "login": "ivan_ivanov",
                "email": "ivan@example.com",
                "password": "SecurePass123!"
            }
        }


class UserResponse(BaseModel):
    """Схема для ответа при создании пользователя"""
    id: int
    first_name: str
    last_name: str
    login: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserDetail(UserResponse):
    """Подробная информация о пользователе"""
    updated_at: datetime

    class Config:
        from_attributes = True
