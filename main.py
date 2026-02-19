from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging

from database import init_db, get_db
from models import User
from schemas import UserCreate, UserResponse
from utils import (
    validate_email_address,
    validate_login,
    validate_password,
    hash_password
)

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация FastAPI приложения
app = FastAPI(
    title="User Management API",
    description="API для управления пользователями",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Инициализация БД при запуске приложения"""
    logger.info("Инициализация базы данных...")
    init_db()
    logger.info("БД готова к работе")


@app.get("/health", tags=["Health"])
async def health_check():
    """Проверка здоровья приложения"""
    return {"status": "ok", "message": "API работает корректно"}


@app.post(
    "/api/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Users"],
    summary="Создание нового пользователя",
    responses={
        201: {"description": "Пользователь успешно создан"},
        400: {"description": "Некорректные данные"},
        409: {"description": "Пользователь с таким логином или почтой уже существует"}
    }
)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Создание нового пользователя.
    
    Требования:
    - Обязательные поля: first_name, last_name, login, email, password
    - Email должен быть валидным
    - Пароль должен содержать минимум 8 символов, заглавную букву, цифру и спецсимвол
    - Login должен быть уникальным (3-20 символов, буквы, цифры, подчёркивание)
    """
    
    # Валидация email
    if not validate_email_address(user_data.email):
        logger.warning(f"Попытка создать пользователя с невалидным email: {user_data.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Некорректный формат email адреса"
        )
    
    # Валидация логина
    if not validate_login(user_data.login):
        logger.warning(f"Попытка создать пользователя с невалидным логином: {user_data.login}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Логин должен быть от 3 до 20 символов и содержать только буквы, цифры и подчёркивание"
        )
    
    # Валидация пароля
    if not validate_password(user_data.password):
        logger.warning(f"Попытка создать пользователя со слабым паролем")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пароль должен содержать минимум 8 символов, заглавную букву, цифру и спецсимвол"
        )
    
    # Проверка уникальности логина и email
    existing_user = db.query(User).filter(
        (User.login == user_data.login) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        if existing_user.login == user_data.login:
            logger.warning(f"Попытка создать пользователя с существующим логином: {user_data.login}")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Пользователь с логином '{user_data.login}' уже существует"
            )
        else:
            logger.warning(f"Попытка создать пользователя с существующей почтой: {user_data.email}")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Пользователь с почтой '{user_data.email}' уже существует"
            )
    
    # Создание нового пользователя
    try:
        # Хеширование пароля
        password_hash = hash_password(user_data.password)
        
        new_user = User(
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            login=user_data.login,
            email=user_data.email,
            password_hash=password_hash
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        logger.info(f"Успешно создан пользователь: {new_user.login} ({new_user.email})")
        return new_user
        
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Ошибка целостности БД при создании пользователя: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ошибка при сохранении пользователя. Возможно, такой логин или email уже существует"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Неожиданная ошибка при создании пользователя: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при создании пользователя"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
