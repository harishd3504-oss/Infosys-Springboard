import os
import logging
from app.database import Base, engine, SessionLocal
from seed_data import seed_initial_data

logger = logging.getLogger(__name__)

from sqlalchemy import text

def reset_database():
    print("Clearing all existing accounts and database records...")
    try:
        with engine.connect() as conn:
            if "postgresql" in str(engine.url).lower():
                conn.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public;"))
                conn.commit()
            else:
                Base.metadata.drop_all(bind=engine)
    except Exception as e:
        logger.warning(f"Schema reset warning: {e}")
        Base.metadata.drop_all(bind=engine)

    print("All tables cleared.")
    
    # Recreate tables fresh
    Base.metadata.create_all(bind=engine)
    print("Clean database tables created.")

    # Re-seed clean initial achievements, sample lessons, and default admin user
    db = SessionLocal()
    seed_initial_data(db)
    db.close()
    print("Database reset and seeded cleanly!")

if __name__ == "__main__":
    reset_database()
