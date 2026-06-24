"""
SQLAlchemy engine/session setup.

Standard FastAPI pattern: one Engine per process, one Session per request.
`get_db` is a generator dependency so SQLAlchemy sessions are always
closed even if the request handler raises — this is the #1 source of
connection-leak bugs in junior FastAPI projects.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
