import re
from passlib.context import CryptContext
from email_validator import validate_email, EmailNotValidError

# Контекст для хеширования паролей с алгоритмом bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def validate_email_address(email: str) -> bool:
    """Валидация email адреса"""
    try:
        valid = validate_email(email)
        return True
    except EmailNotValidError:
        return False


def validate_login(login: str) -> bool:
    """
    Валидация логина:
    - Минимум 3 символа
    - Максимум 20 символов
    - Только буквы, цифры и подчёркивание
    """
    if not login or len(login) < 3 or len(login) > 20:
        return False
    
    pattern = r"^[a-zA-Z0-9_]+$"
    return bool(re.match(pattern, login))


def validate_password(password: str) -> bool:
    """
    Валидация пароля:
    - Минимум 8 символов
    - Должен содержать хотя бы одну заглавную букву
    - Должен содержать хотя бы одну цифру
    - Должен содержать хотя бы один специальный символ
    """
    if not password or len(password) < 8:
        return False
    
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
    
    return has_upper and has_digit and has_special


def hash_password(password: str) -> str:
    """Хеширование пароля"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Проверка пароля против хеша"""
    return pwd_context.verify(plain_password, password_hash)
