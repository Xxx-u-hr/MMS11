from sqlalchemy.orm import Session
from app.models.model import Model, Version, Branch
from app.schemas.model import ModelCreate, ModelUpdate, VersionCreate
from datetime import datetime


def create_model(db: Session, model: ModelCreate, created_by: int) -> Model:
    db_model = Model(
        name=model.name,
        description=model.description,
        project_id=model.project_id,
        created_by=created_by,
        current_branch="main",
        model_data="{}"
    )
    db.add(db_model)
    db.commit()
    db.refresh(db_model)

    # Create main branch
    main_branch = Branch(
        name="main",
        model_id=db_model.id,
        created_by=created_by
    )
    db.add(main_branch)
    db.commit()

    return db_model


def get_model_by_id(db: Session, model_id: int) -> Model:
    return db.query(Model).filter(Model.id == model_id).first()


def get_models_by_project(db: Session, project_id: int, skip: int = 0, limit: int = 100):
    return db.query(Model).filter(Model.project_id == project_id).offset(skip).limit(limit).all()


def update_model(db: Session, model_id: int, model_data: ModelUpdate) -> Model:
    db_model = db.query(Model).filter(Model.id == model_id).first()
    if db_model:
        update_data = model_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_model, field, value)
        db_model.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_model)
    return db_model


def create_version(db: Session, model_id: int, version_create: VersionCreate, created_by: int) -> Version:
    model = db.query(Model).filter(Model.id == model_id).first()
    if not model:
        return None

    db_version = Version(
        model_id=model_id,
        version_number=model.current_version + 1,
        tag=version_create.tag,
        branch=version_create.branch,
        model_data=model.model_data,
        created_by=created_by,
        commit_message=version_create.commit_message
    )

    model.current_version += 1
    db.add(db_version)
    db.commit()
    db.refresh(db_version)
    return db_version


def get_version_history(db: Session, model_id: int, skip: int = 0, limit: int = 50):
    return db.query(Version).filter(Version.model_id == model_id).order_by(
        Version.created_at.desc()
    ).offset(skip).limit(limit).all()


def create_branch(db: Session, model_id: int, branch_name: str, created_by: int) -> Branch:
    model = db.query(Model).filter(Model.id == model_id).first()
    if not model:
        return None

    db_branch = Branch(
        name=branch_name,
        model_id=model_id,
        created_by=created_by
    )
    db.add(db_branch)
    db.commit()
    db.refresh(db_branch)
    return db_branch


def get_branches(db: Session, model_id: int):
    return db.query(Branch).filter(Branch.model_id == model_id).all()