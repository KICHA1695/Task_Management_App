"""
Main Application Entry Point
Configures FastAPI application, global logging, error handlers, and middleware.
"""
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import models
from app.config import settings
from app.database import SessionLocal, engine
from app.routes import auth, tasks

# Configure structured application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("task_management_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager runs before the API starts receiving requests.
    Creates tables if missing and ensures a default demo user exists for testing.
    """
    logger.info("Initializing database tables...")
    models.Base.metadata.create_all(bind=engine)

    # Ensure demo user exists for testing
    db = SessionLocal()
    try:
        demo_user = db.query(models.User).filter(models.User.id == 1).first()
        if not demo_user:
            demo_user = models.User(
                id=1,
                username="demo_user",
                email="demo@example.com",
                hashed_password="mock_password_hash_for_testing",
            )
            db.add(demo_user)
            db.commit()
            logger.info("Demo user verified/created.")
    finally:
        db.close()

    yield
    logger.info("Shutting down Task Management REST API...")


app = FastAPI(
    title=settings.APP_NAME,
    description="Industry-standard Task Management REST API built with FastAPI, SQLAlchemy, and MySQL.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# ==========================================
# HTTP LOGGING MIDDLEWARE
# ==========================================
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Intercepts each HTTP request to log client IP, method, path, status, and duration in ms.
    """
    start_time = time.time()
    client_ip = request.client.host if request.client else "unknown"

    response = await call_next(request)

    duration_ms = (time.time() - start_time) * 1000
    logger.info(
        f"{client_ip} - \"{request.method} {request.url.path}\" "
        f"Status: {response.status_code} ({duration_ms:.2f}ms)"
    )
    return response


# ==========================================
# CENTRALIZED EXCEPTION HANDLERS
# ==========================================
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Handles standard HTTP exceptions (400, 401, 403, 404).
    Produces a consistent, clean JSON error structure.
    """
    logger.warning(
        f"HTTP {exc.status_code} on {request.method} {request.url.path}: {exc.detail}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status_code": exc.status_code,
            "detail": exc.detail,
            "path": request.url.path,
        },
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handles Pydantic input validation failures (422 Unprocessable Entity).
    Formats errors into a human-readable list of invalid fields and explanations.
    """
    logger.warning(f"Validation error on {request.method} {request.url.path}")
    formatted_errors = []
    for err in exc.errors():
        field = " -> ".join(str(loc) for loc in err.get("loc", []))
        formatted_errors.append({"field": field, "message": err.get("msg")})

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status_code": 422,
            "detail": "Request payload validation failed.",
            "errors": formatted_errors,
            "path": request.url.path,
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all handler for unexpected application crashes (500 Internal Server Error).
    Logs the full traceback internally while shielding sensitive system info from the client.
    """
    logger.error(
        f"Unhandled Server Error on {request.method} {request.url.path}: {str(exc)}",
        exc_info=True,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status_code": 500,
            "detail": "An internal server error occurred. Our engineering team has been notified.",
            "path": request.url.path,
        },
    )


# ==========================================
# ROUTE CONTROLLERS
# ==========================================
app.include_router(auth.router)
app.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])


@app.get("/", tags=["Root"])
def root():
    """Root health check and documentation index."""
    return {
        "message": "Welcome to the Task Management REST API!",
        "documentation": "/docs",
        "status": "online",
        "version": "1.0.0",
    }


@app.get("/error-demo/{code}", tags=["Error Demonstration"])
def error_demonstration(code: int):
    """
    Educational endpoint for testing all HTTP error codes and JSON structures.
    Supported codes: 400, 401, 403, 404, 500.
    """
    if code == 400:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sample 400 Bad Request: Malformed request or rule violation.",
        )
    elif code == 401:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sample 401 Unauthorized: Invalid or missing token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    elif code == 403:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sample 403 Forbidden: You do not have permission to access this resource.",
        )
    elif code == 404:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sample 404 Not Found: Requested resource was not found.",
        )
    elif code == 500:
        raise RuntimeError("Simulated unexpected server crash to trigger 500 handler.")

    return {"status_code": code, "message": f"Demonstration endpoint for status {code}."}
