from fastapi import Request, APIRouter 
from fastapi.params import Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.templates import templates
from app.core.auth import check_credentials, login_user, logout_user
from app.database import get_db


router = APIRouter()

@router.get("/login", response_class=HTMLResponse)
def st_login(request: Request, error: str = None):

    return templates.TemplateResponse(
        request = request,
        name = "login.html",
        context = {"error": error},
    )

@router.post("/api/login")
def login(
    request: Request, 
    username: str = Form(), 
    password: str = Form(), 
    db: Session = Depends(get_db),
):

    user = check_credentials(db, username, password)
    if user is None:
        
        return RedirectResponse(url = "/login?error=wrong", status_code = 302)
        
    response = RedirectResponse(url = "/homepage", status_code = 302)
    login_user(db, response, user)

    return response 

@router.post("/api/logout", response_class = RedirectResponse)
def logout(request: Request, db: Session = Depends(get_db)):
    
    response = RedirectResponse(url = "/login", status_code = 302)
    logout_user(db, request, response)

    return response 
