from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from pydantic import BaseModel
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserResponse, Token, UserUpdate
from app.crud.user import (
    create_user,
    get_user_by_username,
    get_user_by_id,
    update_user,
    get_all_users,
    get_users_by_role,
    deactivate_user,
    activate_user,
    get_active_users_count
)
from app.security.auth import verify_password, create_access_token, get_current_user
from app.security.permissions import check_admin_role, check_active_user
from app.config import get_settings

router = APIRouter(prefix="/api/auth", tags=["auth"])
settings = get_settings()


class LoginRequest(BaseModel):
    """登录请求"""
    username: str
    password: str


class RoleChangeRequest(BaseModel):
    """管理员修改用户角色请求"""
    role: str


# ======================== 公开接口 ========================

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    用户注册

    支持的角色:
    - admin: 系统管理员（可管理用户和系统配置）
    - author: 编辑者（可创建和编辑模型）
    - reader: 读者（只读权限） [默认]

    请求示例:
    {
        "username": "john_doe",
        "email": "john@example.com",
        "password": "secure_password",
        "full_name": "John Doe",
        "role": "author"
    }
    """
    # 检查用户名是否已存在
    db_user = get_user_by_username(db, user_data.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 创建新用户
    user = create_user(db, user_data)
    return user


@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录

    返回访问令牌（有效期30分钟）

    请求示例:
    {
        "username": "john_doe",
        "password": "secure_password"
    }
    """
    # 验证用户名和密码
    user = get_user_by_username(db, login_data.username)
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    # 检查用户是否被停用
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户账户已被停用，请联系管理员"
        )

    # 生成访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    获取当前登录用户的信息

    需要提供有效的Bearer token
    """
    check_active_user(current_user)
    return current_user


# ======================== Admin 专用接口 ========================

@router.get("/admin/users", response_model=list[UserResponse])
def list_all_users(
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取所有用户列表（分页）

    权限要求: 系统管理员
    """
    check_admin_role(current_user)
    return get_all_users(db, skip, limit)


@router.get("/admin/users/role/{role}", response_model=list[UserResponse])
def list_users_by_role(
        role: str,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    按角色筛选用户列表

    权限要求: 系统管理员

    支持的角色: admin, author, reader
    """
    check_admin_role(current_user)

    # 验证角色是否有效
    valid_roles = ['admin', 'author', 'reader']
    if role.lower() not in valid_roles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的角色，支持: {', '.join(valid_roles)}"
        )

    return get_users_by_role(db, role.lower(), skip, limit)


@router.get("/admin/users/count")
def get_users_count(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取用户统计信息

    权限要求: 系统管理员
    """
    check_admin_role(current_user)

    total_users = len(get_all_users(db, 0, 999999))
    active_users = get_active_users_count(db)
    inactive_users = total_users - active_users

    return {
        "total_users": total_users,
        "active_users": active_users,
        "inactive_users": inactive_users
    }


@router.get("/admin/users/{user_id}", response_model=UserResponse)
def get_user_detail(
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取指定用户详情

    权限要求: 系统管理员或用户本身
    """
    target_user = get_user_by_id(db, user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 如果不是查看自己，则需要管理员权限
    if current_user.id != user_id:
        check_admin_role(current_user)

    return target_user


@router.patch("/admin/users/{user_id}", response_model=UserResponse)
def update_user_info(
        user_id: int,
        user_data: UserUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    更新用户信息

    权限要求: 系统管理员

    可更新字段:
    - role: 用户角色 (admin, author, reader)
    - is_active: 是否激活
    - full_name: 用户全名
    """
    check_admin_role(current_user)

    target_user = get_user_by_id(db, user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    updated_user = update_user(db, user_id, user_data)
    return updated_user


@router.post("/admin/users/{user_id}/deactivate")
def deactivate_user_endpoint(
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    停用用户账户

    权限要求: 系统管理员

    被停用的用户无法登录
    """
    check_admin_role(current_user)

    target_user = get_user_by_id(db, user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 防止管理员自己停用自己
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能停用自己"
        )

    deactivate_user(db, user_id)

    return {
        "message": "用户已停用",
        "user_id": user_id
    }


@router.post("/admin/users/{user_id}/activate")
def activate_user_endpoint(
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    激活用户账户

    权限要求: 系统管理员

    激活已停用的用户，使其能够登录
    """
    check_admin_role(current_user)

    target_user = get_user_by_id(db, user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    activate_user(db, user_id)

    return {
        "message": "用户已激活",
        "user_id": user_id
    }


@router.post("/admin/users/{user_id}/change-role")
def change_user_role(
        user_id: int,
        role_data: RoleChangeRequest,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    修改用户角色

    权限要求: 系统管理员

    支持的角色: admin, author, reader
    """
    check_admin_role(current_user)

    # 验证角色
    valid_roles = ['admin', 'author', 'reader']
    role = role_data.role.lower()
    if role not in valid_roles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无效的角色，支持: {', '.join(valid_roles)}"
        )

    target_user = get_user_by_id(db, user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    user_update = UserUpdate(role=role)
    updated_user = update_user(db, user_id, user_update)

    return {
        "message": "用户角色已修改",
        "user_id": user_id,
        "new_role": updated_user.role.value
    }