from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# store vehicle records in a local SQLite database
DATABASE_URL = "sqlite:///./vehicles.db"

# allow database connections to be accessed across threads
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# create a factory for database sessions
SessionLocal = sessionmaker(bind=engine, autoflush=False)


# base class inherited by all database models
class Base(DeclarativeBase):
    pass


# provide a database session for each API request
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        # close the session even if an error occurs
        db.close()