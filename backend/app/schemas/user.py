from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    """用户基础信息"""
    username: str
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """用户创建（注册）请求"""
    password: str
    role: Optional[str] = "reader"  # 支持: admin, author, reader


class UserResponse(UserBase):
    """用户响应信息"""
    id: int
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """用户信息更新请求"""
    role: Optional[str] = None
    is_active: Optional[bool] = None
    full_name: Optional[str] = None


class Token(BaseModel):
    """登录令牌响应"""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """令牌数据"""
    username: Optional[str] = None