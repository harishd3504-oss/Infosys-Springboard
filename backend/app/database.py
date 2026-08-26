from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Base class for ORM models
Base = declarative_base()

try:
    # Try PostgreSQL database connection
    engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
    # Test connection
    with engine.connect() as conn:
        logger.info("Connected to PostgreSQL database successfully.")
except Exception as e:
    logger.warning(f"PostgreSQL connection failed: {e}. Falling back to SQLite for local execution.")
    engine = create_engine(
        settings.SQLITE_FALLBACK_URL, 
        connect_args={"check_same_thread": False}
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    try:
        from app.models import models
        Base.metadata.create_all(bind=engine)
        
        # Ensure new schema columns exist
        from sqlalchemy import text
        with engine.connect() as conn:
            try:
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS two_factor_secret TEXT;"))
                conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS is_two_factor_enabled BOOLEAN DEFAULT FALSE;"))
                conn.commit()
            except Exception:
                pass

        from seed_data import seed_initial_data
        db = SessionLocal()
        seed_initial_data(db)
        db.close()
    except Exception as e:
        logger.warning(f"Database table initialization notice: {e}")

# Automatically initialize tables
init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

