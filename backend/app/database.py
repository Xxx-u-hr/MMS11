from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.config import get_settings
import os
from pathlib import Path

settings = get_settings()

# 获取项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# SQLite数据库路径
DATABASE_URL = f"sqlite:///{BASE_DIR}/mms.db"

# 创建引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite需要这个参数
    echo=False
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 初始化数据库（创建所有表）
def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库已初始化")