from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate

def create_project(db: Session, project: ProjectCreate, created_by: int) -> Project:
    db_project = Project(
        name=project.name,
        description=project.description,
        organization_id=project.organization_id,
        created_by=created_by
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

def get_project_by_id(db: Session, project_id: int) -> Project:
    return db.query(Project).filter(Project.id == project_id).first()

def get_projects_by_organization(db: Session, org_id: int, skip: int = 0, limit: int = 100):
    return db.query(Project).filter(
        Project.organization_id == org_id,
        Project.is_active == True
    ).offset(skip).limit(limit).all()

def update_project(db: Session, project_id: int, project_data: ProjectUpdate) -> Project:
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if db_project:
        update_data = project_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_project, field, value)
        db.commit()
        db.refresh(db_project)
    return db_project

def add_user_to_project(db: Session, project_id: int, user_id: int):
    project = db.query(Project).filter(Project.id == project_id).first()
    user = db.query(User).filter(User.id == user_id).first()
    if project and user and user not in project.users:
        project.users.append(user)
        db.commit()
    return project