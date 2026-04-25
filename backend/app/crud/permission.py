from sqlalchemy.orm import Session
from datetime import datetime
from app.models.permission import (
    OrganizationUserPermission,
    ProjectUserPermission,
    PermissionType
)


# ============ 组织权限操作 ============

def assign_org_permission(
        db: Session,
        user_id: int,
        org_id: int,
        permission: str
) -> OrganizationUserPermission:
    """
    分配或更新用户的组织权限

    参数:
        user_id: 用户ID
        org_id: 组织ID
        permission: 权限级别 ('admin', 'author', 'reader')

    返回:
        OrganizationUserPermission 对象
    """
    # 标准化权限值
    permission = permission.lower()
    if permission not in ['admin', 'author', 'reader']:
        raise ValueError(f"无效的权限值: {permission}")

    # 检查是否已存在该权限
    existing = db.query(OrganizationUserPermission).filter(
        OrganizationUserPermission.user_id == user_id,
        OrganizationUserPermission.organization_id == org_id
    ).first()

    if existing:
        # 更新现有权限
        existing.permission = PermissionType(permission)
        existing.assigned_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing

    # 创建新权限
    new_perm = OrganizationUserPermission(
        user_id=user_id,
        organization_id=org_id,
        permission=PermissionType(permission),
        assigned_at=datetime.utcnow()
    )
    db.add(new_perm)
    db.commit()
    db.refresh(new_perm)
    return new_perm


def get_org_permission_record(
        db: Session,
        user_id: int,
        org_id: int
) -> OrganizationUserPermission:
    """
    获取用户在组织中的权限记录
    """
    return db.query(OrganizationUserPermission).filter(
        OrganizationUserPermission.user_id == user_id,
        OrganizationUserPermission.organization_id == org_id
    ).first()


def get_org_members(
        db: Session,
        org_id: int,
        skip: int = 0,
        limit: int = 100
):
    """
    获取组织中的所有成员及其权限
    """
    return db.query(OrganizationUserPermission).filter(
        OrganizationUserPermission.organization_id == org_id
    ).offset(skip).limit(limit).all()


def get_org_members_count(db: Session, org_id: int) -> int:
    """
    获取组织成员总数
    """
    return db.query(OrganizationUserPermission).filter(
        OrganizationUserPermission.organization_id == org_id
    ).count()


def remove_org_permission(
        db: Session,
        user_id: int,
        org_id: int
) -> bool:
    """
    移除用户的组织权限

    返回:
        True 如果删除成功，False 如果记录不存在
    """
    perm = db.query(OrganizationUserPermission).filter(
        OrganizationUserPermission.user_id == user_id,
        OrganizationUserPermission.organization_id == org_id
    ).first()

    if perm:
        db.delete(perm)
        db.commit()
        return True
    return False


def get_user_organizations(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 100
):
    """
    获取用户所属的所有组织
    """
    return db.query(OrganizationUserPermission).filter(
        OrganizationUserPermission.user_id == user_id
    ).offset(skip).limit(limit).all()


# ============ 项目权限操作 ============

def assign_project_permission(
        db: Session,
        user_id: int,
        project_id: int,
        permission: str
) -> ProjectUserPermission:
    """
    分配或更新用户的项目权限

    参数:
        user_id: 用户ID
        project_id: 项目ID
        permission: 权限级别 ('admin', 'author', 'reader')

    返回:
        ProjectUserPermission 对象
    """
    # 标准化权限值
    permission = permission.lower()
    if permission not in ['admin', 'author', 'reader']:
        raise ValueError(f"无效的权限值: {permission}")

    # 检查是否已存在该权限
    existing = db.query(ProjectUserPermission).filter(
        ProjectUserPermission.user_id == user_id,
        ProjectUserPermission.project_id == project_id
    ).first()

    if existing:
        # 更新现有权限
        existing.permission = PermissionType(permission)
        existing.assigned_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        return existing

    # 创建新权限
    new_perm = ProjectUserPermission(
        user_id=user_id,
        project_id=project_id,
        permission=PermissionType(permission),
        assigned_at=datetime.utcnow()
    )
    db.add(new_perm)
    db.commit()
    db.refresh(new_perm)
    return new_perm


def get_project_permission_record(
        db: Session,
        user_id: int,
        project_id: int
) -> ProjectUserPermission:
    """
    获取用户在项目中的权限记录
    """
    return db.query(ProjectUserPermission).filter(
        ProjectUserPermission.user_id == user_id,
        ProjectUserPermission.project_id == project_id
    ).first()


def get_project_members(
        db: Session,
        project_id: int,
        skip: int = 0,
        limit: int = 100
):
    """
    获取项目中的所有成员及其权限
    """
    return db.query(ProjectUserPermission).filter(
        ProjectUserPermission.project_id == project_id
    ).offset(skip).limit(limit).all()


def get_project_members_count(db: Session, project_id: int) -> int:
    """
    获取项目成员总数
    """
    return db.query(ProjectUserPermission).filter(
        ProjectUserPermission.project_id == project_id
    ).count()


def remove_project_permission(
        db: Session,
        user_id: int,
        project_id: int
) -> bool:
    """
    移除用户的项目权限

    返回:
        True 如果删除成功，False 如果记录不存在
    """
    perm = db.query(ProjectUserPermission).filter(
        ProjectUserPermission.user_id == user_id,
        ProjectUserPermission.project_id == project_id
    ).first()

    if perm:
        db.delete(perm)
        db.commit()
        return True
    return False


def get_user_projects(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 100
):
    """
    获取用户所属的所有项目
    """
    return db.query(ProjectUserPermission).filter(
        ProjectUserPermission.user_id == user_id
    ).offset(skip).limit(limit).all()