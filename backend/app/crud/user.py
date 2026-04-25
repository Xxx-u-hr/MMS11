from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate
from app.security.auth import get_password_hash
from datetime import datetime


def create_user(db: Session, user: UserCreate) -> User:
    """
    创建新用户

    参数:
        db: 数据库会话
        user: 用户创建数据

    返回:
        创建的用户对象
    """
    # 验证并标准化角色
    valid_roles = [role.value for role in UserRole]
    role = user.role.lower() if hasattr(user, 'role') and user.role else "reader"

    if role not in valid_roles:
        role = "reader"  # 无效角色默认为reader

    db_user = User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=get_password_hash(user.password),
        role=UserRole(role),
        is_active=True,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, username: str) -> User:
    """
    根据用户名获取用户

    返回:
        用户对象或None
    """
    return db.query(User).filter(User.username == username).first()


def get_user_by_id(db: Session, user_id: int) -> User:
    """
    根据用户ID获取用户

    返回:
        用户对象或None
    """
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> User:
    """
    根据邮箱获取用户

    返回:
        用户对象或None
    """
    return db.query(User).filter(User.email == email).first()


def get_all_users(db: Session, skip: int = 0, limit: int = 100):
    """
    获取所有用户列表（分页）
    """
    return db.query(User).offset(skip).limit(limit).all()


def get_users_by_role(db: Session, role: str, skip: int = 0, limit: int = 100):
    """
    根据角色筛选用户
    """
    return db.query(User).filter(User.role == role).offset(skip).limit(limit).all()


def update_user(db: Session, user_id: int, user_data: UserUpdate) -> User:
    """
    更新用户信息

    参数:
        user_id: 要更新的用户ID
        user_data: 更新数据

    返回:
        更新后的用户对象或None
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None

    # 更新角色
    if hasattr(user_data, 'role') and user_data.role:
        valid_roles = [role.value for role in UserRole]
        if user_data.role.lower() in valid_roles:
            user.role = UserRole(user_data.role.lower())

    # 更新活跃状态
    if hasattr(user_data, 'is_active') and user_data.is_active is not None:
        user.is_active = user_data.is_active

    # 更新全名
    if hasattr(user_data, 'full_name') and user_data.full_name:
        user.full_name = user_data.full_name

    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return user


def deactivate_user(db: Session, user_id: int) -> User:
    """
    停用用户账户

    返回:
        更新后的用户对象或None
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.is_active = False
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user


def activate_user(db: Session, user_id: int) -> User:
    """
    激活用户账户

    返回:
        更新后的用户对象或None
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.is_active = True
        user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user


def get_active_users_count(db: Session) -> int:
    """获取活跃用户总数"""
    return db.query(User).filter(User.is_active == True).count()


def delete_user(db: Session, user_id: int) -> bool:
    """
    删除用户（谨慎使用）

    返回:
        True 如果删除成功
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
        return True
    return False