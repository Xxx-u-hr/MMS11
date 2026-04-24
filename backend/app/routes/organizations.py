from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.organization import OrganizationCreate, OrganizationResponse, OrganizationUpdate
from app.crud.organization import (
    create_organization, get_organization_by_id, get_all_organizations,
    update_organization, add_user_to_organization
)
from app.security.auth import get_current_user

router = APIRouter(prefix="/api/organizations", tags=["organizations"])


@router.post("/", response_model=OrganizationResponse, status_code=201)
def create_org(
        org_data: OrganizationCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if current_user.role == UserRole.READER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    return create_organization(db, org_data, current_user.id)


@router.get("/", response_model=list[OrganizationResponse])
def list_organizations(
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return get_all_organizations(db, skip, limit)


@router.get("/{org_id}", response_model=OrganizationResponse)
def get_organization(
        org_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    org = get_organization_by_id(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="组织不存在")
    return org


@router.patch("/{org_id}", response_model=OrganizationResponse)
def update_org(
        org_id: int,
        org_data: OrganizationUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    org = get_organization_by_id(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="组织不存在")

    if org.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="权限不足")

    return update_organization(db, org_id, org_data)


@router.post("/{org_id}/users/{user_id}")
def add_user_to_org(
        org_id: int,
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    org = get_organization_by_id(db, org_id)
    if not org:
        raise HTTPException(status_code=404, detail="组织不存在")

    if org.created_by != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="权限不足")

    return add_user_to_organization(db, org_id, user_id)