from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers.auth import router as auth_router
from app.routers.tables import router as table_router


FOLDER_APP_DIR = Path(__file__).resolve().parent

app = FastAPI()
app.mount("/static", StaticFiles(directory=FOLDER_APP_DIR / "static"), name = "static")
app.include_router(auth_router)
app.include_router(table_router)
