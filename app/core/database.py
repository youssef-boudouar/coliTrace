from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


engine = create_engine(settings.database_url) # create connection manager

SessionLocal = sessionmaker(bind=engine, autoflush=False) # create a session 

class Base(DeclarativeBase): #turns python class to a table 
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()