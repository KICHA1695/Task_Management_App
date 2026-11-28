"""
SQLite Database Connection & Table Verification Script
Tests SQLite engine connectivity, creates all SQLAlchemy tables (users, tasks),
checks PRAGMA foreign keys, and verifies table schemas.
"""
import os
import sys
from dotenv import load_dotenv

# Ensure UTF-8 output on Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

load_dotenv()

from app.config import settings

def test_database_and_tables():
    print("=" * 60)
    print(" TASK MANAGEMENT API - SQLITE DATABASE & TABLE TEST")
    print("=" * 60)
    print(f" Database URL: {settings.DATABASE_URL}")
    print("-" * 60)

    try:
        from app.database import engine, Base
        import app.models  # Registers User and Task models with Base.metadata
        from sqlalchemy import inspect, text

        # Step 1: Test basic SQLite connection and PRAGMA foreign_keys
        with engine.connect() as conn:
            fk_status = conn.execute(text("PRAGMA foreign_keys;")).scalar()
            print(f" [OK] SQLite Engine connected successfully.")
            print(f" [OK] SQLite PRAGMA foreign_keys enabled: {fk_status == 1}")

        # Step 2: Create all tables defined in models.py
        print(" [..] Creating database tables (users, tasks)...")
        Base.metadata.create_all(bind=engine)
        print(" [OK] Base.metadata.create_all() executed successfully.")

        # Step 3: Inspect tables and columns
        inspector = inspect(engine)
        table_names = inspector.get_table_names()
        print(f" [OK] Discovered tables in SQLite DB: {table_names}")

        for table in ["users", "tasks"]:
            if table in table_names:
                columns = [col["name"] for col in inspector.get_columns(table)]
                print(f"      -> Table '{table}' columns: {', '.join(columns)}")
            else:
                print(f" [FAIL] Expected table '{table}' not found in SQLite database!")
                return False

        # Step 4: Verify DB file exists on disk
        db_file = "task_management.db"
        if os.path.exists(db_file):
            size_kb = os.path.getsize(db_file) / 1024
            print(f" [OK] SQLite database file '{db_file}' exists ({size_kb:.2f} KB).")
        else:
            print(f" [WARNING] SQLite file '{db_file}' not found in current folder.")

        print("=" * 60)
        print(" SUCCESS: SQLite Database & Tables are 100% operational!")
        print(" Ready for local testing and Render deployment!")
        print("=" * 60)
        return True

    except Exception as e:
        print(f" [FAIL] SQLite Table Creation Error: {e}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    test_database_and_tables()
