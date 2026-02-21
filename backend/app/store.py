
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, DateTime, JSON
from sqlalchemy.sql import func
from app.config import settings
import os

os.makedirs(os.path.dirname(settings.db_path), exist_ok=True)
_engine = create_engine(f'sqlite:///{settings.db_path}', future=True)
SessionLocal = sessionmaker(bind=_engine, future=True)
Base = declarative_base()

class TriageItem(Base):
    __tablename__ = 'triage_items'
    id = Column(Integer, primary_key=True)
    platform = Column(String(16), default='github')
    number = Column(Integer, nullable=False)  # issue number
    title = Column(String(512), nullable=False)
    body = Column(Text)
    url = Column(String(512))
    suggestions = Column(JSON)  # {labels:[], priority:'', assignee:'', duplicates:[numbers]}
    applied = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


def init_db():
    Base.metadata.create_all(_engine)
