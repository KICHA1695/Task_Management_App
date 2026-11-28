"""
User-Specific Task Management Route Handlers
Implements secure CRUD REST endpoints where all operations are strictly scoped
to the currently authenticated user.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.dependencies import get_current_user, get_db

router = APIRouter()


@router.post(
    "/",
    response_model=schemas.TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task for current user",
)
def create_task(
    task_in: schemas.TaskCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new task owned by the currently authenticated user.
    - Requires valid JWT Bearer token.
    - Automatically links user_id to current_user.id.
    - Returns HTTP 201 Created with saved task details.
    """
    new_task = models.Task(
        title=task_in.title,
        description=task_in.description,
        completed=task_in.completed,
        user_id=current_user.id,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@router.get(
    "/",
    response_model=List[schemas.TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="Retrieve all tasks owned by current user",
)
def get_all_tasks(
    skip: int = Query(0, ge=0, description="Number of tasks to skip (pagination)"),
    limit: int = Query(100, ge=1, le=100, description="Max number of tasks to return"),
    completed: Optional[bool] = Query(None, description="Filter tasks by completion status"),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retrieve all tasks that belong strictly to the authenticated user.
    Never exposes tasks created by other users.
    Supports pagination and completion filtering.
    """
    query = db.query(models.Task).filter(models.Task.user_id == current_user.id)
    if completed is not None:
        query = query.filter(models.Task.completed == completed)

    tasks = query.offset(skip).limit(limit).all()
    return tasks


@router.get(
    "/{id}",
    response_model=schemas.TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a specific task by ID (own task only)",
)
def get_task_by_id(
    id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retrieve details of a single task by ID.
    Enforces ownership:
    Returns HTTP 404 Not Found if the task does not exist OR belongs to another user.
    """
    task = (
        db.query(models.Task)
        .filter(models.Task.id == id, models.Task.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {id} not found.",
        )
    return task


@router.put(
    "/{id}",
    response_model=schemas.TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a task by ID (own task only)",
)
def update_task(
    id: int,
    task_in: schemas.TaskUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update an existing task owned by the authenticated user.
    Supports partial updates.
    Returns HTTP 404 Not Found if the task does not exist OR belongs to another user.
    """
    task = (
        db.query(models.Task)
        .filter(models.Task.id == id, models.Task.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {id} not found.",
        )

    update_data = task_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task by ID (own task only)",
)
def delete_task(
    id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a task owned by the authenticated user.
    Returns HTTP 204 No Content upon success.
    Returns HTTP 404 Not Found if the task does not exist OR belongs to another user.
    """
    task = (
        db.query(models.Task)
        .filter(models.Task.id == id, models.Task.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {id} not found.",
        )

    db.delete(task)
    db.commit()
    return None
