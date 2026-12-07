from fastapi import Request, Depends

from app.models.users import Users
from app.core.auth import get_current_user

ROLE_LEVELS = {"user": 1, "moderator": 2, "admin": 3}

def require_user(user: Users | None = Depends(get_current_user)):
    pass