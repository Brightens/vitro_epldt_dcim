from sqlmodel import (
    SQLModel, 
    Session, 
    create_engine, 
    select
)
from sqlalchemy_utils import (
    database_exists, 
    create_database
)

from datetime import (
    date
)

from settings import DATABASE_URL
from models import DcimRated


engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)


def day_already_loaded(day: date) -> bool:
    with Session(engine) as session:
        stmt = select(DcimRated.id).where(DcimRated.usage_date == day).limit(1)
        return session.exec(stmt).first() is not None

def create_tables():
    if not database_exists(engine.url):
        create_database(engine.url)
    SQLModel.metadata.create_all(engine)


def insert_many(records: list[DcimRated]) -> int:
    with Session(engine) as session:
        session.add_all(records)
        session.commit()
        return len(records)
