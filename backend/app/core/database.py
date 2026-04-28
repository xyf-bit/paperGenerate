from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


databaseUrl = URL.create(
  drivername="mysql+pymysql",
  username=settings.dbUser,
  password=settings.dbPassword,
  host=settings.dbHost,
  port=settings.dbPort,
  database=settings.dbName,
  query={"charset": "utf8mb4"},
)

engine = create_engine(databaseUrl, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def getDbSession() -> Generator[Session, None, None]:
  session = SessionLocal()
  try:
    yield session
  finally:
    session.close()


def initDatabase() -> None:
  from app.models import Base

  Base.metadata.create_all(bind=engine)


def checkDatabaseConnection() -> tuple[bool, str]:
  try:
    with engine.connect() as connection:
      connection.execute(text("SELECT 1"))
    return True, "ok"
  except Exception as error:
    return False, str(error)
