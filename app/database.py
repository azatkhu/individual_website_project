# from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings 

# BASE_DIR = Path(__file__).resolve().parent.parent
# DB_PATH = BASE_DIR / "new.db"

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"options": "-csearch_path=market,public"}
)

SessionLocal = sessionmaker(bind = engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    
    try: 
        yield db
    finally:
        db.close()
        