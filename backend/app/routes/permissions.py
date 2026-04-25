from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.models.user import User
from app.security.auth import get_current_user
from app.security.permissions import (
    check_admin_role,
    check_org_admin,
    check_project_admin
)
from app.crud.permission import (
    assign_org_permission,
    assign_project_permission,
    get_org_members,
    get_project_members,
    get_org_members_count,
    get_project_members_count,
    remove_org_permission,
    remove_project_permission,
    get_user_organizations,
    get_user_projects
)

router = APIRouter(prefix="/api/permissions", tags=["permissions"])


class PermissionAssign(BaseModel):
    """权限分配请求"""
    permission: str  # 'admin', 'author', 'reader'


class PermissionResponse(BaseModel):
    """权限分配响应"""
    user_id: int
    resource_id: int
    permission: str
    assigned_at: datetime

    class Config:
        from_attributes = True


# ======================== 组织权限管理接口 ========================

@router.post("/organizations/{org_id}/users/{user_id}", status_code=201)
def assign_organization_permission(
        org_id: int,
        user_id: int,
        perm_data: PermissionAssign,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    为组织成员分配权限

    权限要求: 系统管理员或组织管理员

    权限级别:
    - admin: 管理员（可管理成员、配置组织）
    - author: 编辑者（可创建项目、编辑内容）
    - reader: 读者（只读权限）
    """
    check_org_admin(db, current_user, org_id)

    try:
        result = assign_org_permission(
            db,
            user_id,
            org_id,
            perm_data.permission
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    return {
        "message": "权限分配成功",
        "user_id": user_id,
        "organization_id": org_id,
        "permission": result.permission.value,
        "assigned_at": result.assigned_at.isoformat()
    }


@router.get("/organizations/{org_id}/members")
def list_organization_members(
        org_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取组织成员列表

    权限要求: 系统管理员或组织管理员
    """
    check_org_admin(db, current_user, org_id)

    members = get_org_members(db, org_id, skip, limit)
    total = get_org_members_count(db, org_id)

    return {
        "organization_id": org_id,
        "total": total,
        "skip": skip,
        "limit": limit,
        "members": [
            {
                "user_id": m.user_id,
                "username": m.user.username,
                "email": m.user.email,
                "full_name": m.user.full_name,
                "permission": m.permission.value,
                "is_active": m.user.is_active,
                "assigned_at": m.assigned_at.isoformat()
            }
            for m in members
        ]
    }


@router.patch("/organizations/{org_id}/users/{user_id}")
def update_organization_permission(
        org_id: int,
        user_id: int,
        perm_data: PermissionAssign,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    修改组织成员权限

    权限要求: 系统管理员或组织管理员
    """
    check_org_admin(db, current_user, org_id)

    try:
        result = assign_org_permission(
            db,
            user_id,
            org_id,
            perm_data.permission
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    return {
        "message": "权限修改成功",
        "user_id": user_id,
        "organization_id": org_id,
        "permission": result.permission.value,
        "assigned_at": result.assigned_at.isoformat()
    }


@router.delete("/organizations/{org_id}/users/{user_id}", status_code=200)
def remove_organization_member(
        org_id: int,
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    移除组织成员

    权限要求: 系统管理员或组织管理员
    """
    check_org_admin(db, current_user, org_id)

    success = remove_org_permission(db, user_id, org_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="权限记录不存在"
        )

    return {
        "message": "成员已移除",
        "user_id": user_id,
        "organization_id": org_id
    }


@router.get("/users/{user_id}/organizations")
def get_user_org_list(
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取用户所属的所有组织

    权限要求: 用户本身或系统管理员
    """
    if current_user.id != user_id:
        check_admin_role(current_user)

    org_perms = get_user_organizations(db, user_id, skip, limit)

    return {
        "user_id": user_id,
        "total": len(org_perms),
        "organizations": [
            {
                "organization_id": p.organization_id,
                "organization_name": p.organization.name,
                "permission": p.permission.value,
                "assigned_at": p.assigned_at.isoformat()
            }
            for p in org_perms
        ]
    }


# ======================== 项目权限管理接口 ========================

@router.post("/projects/{project_id}/users/{user_id}", status_code=201)
def assign_project_permission_endpoint(
        project_id: int,
        user_id: int,
        perm_data: PermissionAssign,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    为项目成员分配权限

    权限要求: 系统管理员或项目管理员

    权限级别:
    - admin: 管理员（可管理成员、配置项目）
    - author: 编辑者（可上传模型、编辑内容）
    - reader: 读者（只读权限）
    """
    check_project_admin(db, current_user, project_id)

    try:
        result = assign_project_permission(
            db,
            user_id,
            project_id,
            perm_data.permission
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    return {
        "message": "权限分配成功",
        "user_id": user_id,
        "project_id": project_id,
        "permission": result.permission.value,
        "assigned_at": result.assigned_at.isoformat()
    }


@router.get("/projects/{project_id}/members")
def list_project_members(
        project_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取项目成员列表

    权限要求: 系统管理员或项目管理员
    """
    check_project_admin(db, current_user, project_id)

    members = get_project_members(db, project_id, skip, limit)
    total = get_project_members_count(db, project_id)

    return {
        "project_id": project_id,
        "total": total,
        "skip": skip,
        "limit": limit,
        "members": [
            {
                "user_id": m.user_id,
                "username": m.user.username,
                "email": m.user.email,
                "full_name": m.user.full_name,
                "permission": m.permission.value,
                "is_active": m.user.is_active,
                "assigned_at": m.assigned_at.isoformat()
            }
            for m in members
        ]
    }


@router.patch("/projects/{project_id}/users/{user_id}")
def update_project_permission(
        project_id: int,
        user_id: int,
        perm_data: PermissionAssign,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    修改项目成员权限

    权限要求: 系统管理员或项目管理员
    """
    check_project_admin(db, current_user, project_id)

    try:
        result = assign_project_permission(
            db,
            user_id,
            project_id,
            perm_data.permission
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    return {
        "message": "权限修改成功",
        "user_id": user_id,
        "project_id": project_id,
        "permission": result.permission.value,
        "assigned_at": result.assigned_at.isoformat()
    }


@router.delete("/projects/{project_id}/users/{user_id}", status_code=200)
def remove_project_member(
        project_id: int,
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    移除项目成员

    权限要求: 系统管理员或项目管理员
    """
    check_project_admin(db, current_user, project_id)

    success = remove_project_permission(db, user_id, project_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="权限记录不存在"
        )

    return {
        "message": "成员已移除",
        "user_id": user_id,
        "project_id": project_id
    }


@router.get("/users/{user_id}/projects")
def get_user_project_list(
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取用户所属的所有项目

    权限要求: 用户本身或系统管理员
    """
    if current_user.id != user_id:
        check_admin_role(current_user)

    proj_perms = get_user_projects(db, user_id, skip, limit)

    return {
        "user_id": user_id,
        "total": len(proj_perms),
        "projects": [
            {
                "project_id": p.project_id,
                "project_name": p.project.name,
                "permission": p.permission.value,
                "assigned_at": p.assigned_at.isoformat()
            }
            for p in proj_perms
        ]
    }