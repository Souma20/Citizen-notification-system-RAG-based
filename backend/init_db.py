from models.database import init_db, SessionLocal, GovernmentService
from datetime import datetime
import json

def seed_sample_data():
    """Add sample government services"""
    db = SessionLocal()
    
    sample_services = [
        {
            "title": "Business License Renewal",
            "category": "Business Services",
            "description": "Annual renewal of business operating license",
            "eligibility_criteria": {"occupation": ["self-employed", "business-owner"]},
            "deadlines": [{"date": "2024-03-31", "description": "Annual renewal deadline"}],
            "documents_required": ["Previous license", "Tax clearance", "Proof of address"],
            "content": """Business License Renewal Notice:
            All business owners must renew their operating licenses annually.
            Deadline: March 31st each year.
            Required documents: Previous license copy, tax clearance certificate, updated proof of business address.
            Fee: Based on business category.
            Penalty for late renewal: 10% additional fee per month.
            You can renew online or visit nearest municipal office."""
        },
        {
            "title": "Property Tax Payment",
            "category": "Tax Services",
            "description": "Annual property tax payment for homeowners",
            "eligibility_criteria": {"occupation": ["homeowner", "property-owner"]},
            "deadlines": [{"date": "2024-04-30", "description": "First installment due"}],
            "documents_required": ["Property deed", "Previous tax receipt"],
            "content": """Property Tax Payment Notice:
            Annual property tax is calculated based on property value and location zone.
            Payment can be made in two installments: April 30 and September 30.
            5% discount for early payment (before March 15).
            Online payment available through government portal.
            Required: Property identification number and previous year's receipt."""
        },
        {
            "title": "Senior Citizen Healthcare Benefits",
            "category": "Healthcare",
            "description": "Free healthcare services for citizens aged 65+",
            "eligibility_criteria": {"age_range": ["65+"]},
            "deadlines": [],
            "documents_required": ["Age proof", "Residence proof", "Income certificate"],
            "content": """Senior Citizen Healthcare Program:
            Free healthcare benefits for citizens aged 65 and above.
            Benefits include: Annual health checkup, medicine subsidies, emergency care.
            How to apply: Visit nearest health center with required documents.
            Valid for one year from registration date.
            Renewal required annually with updated documents."""
        },
        {
            "title": "Youth Employment Scheme",
            "category": "Employment",
            "description": "Job placement assistance for young adults",
            "eligibility_criteria": {"age_range": ["18-29"]},
            "deadlines": [{"date": "2024-02-28", "description": "Registration deadline"}],
            "documents_required": ["Age proof", "Education certificates", "Resume"],
            "content": """Youth Employment Scheme 2024:
            Government initiative to provide job placement for youth aged 18-29.
            Free skill training and job matching services.
            Registration deadline: February 28, 2024.
            Required documents: Age proof, educational certificates, updated resume.
            Training duration: 2-6 months based on skill level.
            Placement assistance in government and private sectors."""
        },
        {
            "title": "Small Business Grant Program",
            "category": "Business Services",
            "description": "Financial assistance for small businesses",
            "eligibility_criteria": {"occupation": ["self-employed", "entrepreneur"]},
            "deadlines": [{"date": "2024-03-15", "description": "Application deadline"}],
            "documents_required": ["Business plan", "Financial statements", "Registration certificate"],
            "content": """Small Business Grant Program:
            Grants up to $50,000 for eligible small businesses.
            Focus areas: Technology, manufacturing, services.
            Eligibility: Business operating for 1+ years, revenue under $500K.
            Application deadline: March 15, 2024.
            Required: Detailed business plan, last 2 years financial statements.
            Selection based on growth potential and job creation."""
        }
    ]
    
    for service_data in sample_services:
        service = GovernmentService(**service_data)
        db.add(service)
    
    db.commit()
    db.close()
    print("✓ Database seeded with sample government services")

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("✓ Database tables created")
    
    print("Seeding sample data...")
    seed_sample_data()
    print("✓ Setup complete!")
