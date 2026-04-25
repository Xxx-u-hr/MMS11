from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.models.permission import PermissionType, OrganizationUserPermission, ProjectUserPermission


# ============ 系统级别角色检查 ============

def check_admin_role(user: User):
    """
    检查用户是否为系统管理员
    抛出异常如果不是admin角色
    """
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="仅系统管理员可执行此操作"
        )


def check_author_or_admin(user: User):
    """
    检查用户是否为作者或管理员
    """
    if user.role not in [UserRole.AUTHOR, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足，需要作者或管理员角色"
        )


def check_active_user(user: User):
    """
    检查用户是否处于活跃状态
    """
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户账户已被停用，请联系管理员"
        )


# ============ 权限查询函数 ============

def get_org_permission(db: Session, user_id: int, org_id: int) -> str:
    """
    获取用户在组织中的权限级别
    返回: 'admin', 'author', 'reader', 或 None
    """
    perm = db.query(OrganizationUserPermission).filter(
        OrganizationUserPermission.user_id == user_id,
        OrganizationUserPermission.organization_id == org_id
    ).first()
    return perm.permission.value if perm else None


def get_project_permission(db: Session, user_id: int, project_id: int) -> str:
    """
    获取用户在项目中的权限级别
    返回: 'admin', 'author', 'reader', 或 None
    """
    perm = db.query(ProjectUserPermission).filter(
        ProjectUserPermission.user_id == user_id,
        ProjectUserPermission.project_id == project_id
    ).first()
    return perm.permission.value if perm else None


# ============ 组织级权限检查 ============

def check_org_admin(db: Session, user: User, org_id: int):
    """
    检查用户是否为组织管理员
    - 系统管理员自动拥有所有组织权限
    - 否则检查该组织的权限表
    """
    if user.role == UserRole.ADMIN:
        return True

    perm = get_org_permission(db, user.id, org_id)
    if perm != PermissionType.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足：需要组织管理员权限"
        )
    return True


def check_org_author_or_admin(db: Session, user: User, org_id: int):
    """
    检查用户是否至少拥有组织编辑权限
    """
    if user.role == UserRole.ADMIN:
        return True

    perm = get_org_permission(db, user.id, org_id)
    if perm not in [PermissionType.ADMIN.value, PermissionType.AUTHOR.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足：需要编辑权限或以上"
        )
    return True


def check_org_readable(db: Session, user: User, org_id: int):
    """
    检查用户是否至少拥有组织读权限
    """
    if user.role == UserRole.ADMIN:
        return True

    perm = get_org_permission(db, user.id, org_id)
    if perm is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足：无法访问该组织"
        )
    return True


# ============ 项目级权限检查 ============

def check_project_admin(db: Session, user: User, project_id: int):
    """
    检查用户是否为项目管理员
    """
    if user.role == UserRole.ADMIN:
        return True

    perm = get_project_permission(db, user.id, project_id)
    if perm != PermissionType.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足：需要项目管理员权限"
        )
    return True


def check_project_author_or_admin(db: Session, user: User, project_id: int):
    """
    检查用户是否至少拥有项目编辑权限
    """
    if user.role == UserRole.ADMIN:
        return True

    perm = get_project_permission(db, user.id, project_id)
    if perm not in [PermissionType.ADMIN.value, PermissionType.AUTHOR.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足：需要编辑权限或以上"
        )
    return True


def check_project_readable(db: Session, user: User, project_id: int):
    """
    检查用户是否至少拥有项目读权限
    """
    if user.role == UserRole.ADMIN:
        return True

    perm = get_project_permission(db, user.id, project_id)
    if perm is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足：无法访问该项目"
        )
    return True