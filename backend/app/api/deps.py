from typing import Generator, Optional
import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ..core import security
from ..config import settings
from ..database import get_db
from ..models import models
from ..schemas.token import TokenPayload

logger = logging.getLogger(__name__)

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/login/access-token",
    auto_error=False
)

def get_current_user(
    db: Session = Depends(get_db), token: Optional[str] = Depends(reusable_oauth2)
) -> models.User:
    # If a valid token is provided, try to decode it
    if token:
        try:
            payload = jwt.decode(
                token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
            )
            token_data = TokenPayload(**payload)
            user = db.query(models.User).filter(models.User.id == token_data.sub).first()
            if user:
                return user
        except (jwt.JWTError, ValidationError):
            pass
    
    # Fallback to default admin user for unauthenticated access (development only)
    if not settings.ALLOW_INSECURE_FALLBACK:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    user = db.query(models.User).filter(models.User.email == "admin@trackport.com").first()
    if not user:
        user = db.query(models.User).filter(models.User.role == "admin").first()
    if not user:
        user = db.query(models.User).first()

    if user:
        logger.info(f"Using fallback user: {user.email}")
    else:
        logger.warning("No users found for fallback")
        raise HTTPException(status_code=404, detail="No users found. Please seed the database.")
    return user

def get_current_active_user(
    current_user: models.User = Depends(get_current_user),
) -> models.User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

class RoleChecker:
    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles

    def __call__(self, user: models.User = Depends(get_current_active_user)):
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="The user doesn't have enough privileges",
            )
        return user
