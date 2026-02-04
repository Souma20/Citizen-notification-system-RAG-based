from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import hashlib
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from backend.models.database import get_db, Citizen, Notification, GovernmentService
from backend.rag.document_processor import DocumentProcessor
from backend.services.notification_generator import NotificationGenerator

app = FastAPI(title="Citizen Notification System")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
doc_processor = DocumentProcessor()
notif_generator = NotificationGenerator(model_name="llama3:8b")

# Pydantic models
class CitizenCreate(BaseModel):
    national_id: str  # Will be hashed
    age_range: str
    location_zone: str
    occupation_category: str
    language_preference: str = 'en'
    notification_frequency: str = 'weekly'
    registered_services: List[str] = []

class NotificationResponse(BaseModel):
    id: str
    content: str
    priority: str
    created_at: datetime
    status: str

# Routes
@app.get("/")
async def root():
    return {
        "message": "Citizen Notification System API",
        "status": "running",
        "endpoints": {
            "register": "/api/citizens/register",
            "generate": "/api/notifications/generate",
            "notifications": "/api/notifications/{citizen_id}"
        }
    }

@app.post("/api/citizens/register")
async def register_citizen(citizen_data: CitizenCreate, db: Session = Depends(get_db)):
    """Register a new citizen"""
    # Hash the national ID for privacy
    hashed_id = hashlib.sha256(citizen_data.national_id.encode()).hexdigest()
    print(hashed_id)
    
    # Check if already exists
    existing = db.query(Citizen).filter(Citizen.hashed_id == hashed_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Citizen already registered")
    
    # Create citizen
    citizen = Citizen(
        hashed_id=hashed_id,
        age_range=citizen_data.age_range,
        location_zone=citizen_data.location_zone,
        occupation_category=citizen_data.occupation_category,
        language_preference=citizen_data.language_preference,
        notification_frequency=citizen_data.notification_frequency,
        preferences={'registered_services': citizen_data.registered_services}
    )
    
    db.add(citizen)
    db.commit()
    db.refresh(citizen)
    
    return {
        "citizen_id": citizen.id,
        "message": "Citizen registered successfully",
        "hashed_id": hashed_id[:16] + "..."  # Show partial hash
    }

@app.post("/api/notifications/generate/{citizen_id}")
async def generate_notification(citizen_id: str, db: Session = Depends(get_db)):
    """Generate personalized notification for a citizen"""
    # Get citizen
    citizen = db.query(Citizen).filter(Citizen.id == citizen_id).first()
    if not citizen:
        raise HTTPException(status_code=404, detail="Citizen not found")
    
    # Build search query from profile
    query_parts = [
        citizen.age_range,
        citizen.occupation_category,
    ]
    if citizen.preferences and citizen.preferences.get('registered_services'):
        query_parts.extend(citizen.preferences['registered_services'])
    
    query = ' '.join(query_parts)
    
    # Search for relevant services
    relevant_services = doc_processor.search_relevant_services(query, top_k=5)
    
    # Generate notification
    citizen_profile = {
        'age_range': citizen.age_range,
        'location_zone': citizen.location_zone,
        'occupation_category': citizen.occupation_category,
        'registered_services': citizen.preferences.get('registered_services', []) if citizen.preferences else []
    }
    
    notification_content = notif_generator.generate_notification(
        citizen_profile=citizen_profile,
        relevant_services=relevant_services
    )
    
    # Determine priority
    priority = notif_generator.determine_priority(relevant_services)
    
    # Save notification
    notification = Notification(
        citizen_id=citizen_id,
        content=notification_content,
        notification_type='personalized',
        priority=priority,
        status='pending'
    )
    
    db.add(notification)
    db.commit()
    db.refresh(notification)
    
    return {
        "notification_id": notification.id,
        "content": notification.content,
        "priority": notification.priority,
        "relevant_services": len(relevant_services)
    }

@app.get("/api/notifications/{citizen_id}", response_model=List[NotificationResponse])
async def get_citizen_notifications(citizen_id: str, limit: int = 10, db: Session = Depends(get_db)):
    """Get notifications for a citizen"""
    notifications = db.query(Notification)\
        .filter(Notification.citizen_id == citizen_id)\
        .order_by(Notification.created_at.desc())\
        .limit(limit)\
        .all()
    
    return notifications

@app.put("/api/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: str, db: Session = Depends(get_db)):
    """Mark notification as read"""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.status = 'read'
    notification.read_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Notification marked as read"}

@app.get("/api/services")
async def get_services(category: Optional[str] = None, db: Session = Depends(get_db)):
    """Get all government services"""
    query = db.query(GovernmentService)
    if category:
        query = query.filter(GovernmentService.category == category)
    
    services = query.all()
    return services

# Serve frontend
@app.get("/app")
async def serve_frontend():
    return FileResponse("frontend/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.api.main:app", host="0.0.0.0", port=8000, reload=True)


