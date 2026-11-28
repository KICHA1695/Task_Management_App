"""
Environment Verification Script
Runs checks on installed dependencies and displays their versions.
Compatible with all Windows terminal encodings.
"""
import sys

# Ensure UTF-8 output if supported, else fallback gracefully
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def check_environment():
    print("=" * 60)
    print(" TASK MANAGEMENT API - ENVIRONMENT VERIFICATION")
    print("=" * 60)
    print(f" Python Executable : {sys.executable}")
    print(f" Python Version    : {sys.version.split()[0]}")
    print("-" * 60)

    packages = [
        ("FastAPI", "fastapi"),
        ("Uvicorn", "uvicorn"),
        ("SQLAlchemy", "sqlalchemy"),
        ("PyMySQL", "pymysql"),
        ("Pydantic", "pydantic"),
        ("Pydantic Settings", "pydantic_settings"),
        ("Python JOSE (JWT)", "jose"),
        ("Passlib", "passlib"),
        ("Bcrypt", "bcrypt"),
        ("Python Multipart", "multipart"),
        ("Python Dotenv", "dotenv"),
        ("Pytest", "pytest"),
        ("HTTPX", "httpx"),
    ]

    all_ok = True
    for display_name, module_name in packages:
        try:
            mod = __import__(module_name)
            ver = getattr(mod, "__version__", "Installed")
            print(f" [OK] {display_name:<22} -> Version: {ver}")
        except ImportError as e:
            print(f" [FAIL] {display_name:<20} -> Error: {e}")
            all_ok = False

    print("=" * 60)
    if all_ok:
        print(" SUCCESS: Module 1 environment setup is 100% complete.")
        print(" All required packages are installed and ready!")
    else:
        print(" ERROR: Some packages are missing. Check the errors above.")
    print("=" * 60)

if __name__ == "__main__":
    check_environment()
