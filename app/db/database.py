from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
from app.config import DATABASE_URL
from .models import Base

engine = create_engine(DATABASE_URL, echo=True)

SessionFactory = sessionmaker(bind=engine, class_=Session)

def create_db():
    Base.metadata.create_all(engine)

def model_to_dict(obj:Base)->dict:
    return {
        col.name: getattr(obj, col.name)  for col in obj.__table__.columns
    }