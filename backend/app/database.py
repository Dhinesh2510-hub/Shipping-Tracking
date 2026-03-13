from sqlalchemy import create_engine, exc
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import time
import logging
from .config import settings

logger = logging.getLogger(__name__)

engine_args = {}
if settings.SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    engine_args["connect_args"] = {"check_same_thread": False}

# Connection Retry Logic
def get_engine():
    retries = 5
    while retries > 0:
        try:
            engine = create_engine(
                settings.SQLALCHEMY_DATABASE_URL,
                pool_pre_ping=True,
                pool_recycle=300,
                pool_size=10,
                max_overflow=20,
                connect_args={"connect_timeout": 10},
                **engine_args
            )
            # Test connection
            with engine.connect() as conn:
                logger.info("✅ Database connection established")
                return engine
        except Exception as e:
            retries -= 1
            logger.warning(f"⚠️ Database not ready ({retries} retries left): {e}")
            if retries == 0:
                logger.error("❌ Database connection failed after multiple retries")
                raise e
            time.sleep(2)

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
