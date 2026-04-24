from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from app.crud.project import (
    create_project, get_project_by_id, get_projects_by_organization,
    update_project, add_user_to_project
)
from app.security.auth import get_current_user

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("/", response_model=ProjectResponse, status_code=201)
def create_proj(
        project_data: ProjectCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user.role == UserRole.READER:
        raise HTTPException(status_code=403, detail="权限不足")

    return create_project(db, project_data, current_user.id)


@router.get("/", response_model=list[ProjectResponse])
def list_projects_by_org(
        org_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return get_projects_by_organization(db, org_id, skip, limit)


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
        project_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    project = get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    return project


@router.patch("/{project_id}", response_model=ProjectResponse)
def update_proj(
        project_id: int,
        project_data: ProjectUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    project = get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if project.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="权限不足")

    return update_project(db, project_id, project_data)


@router.post("/{project_id}/users/{user_id}")
def add_user_to_proj(
        project_id: int,
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    project = get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if project.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="权限不足")

    return add_user_to_project(db, project_id, user_id)