from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any


class ModelBase(BaseModel):
    name: str
    description: Optional[str] = None


class ModelCreate(ModelBase):
    project_id: int


class ModelUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    model_data: Optional[str] = None


class ModelResponse(ModelBase):
    id: int
    project_id: int
    current_version: int
    current_branch: str
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class VersionCreate(BaseModel):
    tag: Optional[str] = None
    branch: str = "main"
    commit_message: Optional[str] = None


class VersionResponse(BaseModel):
    id: int
    version_number: int
    tag: Optional[str]
    branch: str
    created_by: int
    commit_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class BranchResponse(BaseModel):
    id: int
    name: str
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True