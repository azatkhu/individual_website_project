from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.routes.auth import router as auth_router
from app.routes.tables import router as table_router
from app.seed import init_db
from app.templates import templates


FOLDER_APP_DIR = Path(__file__).resolve().parent

app = FastAPI()

init_db()

app.mount("/static", StaticFiles(directory=FOLDER_APP_DIR / "static"), name = "static")
app.include_router(auth_router)
app.include_router(table_router)

@app.exception_handler(403)
def not_logged_in(request: Request, exc: HTTPException):
    pass