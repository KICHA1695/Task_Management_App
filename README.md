# Task Management REST API

An industry-standard, production-ready **Task Management REST API** built with **Python 3.13**, **FastAPI**, **SQLAlchemy ORM**, and **MySQL 8.0**.

Features secure user registration, token-based authentication using **OAuth2 Password Bearer** and **JWT**, salted **Bcrypt** password hashing, tenant data isolation, centralized exception handling, structured latency logging, and 100% automated test coverage with **Pytest**.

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
  - Global exception handlers for `400`, `401`, `403`, `404`, `422`, and `500`.
  - Request/response timing middleware with structured logging.
  - Database connection pool health-checks (`pool_pre_ping=True`) and automatic transaction rollback safety.
- **Testing & DevOps**:
  - Comprehensive integration test suite using `pytest` and `fastapi.testclient`.
  - Multi-stage `Dockerfile` and `docker-compose.yml`.

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Language** | Python 3.13 | Core programming language |
| **Web Framework** | FastAPI 0.115+ | High-performance asynchronous REST API framework |
| **Server** | Uvicorn (ASGI) | Lightning-fast ASGI web server |
| **Database** | MySQL 8.0 | Relational database management system |
| **ORM** | SQLAlchemy 2.0+ | Object Relational Mapping and query abstraction |
| **Driver** | PyMySQL | Pure-Python MySQL network driver |
| **Validation** | Pydantic v2 & Pydantic-Settings | Data validation, type hints, and environment loading |
| **Security** | Python-JOSE & Passlib (Bcrypt) | JWT encoding/decoding and password hashing |
| **Testing** | Pytest & HTTPX | Automated unit and integration testing |
| **Containerization** | Docker & Docker Compose | Containerized application deployment |

---

## 📁 Project Architecture

```text
Task_Management_App/
│
├── app/
│   ├── __init__.py             # Package marker
│   ├── main.py                 # Application entry point, error handlers & middleware
│   ├── config.py               # Pydantic Settings configuration loader
│   ├── database.py             # SQLAlchemy engine, sessionmaker & Base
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
├── .gitignore                  # Git ignore rules
├── requirements.txt            # Pinned project dependencies
├── Dockerfile                  # Multi-stage production container image
├── docker-compose.yml          # Local MySQL + API container setup
├── verify_setup.py             # Environment verification script
└── test_db.py                  # Database connection test & table initializer
```

---

## 🗄️ Database Design

### 1. `users` Table
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | Primary Key, Auto-Increment | Unique user ID |
| `username` | VARCHAR(50) | Unique, Index, Not Null | Unique handle (3–50 chars) |
| `email` | VARCHAR(100) | Unique, Index, Not Null | RFC-compliant email address |
| `hashed_password` | VARCHAR(255) | Not Null | Salted Bcrypt password hash |
| `created_at` | DATETIME | Not Null, Default `CURRENT_TIMESTAMP` | Account creation timestamp |

### 2. `tasks` Table
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | INT | Primary Key, Auto-Increment | Unique task ID |
| `title` | VARCHAR(150) | Index, Not Null | Task title (1–150 chars) |
| `description` | TEXT | Nullable | Detailed description |
| `completed` | BOOLEAN | Not Null, Default `FALSE` | Status flag |
| `created_at` | DATETIME | Not Null, Default `CURRENT_TIMESTAMP` | Task creation timestamp |
| `updated_at` | DATETIME | Not Null, Default `CURRENT_TIMESTAMP` | Auto-updates on edit |
| `user_id` | INT | Foreign Key (`users.id`), `ON DELETE CASCADE` | Owner ID |

**Relationship**: One-to-Many (`User.tasks` <-> `Task.owner`). When a user account is deleted, all owned tasks are deleted automatically (`cascade="all, delete-orphan"`).

---

## 💻 Local Setup Instructions

### 1. Prerequisites
- Python 3.13+ installed.
- MySQL 8.0 server installed and running.
- Git installed.

### 2. Clone and Open Project
```powershell
git clone https://github.com/your-username/Task_Management_App.git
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

### 5. Configure Environment Variables
Create a `.env` file in the project root:
```env
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=task_management

# Security & JWT Configuration
SECRET_KEY=09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 6. Verify Connection & Create Tables
```powershell
.\venv\Scripts\python.exe test_db.py
```

### 7. Start Local API Server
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

## 📡 REST API Reference

| Method | Endpoint | Access | Description | Success Code |
|---|---|---|---|---|
| `GET` | `/` | Public | API Health Check and Index | `200 OK` |
| `POST` | `/auth/register` | Public | Register new user account | `201 Created` |
| `POST` | `/auth/login` | Public | Login with credentials, receive JWT | `200 OK` |
| `GET` | `/auth/me` | Authenticated | Get profile of logged-in user | `200 OK` |
| `POST` | `/tasks/` | Authenticated | Create new task for current user | `201 Created` |
| `GET` | `/tasks/` | Authenticated | Retrieve current user's tasks | `200 OK` |
| `GET` | `/tasks/{id}` | Authenticated | Get specific task by ID | `200 OK` |
| `PUT` | `/tasks/{id}` | Authenticated | Update task details | `200 OK` |
| `DELETE` | `/tasks/{id}` | Authenticated | Delete task permanently | `204 No Content` |
| `GET` | `/error-demo/{code}` | Public | Demo for 400, 401, 403, 404, 500 | Variable |

---

## ☁️ Production Deployment

### Option A: Docker Deployment (Recommended)
Run the entire stack (FastAPI + MySQL) locally or on any cloud VPS:
```bash
docker-compose up --build -d
```
The API is live at `http://localhost:8000/docs`.

### Option B: Cloud Deployment (Render / Railway / AWS EC2)
1. **Database**: Provision a managed MySQL instance (e.g., AWS RDS, PlanetScale, or Aiven MySQL).
2. **Environment Variables**: Set the production database credentials in your cloud dashboard:
   - `DB_HOST=<managed_db_host>`
   - `DB_PORT=3306`
   - `DB_USER=<db_username>`
   - `DB_PASSWORD=<secure_db_password>`
   - `DB_NAME=task_management`
   - `SECRET_KEY=<generate_random_64_character_hex_key>`
3. **Start Command**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 4
   ```

---

## 🔒 Security Best Practices

1. **Never commit `.env`**: `.env` is listed in `.gitignore`. Secrets must only be injected via environment variables.
2. **Generate Strong Secret Keys**: Use Python's `secrets` module for production tokens:
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
3. **Enforce HTTPS**: In production, always terminate SSL/TLS using a reverse proxy like Nginx, Cloudflare, or AWS ALB.
