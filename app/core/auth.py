import hashlib
import secrets

from fastapi import Depends
from fastapi.requests import Request
from fastapi.responses import Response 
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.sessions import Sessions
from app.models.users import Users

# USERS = {
#     "admin": hashlib.sha256("12345".encode()).hexdigest(),
# }

# SESSIONS = {}

def hash_password(password: str):

    return hashlib.sha256(password.encode()).hexdigest()

def check_credentials(db: Session, username: str, password: str) -> Users | None:

    user = db.scalar(select(Users).where(Users.username == username).select_from(Users))
    
    if user is None or user.password != hash_password(password):
        return None
    
    return user

def login_user(db: Sessions, response: Response, user: Users): 

    session_id = secrets.token_hex(16) 
    
    db.add(Sessions(sessions_id=session_id, user_id=user.id))
    db.commit()

    response.set_cookie("session_id", session_id)

    return session_id

def get_current_user(request: Request, db: Sessions = Depends(get_db)):

    session_id = request.cookies.get("session_id")
    
    if not session_id: 
        return None

    session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
    
    if not session:
        return None

    return session.user

def logout_user(db: Session, request: Request, response: Response):

    session_id = request.cookies.get("session_id")

    if session_id is not None:
        session = db.scalar(select(Sessions).where(Session.session_id == session_id))
        if session:
            db.delete(session)
            db.commit()

    response.delete_cookie("session_id")
