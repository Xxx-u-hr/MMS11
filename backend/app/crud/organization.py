from sqlalchemy.orm import Session
from app.models.organization import Organization
from app.models.user import User
from app.schemas.organization import OrganizationCreate, OrganizationUpdate

def create_organization(db: Session, org: OrganizationCreate, created_by: int) -> Organization:
    db_org = Organization(
        name=org.name,
        description=org.description,
        created_by=created_by
    )
    db.add(db_org)
    db.commit()
    db.refresh(db_org)
    return db_org

def get_organization_by_id(db: Session, org_id: int) -> Organization:
    return db.query(Organization).filter(Organization.id == org_id).first()

def get_all_organizations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Organization).filter(Organization.is_active == True).offset(skip).limit(limit).all()

def update_organization(db: Session, org_id: int, org_data: OrganizationUpdate) -> Organization:
    db_org = db.query(Organization).filter(Organization.id == org_id).first()
    if db_org:
        update_data = org_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_org, field, value)
        db.commit()
        db.refresh(db_org)
    return db_org

def add_user_to_organization(db: Session, org_id: int, user_id: int):
    org = db.query(Organization).filter(Organization.id == org_id).first()
    user = db.query(User).filter(User.id == user_id).first()
    if org and user and user not in org.users:
        org.users.append(user)
        db.commit()
    return org