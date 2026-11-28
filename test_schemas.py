"""
Pydantic Schema Validation Test Script
Tests input validation, error trapping, and ORM serialization for all schemas.
"""
import sys
from datetime import datetime, timezone
from pydantic import ValidationError

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

from app.schemas import (
    UserCreate,
    UserLogin,
    UserResponse,
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    Token,
    TokenData,
)

def test_schemas():
    print("=" * 60)
    print(" TASK MANAGEMENT API - PYDANTIC SCHEMAS TEST")
    print("=" * 60)

    # 1. Test Valid User Registration Schema
    try:
        valid_user = UserCreate(
            username="alice_dev",
            email="alice@example.com",
            password="StrongPassword123!",
        )
        print(f" [OK] UserCreate validation passed: {valid_user.username} <{valid_user.email}>")
    except ValidationError as e:
        print(f" [FAIL] Valid UserCreate failed unexpectedly: {e}")
        return False

    # 2. Test Invalid Email Rejection
    try:
        UserCreate(
            username="bad_email_user",
            email="not-an-email-address",
            password="StrongPassword123!",
        )
        print(" [FAIL] UserCreate allowed an invalid email!")
        return False
    except ValidationError:
        print(" [OK] UserCreate correctly rejected invalid email ('not-an-email-address').")

    # 3. Test Short Password Rejection (< 6 chars)
    try:
        UserCreate(
            username="short_pwd_user",
            email="user@test.com",
            password="123",
        )
        print(" [FAIL] UserCreate allowed a password shorter than 6 characters!")
        return False
    except ValidationError:
        print(" [OK] UserCreate correctly rejected password shorter than 6 chars.")

    # 4. Test UserResponse Serialization (Ensures password hash is excluded)
    class FakeUserORM:
        def __init__(self):
            self.id = 1
            self.username = "alice_dev"
            self.email = "alice@example.com"
            self.hashed_password = "$2b$12$super_secret_hashed_password_string"
            self.created_at = datetime.now(timezone.utc)

    user_resp = UserResponse.model_validate(FakeUserORM())
    user_dict = user_resp.model_dump()
    if "hashed_password" not in user_dict and user_dict["username"] == "alice_dev":
        print(f" [OK] UserResponse safely serialized user (id={user_resp.id}) WITHOUT exposing password hash.")
    else:
        print(" [FAIL] UserResponse leaked hashed_password or failed serialization!")
        return False

    # 5. Test Task Creation & Update Schemas
    task = TaskCreate(title="Build REST API", description="Use FastAPI and MySQL", completed=False)
    print(f" [OK] TaskCreate validation passed: '{task.title}'")

    task_update = TaskUpdate(completed=True)
    print(f" [OK] TaskUpdate partial validation passed (completed={task_update.completed})")

    # 6. Test TaskResponse Serialization
    class FakeTaskORM:
        def __init__(self):
            self.id = 42
            self.title = "Build REST API"
            self.description = "Use FastAPI and MySQL"
            self.completed = True
            self.created_at = datetime.now(timezone.utc)
            self.updated_at = datetime.now(timezone.utc)
            self.user_id = 1

    task_resp = TaskResponse.model_validate(FakeTaskORM())
    print(f" [OK] TaskResponse serialized task id={task_resp.id} for user_id={task_resp.user_id}")

    # 7. Test Token Schemas
    token = Token(access_token="sample.jwt.token", token_type="bearer")
    token_data = TokenData(username="alice_dev", user_id=1)
    print(f" [OK] Token schemas validated: type='{token.token_type}', user='{token_data.username}'")

    print("=" * 60)
    print(" SUCCESS: Module 4 complete! All Pydantic Schemas are verified.")
    print(" You are ready to move on to Module 5 (Task CRUD Operations)!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    test_schemas()
