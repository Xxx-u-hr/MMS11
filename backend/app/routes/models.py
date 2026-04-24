from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.model import (
    ModelCreate, ModelResponse, ModelUpdate,
    VersionCreate, VersionResponse, BranchResponse
)
from app.crud.model import (
    create_model, get_model_by_id, get_models_by_project, update_model,
    create_version, get_version_history, create_branch, get_branches
)
from app.security.auth import get_current_user

router = APIRouter(prefix="/api/models", tags=["models"])


@router.post("/", response_model=ModelResponse, status_code=201)
def create_mdl(
        model_data: ModelCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user.role == UserRole.READER:
        raise HTTPException(status_code=403, detail="权限不足")

    return create_model(db, model_data, current_user.id)


@router.get("/project/{project_id}", response_model=list[ModelResponse])
def get_models_in_project(
        project_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return get_models_by_project(db, project_id, skip, limit)


@router.get("/{model_id}", response_model=ModelResponse)
def get_model(
        model_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    model = get_model_by_id(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")
    return model


@router.patch("/{model_id}", response_model=ModelResponse)
def update_mdl(
        model_id: int,
        model_data: ModelUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    model = get_model_by_id(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")

    if model.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="权限不足")

    return update_model(db, model_id, model_data)


@router.post("/{model_id}/versions", response_model=VersionResponse)
def create_mdl_version(
        model_id: int,
        version_data: VersionCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user.role == UserRole.READER:
        raise HTTPException(status_code=403, detail="权限不足")

    version = create_version(db, model_id, version_data, current_user.id)
    if not version:
        raise HTTPException(status_code=404, detail="模型不存在")
    return version


@router.get("/{model_id}/versions", response_model=list[VersionResponse])
def get_mdl_versions(
        model_id: int,
        skip: int = 0,
        limit: int = 50,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return get_version_history(db, model_id, skip, limit)


@router.post("/{model_id}/branches", response_model=BranchResponse)
def create_mdl_branch(
        model_id: int,
        branch_name: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user.role == UserRole.READER:
        raise HTTPException(status_code=403, detail="权限不足")

    branch = create_branch(db, model_id, branch_name, current_user.id)
    if not branch:
        raise HTTPException(status_code=404, detail="模型不存在")
    return branch


@router.get("/{model_id}/branches", response_model=list[BranchResponse])
def get_mdl_branches(
        model_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return get_branches(db, model_id)