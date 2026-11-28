"""
Safe MySQL to SQLite Data Migration Script
Transfers existing User and Task records from MySQL to SQLite.
Preserves primary keys, foreign key relationships, timestamps, and password hashes.
Does NOT alter, drop, or delete any data in the MySQL database.
"""
import argparse
import os
import sys
from dotenv import load_dotenv

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

load_dotenv()

def migrate():
    parser = argparse.ArgumentParser(description="Migrate records from MySQL to SQLite.")
    parser.add_argument("--host", default=os.getenv("MYSQL_HOST", "localhost"), help="MySQL host")
    parser.add_argument("--port", type=int, default=int(os.getenv("MYSQL_PORT", "3306")), help="MySQL port")
    parser.add_argument("--user", default=os.getenv("MYSQL_USER", "root"), help="MySQL user")
    parser.add_argument("--password", default=os.getenv("MYSQL_PASSWORD", ""), help="MySQL password")
    parser.add_argument("--database", default=os.getenv("MYSQL_DATABASE", "task_management"), help="MySQL database name")
    args = parser.parse_args()

    print("=" * 60)
    print(" TASK MANAGEMENT API - MYSQL TO SQLITE DATA MIGRATION")
    print("=" * 60)

    try:
        import pymysql
    except ImportError:
        print(" [!] PyMySQL is not installed. To run data migration from MySQL:")
        print("     pip install pymysql")
        print("=" * 60)
        return False

    print(f" Source: MySQL ({args.user}@{args.host}:{args.port}/{args.database})")
    print(f" Target: SQLite (./task_management.db)")
    print("-" * 60)

    try:
        mysql_conn = pymysql.connect(
            host=args.host,
            user=args.user,
            password=args.password,
            port=args.port,
            database=args.database,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
        )
        print(" [OK] Connected to source MySQL database.")
    except Exception as e:
        print(f" [INFO] Could not connect to MySQL: {e}")
        print("        To run migration: python migrate_mysql_to_sqlite.py --password YOUR_MYSQL_PASSWORD")
        print("        If MySQL is offline or not needed, SQLite is already active with fresh tables.")
        print("=" * 60)
        return False

    from app.database import Base, SessionLocal, engine
    from app.models import Task, User

    Base.metadata.create_all(bind=engine)
    sqlite_session = SessionLocal()

    try:
        with mysql_conn.cursor() as cursor:
            cursor.execute("SELECT id, username, email, hashed_password, created_at FROM users ORDER BY id ASC;")
            mysql_users = cursor.fetchall()

            cursor.execute("SELECT id, title, description, completed, created_at, updated_at, user_id FROM tasks ORDER BY id ASC;")
            mysql_tasks = cursor.fetchall()

        print(f" [OK] Found {len(mysql_users)} users and {len(mysql_tasks)} tasks in MySQL.")

        migrated_users = 0
        for u in mysql_users:
            existing = sqlite_session.query(User).filter(User.id == u["id"]).first()
            if not existing:
                sqlite_user = User(
                    id=u["id"],
                    username=u["username"],
                    email=u["email"],
                    hashed_password=u["hashed_password"],
                    created_at=u["created_at"],
                )
                sqlite_session.add(sqlite_user)
                migrated_users += 1
        sqlite_session.commit()
        print(f" [OK] Successfully migrated {migrated_users} new users into SQLite.")

        migrated_tasks = 0
        for t in mysql_tasks:
            existing_t = sqlite_session.query(Task).filter(Task.id == t["id"]).first()
            if not existing_t:
                sqlite_task = Task(
                    id=t["id"],
                    title=t["title"],
                    description=t["description"],
                    completed=bool(t["completed"]),
                    created_at=t["created_at"],
                    updated_at=t["updated_at"],
                    user_id=t["user_id"],
                )
                sqlite_session.add(sqlite_task)
                migrated_tasks += 1
        sqlite_session.commit()
        print(f" [OK] Successfully migrated {migrated_tasks} new tasks into SQLite.")

        print("=" * 60)
        print(" SUCCESS: Data migration completed safely!")
        print(" All relationships, IDs, and passwords preserved.")
        print("=" * 60)
        return True

    except Exception as e:
        sqlite_session.rollback()
        print(f" [FAIL] Migration error: {e}")
        print("=" * 60)
        return False
    finally:
        sqlite_session.close()
        mysql_conn.close()

if __name__ == "__main__":
    migrate()
