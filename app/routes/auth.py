from fastapi import FastAPI, Request, APIRouter
from fastapi.params import Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.templates import templates
from app.core.auth import check_credentials, login_user, logout_user


router = APIRouter()

@router.get("/login", response_class=HTMLResponse)
def st_login(request: Request, error: str = None):

    return templates.TemplateResponse(
        request = request,
        name = "login.html",
        context = {"error": error},
    )

@router.post("/api/login")
def login(request: Request, username: str = Form(), password: str = Form()):

    if not check_credentials(username, password):
        
        return RedirectResponse(url = "/login?error=wrong", status_code = 302)
        
    response = RedirectResponse(url = "/homepage", status_code = 302)
    login_user(response, username)

    return response 

@router.post("/api/logout", response_class = RedirectResponse)
def logout(request: Request):
    
    response = RedirectResponse(url = "/login", status_code = 302)
    logout_user(request, response)

    return response 
