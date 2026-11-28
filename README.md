# Task Management REST API (FastAPI + SQLite + Render Ready)

An industry-standard, production-ready **Task Management REST API** built with **Python 3.13**, **FastAPI**, **SQLAlchemy ORM**, and **SQLite 3**.

Configured for **zero-cost deployment on Render's free Web Service tier**, featuring secure user registration, token-based authentication using **OAuth2 Password Bearer** and **JWT**, salted **Bcrypt** password hashing, tenant data isolation, centralized exception handling, structured latency logging, and 100% automated test coverage with **Pytest**.

---

## 🚀 Key Features

- **Authentication & Security**:
  - Secure account registration with duplicate email and username validation.
  - Salted password hashing via Bcrypt.
  - Stateless JSON Web Token (JWT) issuance and verification with expiration.
  - Interactive "Authorize" modal in Swagger UI.
- **Task Management (CRUD)**:
  - Create, read, update (partial and full), and delete tasks.
  - Strict **Tenant Data Isolation**: Users can only view and manage their own tasks.
  - Anti-enumeration design (returns `404 Not Found` for other users' tasks).
- **Production Architecture**:
  - Centralized settings validation using `pydantic-settings`.
  - Zero-configuration embedded SQLite database (`connect_args={"check_same_thread": False}`).
  - SQLite foreign key constraint enforcement via `PRAGMA foreign_keys=ON;`.
  - Global exception handlers for `400`, `401`, `403`, `404`, `422`, and `500`.
  - Request/response timing middleware with structured logging.
  - Database automatic transaction rollback safety.
- **Testing & DevOps**:
  - Comprehensive integration test suite (20 tests) using `pytest` and `fastapi.testclient`.
  - 1-click Render deployment blueprint (`render.yaml`).
  - Production `Dockerfile`.
  - Optional MySQL-to-SQLite data migration script (`migrate_mysql_to_sqlite.py`).

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Language** | Python 3.13 | Core programming language |
| **Web Framework** | FastAPI 0.115+ | High-performance asynchronous REST API framework |
| **Server** | Uvicorn (ASGI) | Lightning-fast ASGI web server |
| **Database** | SQLite 3 | Zero-configuration file-based relational database |
| **ORM** | SQLAlchemy 2.0+ | Object Relational Mapping and query abstraction |
| **Validation** | Pydantic v2 & Pydantic-Settings | Data validation, type hints, and environment loading |
| **Security** | Python-JOSE & Passlib (Bcrypt) | JWT encoding/decoding and password hashing |
| **Testing** | Pytest & HTTPX | Automated unit and integration testing |
| **Cloud Hosting** | Render (Free Web Service) | Cloud hosting platform |

---

## 📁 Project Architecture

```text
Task_Management_App/
│
├── app/
│   ├── __init__.py             # Package marker
│   ├── main.py                 # Application entry point, error handlers & middleware
│   ├── config.py               # Pydantic Settings configuration loader
│   ├── database.py             # SQLAlchemy engine, sessionmaker & Base (SQLite configured)
│   ├── models.py               # Database ORM models (User, Task)
│   ├── schemas.py              # Pydantic validation schemas
│   ├── security.py             # Password hashing & JWT token utilities
│   ├── dependencies.py         # FastAPI dependency injection (get_db, get_current_user)
│   │
│   └── routes/
│       ├── __init__.py         # Package marker
│       ├── auth.py             # Authentication endpoints (/register, /login, /me)
│       └── tasks.py            # User-scoped task CRUD endpoints
│
├── tests/
│   ├── __init__.py             # Package marker
│   ├── conftest.py             # Shared Pytest fixtures (client, test users)
│   ├── test_auth.py            # Integration tests for auth & security
│   └── test_tasks.py           # Integration tests for task CRUD & isolation
│
├── .env                        # Local secret credentials (git-ignored)
├── .env.example                # Template for environment configuration
├── .gitignore                  # Git ignore rules (protects .env, venv, *.db)
├── requirements.txt            # Pinned project dependencies
├── Dockerfile                  # Multi-stage production container image
├── render.yaml                 # 1-click Render Blueprint specification
├── test_db.py                  # SQLite database connection test & table initializer
└── migrate_mysql_to_sqlite.py  # Safe data migration script from MySQL to SQLite
```

---

## 🗄️ Database Design

### 1. `users` Table
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | Primary Key, Autoincrement | Unique user ID |
| `username` | VARCHAR(50) | Unique, Index, Not Null | Unique handle (3–50 chars) |
| `email` | VARCHAR(100) | Unique, Index, Not Null | RFC-compliant email address |
| `hashed_password` | VARCHAR(255) | Not Null | Salted Bcrypt password hash |
| `created_at` | DATETIME | Not Null, Default `CURRENT_TIMESTAMP` | Account creation timestamp |

### 2. `tasks` Table
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INTEGER | Primary Key, Autoincrement | Unique task ID |
| `title` | VARCHAR(150) | Index, Not Null | Task title (1–150 chars) |
| `description` | TEXT | Nullable | Detailed description |
| `completed` | BOOLEAN | Not Null, Default `FALSE` | Status flag |
| `created_at` | DATETIME | Not Null, Default `CURRENT_TIMESTAMP` | Task creation timestamp |
| `updated_at` | DATETIME | Not Null, Default `CURRENT_TIMESTAMP` | Auto-updates on edit |
| `user_id` | INTEGER | Foreign Key (`users.id`), `ON DELETE CASCADE` | Owner ID |

---

## 💻 Local Setup Instructions

### 1. Prerequisites
- Python 3.13+ installed.
- Git installed.

### 2. Clone and Open Project
```powershell
git clone https://github.com/KICHA1695/Task_Management_App.git
cd Task_Management_App
```

### 3. Create & Activate Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5. Verify SQLite Connection & Create Tables
```powershell
.\venv\Scripts\python.exe test_db.py
```

### 6. Start Local API Server
```powershell
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
Navigate to **`http://127.0.0.1:8000/docs`** to access the interactive Swagger UI!

---

## 🧪 Running Automated Tests

Run the full integration test suite with `pytest`:
```powershell
.\venv\Scripts\python.exe -m pytest tests/ -v
```

All 20 tests verify:
- Registration, duplicate detection, and Bcrypt hashing.
- OAuth2 login and JWT expiration.
- Task CRUD operations and pagination.
- Cross-tenant data isolation and anti-enumeration.
- Proper HTTP response codes (`200`, `201`, `204`, `400`, `401`, `403`, `404`, `422`).

---

## ☁️ Deploying to Render (Free Tier Step-by-Step)

### Option 1: Render Web Dashboard (Manual Setup)
1. Go to [Render.com](https://render.com) and create an account.
2. Click **New +** -> Select **Web Service**.
3. Connect your GitHub repository: `KICHA1695/Task_Management_App`.
4. Configure the service settings:
   - **Name**: `task-management-api`
   - **Region**: Choose closest to you (e.g., Oregon or Frankfurt).
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: `Free`
5. Click **Advanced** -> Add **Environment Variables**:
   - `DATABASE_URL` = `sqlite:///./task_management.db`
   - `SECRET_KEY` = `your_secure_secret_key_or_render_generated_value`
   - `ALGORITHM` = `HS256`
   - `ACCESS_TOKEN_EXPIRE_MINUTES` = `60`
6. Click **Create Web Service**.
7. Render will build and deploy your API! Once deployed, visit `https://<your-app-name>.onrender.com/docs`.

### Option 2: Render Blueprints (Automatic with `render.yaml`)
1. On the Render Dashboard, click **New +** -> Select **Blueprint**.
2. Connect your GitHub repository.
3. Render automatically reads `render.yaml`, configures the Python runtime, builds dependencies, generates a secure random `SECRET_KEY`, and launches the service!

### ⚠️ Note on Render Free Tier Ephemeral Storage
Render's free tier uses an **ephemeral filesystem**:
- If the free instance spins down due to 15 minutes of inactivity, any changes written to `task_management.db` reset to the build state.
- On startup, the application's `lifespan` handler automatically initializes all tables and creates a demo user (`id=1`), ensuring the API is always online, functioning, and testable for portfolio demonstrations without paying for managed databases.

---

## 📦 Data Migration from MySQL (Optional)

If you have existing data in a local MySQL database that you want to copy into SQLite:
```powershell
.\venv\Scripts\python.exe migrate_mysql_to_sqlite.py --password YOUR_MYSQL_PASSWORD
```
This script safely copies `users` and `tasks` without deleting or altering your MySQL database.
