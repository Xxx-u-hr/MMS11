from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
import enum


class PermissionType(str, enum.Enum):
    """权限类型"""
    ADMIN = "admin"
    AUTHOR = "author"
    READER = "reader"


class OrganizationUserPermission(Base):
    """组织级用户权限"""
    __tablename__ = "organization_user_permissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey('organizations.id'), nullable=False, index=True)
    permission = Column(Enum(PermissionType), default=PermissionType.READER)
    assigned_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User")
    organization = relationship("Organization")

    def __repr__(self):
        return f"<OrgPermission user_id={self.user_id} org_id={self.organization_id}>"


class ProjectUserPermission(Base):
    """项目级用户权限"""
    __tablename__ = "project_user_permissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False, index=True)
    permission = Column(Enum(PermissionType), default=PermissionType.READER)
    assigned_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User")
    project = relationship("Project")

    def __repr__(self):
        return f"<ProjectPermission user_id={self.user_id} project_id={self.project_id}>"