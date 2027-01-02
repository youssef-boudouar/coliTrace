from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


# create connection manager; pre_ping replaces connections closed by an idle hosted database
engine = create_engine(settings.database_url, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False) # create a session 

class Base(DeclarativeBase): #turns python class to a table 
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()