"""
MySQL Database Connection & Table Verification Script
Tests connectivity to MySQL, creates the database if missing,
creates all SQLAlchemy tables (users, tasks), and verifies table schemas.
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

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "task_management")

def test_database_and_tables():
    print("=" * 60)
    print(" TASK MANAGEMENT API - DATABASE & TABLE SETUP TEST")
    print("=" * 60)
    print(f" Connecting to MySQL at: {DB_HOST}:{DB_PORT}")
    print(f" MySQL User            : {DB_USER}")
    print(f" Target Database       : {DB_NAME}")
    print("-" * 60)

    # Step 1: Verify MySQL connection and auto-create DB if missing
    try:
        import pymysql
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
            charset="utf8mb4",
        )
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        conn.commit()
        conn.close()
        print(f" [OK] MySQL Server reached and database '{DB_NAME}' verified.")
    except pymysql.err.OperationalError as e:
        error_code, error_msg = e.args[0], e.args[1]
        print(f" [FAIL] MySQL Connection Error (Code {error_code}):")
        print(f"        {error_msg}")
        return False
    except Exception as e:
        print(f" [FAIL] Unexpected error: {e}")
        return False

    # Step 2: Create all tables defined in models.py using SQLAlchemy metadata
    try:
        from app.database import engine, Base
        import app.models  # Registers User and Task with Base.metadata
        from sqlalchemy import inspect

        print(" [..] Creating database tables (users, tasks)...")
        Base.metadata.create_all(bind=engine)
        print(" [OK] Base.metadata.create_all() executed successfully.")

        # Step 3: Inspect tables and columns using SQLAlchemy Inspector
        inspector = inspect(engine)
        table_names = inspector.get_table_names()
        print(f" [OK] Discovered tables in '{DB_NAME}': {table_names}")

        for table in ["users", "tasks"]:
            if table in table_names:
                columns = [col["name"] for col in inspector.get_columns(table)]
                print(f"      -> Table '{table}' columns: {', '.join(columns)}")
            else:
                print(f" [FAIL] Expected table '{table}' not found in database!")
                return False

        print("=" * 60)
        print(" SUCCESS: Module 3 complete! Tables 'users' and 'tasks' are live in MySQL.")
        print(" You are ready to move on to Module 4 (Pydantic Schemas)!")
        print("=" * 60)
        return True

    except Exception as e:
        print(f" [FAIL] SQLAlchemy Table Creation Error: {e}")
        print("=" * 60)
        return False

if __name__ == "__main__":
    test_database_and_tables()
