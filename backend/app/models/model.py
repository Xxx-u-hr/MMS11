from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
import json


class Model(Base):
    __tablename__ = "models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(String(500), nullable=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    created_by = Column(Integer, ForeignKey('users.id'), nullable=False)

    # Model data stored as JSON text
    model_data = Column(Text, nullable=True, default="{}")

    # Version control
    current_version = Column(Integer, default=1)
    current_branch = Column(String(50), default="main")

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="models")
    versions = relationship("Version", back_populates="model", cascade="all, delete-orphan")
    branches = relationship("Branch", back_populates="model", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Model {self.name}>"


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, index=True)
    model_id = Column(Integer, ForeignKey('models.id'), nullable=False)
    created_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    model = relationship("Model", back_populates="branches")

    def __repr__(self):
        return f"<Branch {self.name}>"


class Version(Base):
    __tablename__ = "versions"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey('models.id'), nullable=False)
    version_number = Column(Integer, nullable=False)
    tag = Column(String(100), nullable=True, index=True)
    branch = Column(String(50), default="main")

    # Model data snapshot
    model_data = Column(Text, nullable=True, default="{}")

    # Metadata
    created_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    commit_message = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    model = relationship("Model", back_populates="versions")

    def __repr__(self):
        return f"<Version {self.version_number}>"