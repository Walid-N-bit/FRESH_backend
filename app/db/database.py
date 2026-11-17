from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from app.config import DATABASE_URL
from .models import Base

engine = create_engine(DATABASE_URL, echo=True)

SessionFactory = sessionmaker(bind=engine, class_=Session)


def create_db():
    Base.metadata.create_all(engine)


def model_to_dict(obj: Base) -> dict:
    return {col.name: getattr(obj, col.name) for col in obj.__table__.columns}


def create_records(records: list[Base]):
    with SessionFactory() as session:
        session.add_all(records)
        session.flush()
        session.commit()


def get_records(model: Base) -> list[Base]:
    with SessionFactory() as session:
        records = session.scalars(select(model)).all()

    return records
