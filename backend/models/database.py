from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

Base = declarative_base()

class Citizen(Base):
    __tablename__ = "citizens"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    hashed_id = Column(String, unique=True, nullable=False)
    age_range = Column(String)
    location_zone = Column(String)
    occupation_category = Column(String)
    language_preference = Column(String, default='en')
    notification_frequency = Column(String, default='weekly')
    preferences = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CitizenService(Base):
    __tablename__ = "citizen_services"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    citizen_id = Column(String, nullable=False)
    service_type = Column(String)
    registration_date = Column(DateTime)
    status = Column(String)
    service_metadata = Column(JSON)

class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    citizen_id = Column(String, nullable=False)
    content = Column(Text)
    notification_type = Column(String)
    priority = Column(String)
    status = Column(String, default='pending')
    sent_at = Column(DateTime)
    read_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

class GovernmentService(Base):
    __tablename__ = "government_services"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    category = Column(String)
    description = Column(Text)
    eligibility_criteria = Column(JSON)
    deadlines = Column(JSON)
    documents_required = Column(JSON)
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

# Database initialization
DATABASE_URL = "sqlite:///./data/sqlite/citizens.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
