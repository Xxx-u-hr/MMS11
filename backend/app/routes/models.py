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
from app.security.permissions import (
    check_author_or_admin,
    check_project_author_or_admin,
    check_project_readable
)

router = APIRouter(prefix="/api/models", tags=["models"])


@router.post("/", response_model=ModelResponse, status_code=201)
def create_mdl(
        model_data: ModelCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    创建新模型

    权限要求: Author 或 Admin

    【预留】具体模型数据操作在MDK集成后补全
    """
    check_author_or_admin(current_user)
    return create_model(db, model_data, current_user.id)


@router.get("/project/{project_id}", response_model=list[ModelResponse])
def get_models_in_project(
        project_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取项目中的所有模型

    权限要求: 至少有项目读权限
    """
    check_project_readable(db, current_user, project_id)
    return get_models_by_project(db, project_id, skip, limit)


@router.get("/{model_id}", response_model=ModelResponse)
def get_model(
        model_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取模型详情

    权限要求: 所有认证用户
    """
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
    """
    更新模型

    权限要求: 模型创建者、项目管理员或系统管理员

    【预留】具体模型数据更新在MDK集成后补全
    """
    model = get_model_by_id(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")

    if model.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="权限不足")

    return update_model(db, model_id, model_data)


@router.post("/{model_id}/versions", response_model=VersionResponse, status_code=201)
def create_mdl_version(
        model_id: int,
        version_data: VersionCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    创建模型版本

    权限要求: Author 或 Admin

    【预留】具体版本管理在MDK集成后补全
    """
    check_author_or_admin(current_user)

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
    """
    获取模型版本历史

    权限要求: 所有认证用户
    """
    return get_version_history(db, model_id, skip, limit)


@router.post("/{model_id}/branches", response_model=BranchResponse, status_code=201)
def create_mdl_branch(
        model_id: int,
        branch_name: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    创建模型分支

    权限要求: Author 或 Admin

    【预留】具体分支管理在MDK集成后补全
    """
    check_author_or_admin(current_user)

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
    """
    获取模型所有分支

    权限要求: 所有认证用户
    """
    return get_branches(db, model_id)