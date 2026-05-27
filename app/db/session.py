from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

sync_database_url = settings.sync_database_url

engine = create_engine(
    sync_database_url,
    pool_pre_ping=True,
    pool_recycle=1800,
    connect_args={"check_same_thread": False} if "sqlite" in sync_database_url else {},
)
SessionLocal = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)


@event.listens_for(engine, "connect")
def configure_sqlite(connection, _) -> None:
    if "sqlite" not in sync_database_url:
        return
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.execute("PRAGMA busy_timeout=5000")
    cursor.close()


def get_db_session() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session scoped to a single request."""
    with SessionLocal() as session:
        yield session
