from rag.document_processor import DocumentProcessor
from models.database import SessionLocal, GovernmentService

def create_embeddings():
    """Create embeddings for all government services"""
    db = SessionLocal()
    
    # Get all services
    services = db.query(GovernmentService).all()
    
    # Convert to dict
    services_data = [
        {
            'id': s.id,
            'title': s.title,
            'category': s.category,
            'description': s.description,
            'content': s.content
        }
        for s in services
    ]
    
    # Process and store
    processor = DocumentProcessor()
    processor.process_and_store_documents(services_data)
    
    print("✓ Embeddings created successfully!")
    db.close()

if __name__ == "__main__":
    create_embeddings()
