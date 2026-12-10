"""
FastAPI application for GSIS.

Provides REST API for scholarship management.
"""
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from scraper.api.schemas import (
    ScholarshipCreate,
    ScholarshipUpdate,
    ScholarshipResponse,
    HealthResponse
)
from scraper.database.connection import get_db, init_db
from scraper.database.repository import ScholarshipRepository
from scraper.database.models import ScholarshipDB
from scraper.app.models.scholarship import (
    Scholarship,
    FundingType,
    EligibilityLevel,
    ApplicationStatus,
    CitizenshipRequirement,
    ApplicationMethod
)
from scraper.utils.logging import get_logger


logger = get_logger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Global Scholarship Intelligence System",
    description="API for managing and searching scholarships",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    logger.info("Starting GSIS API...")
    init_db()
    logger.info("Database initialized")


@app.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint.
    
    Returns system status and basic statistics.
    """
    repository = ScholarshipRepository(db)
    total = repository.count()
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        database="connected",
        total_scholarships=total
    )


@app.get("/scholarships", response_model=List[ScholarshipResponse])
def get_scholarships(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get all scholarships with pagination.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
    """
    repository = ScholarshipRepository(db)
    scholarships = repository.get_all(skip=skip, limit=limit)
    return scholarships


@app.get("/scholarships/{scholarship_id}", response_model=ScholarshipResponse)
def get_scholarship(scholarship_id: int, db: Session = Depends(get_db)):
    """
    Get a specific scholarship by ID.
    
    Args:
        scholarship_id: Scholarship ID
    """
    repository = ScholarshipRepository(db)
    scholarship = repository.get_by_id(scholarship_id)
    
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found")
    
    return scholarship


@app.post("/scholarships", response_model=ScholarshipResponse, status_code=201)
def create_scholarship(
    scholarship: ScholarshipCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new scholarship.
    
    Args:
        scholarship: Scholarship data
    """
    repository = ScholarshipRepository(db)
    
    # Convert API schema to domain model
    domain_scholarship = _api_to_domain(scholarship)
    
    # Create in database
    db_scholarship = repository.create(domain_scholarship)
    
    logger.info(f"Created scholarship via API: {db_scholarship.id}")
    return db_scholarship


@app.patch("/scholarships/{scholarship_id}", response_model=ScholarshipResponse)
def update_scholarship(
    scholarship_id: int,
    scholarship: ScholarshipUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing scholarship.
    
    Args:
        scholarship_id: Scholarship ID
        scholarship: Updated data
    """
    repository = ScholarshipRepository(db)
    
    # Check if exists
    existing = repository.get_by_id(scholarship_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Scholarship not found")
    
    # Convert to domain model and update
    domain_scholarship = _db_to_domain(existing)
    
    # Apply updates
    update_data = scholarship.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(domain_scholarship, key):
            setattr(domain_scholarship, key, value)
    
    updated = repository.update(scholarship_id, domain_scholarship)
    
    logger.info(f"Updated scholarship via API: {scholarship_id}")
    return updated


@app.delete("/scholarships/{scholarship_id}", status_code=204)
def delete_scholarship(scholarship_id: int, db: Session = Depends(get_db)):
    """
    Delete a scholarship.
    
    Args:
        scholarship_id: Scholarship ID
    """
    repository = ScholarshipRepository(db)
    
    success = repository.delete(scholarship_id)
    if not success:
        raise HTTPException(status_code=404, detail="Scholarship not found")
    
    logger.info(f"Deleted scholarship via API: {scholarship_id}")
    return None


@app.get("/scholarships/search/", response_model=List[ScholarshipResponse])
def search_scholarships(
    keyword: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    funding_type: Optional[str] = Query(None),
    field_of_study: Optional[str] = Query(None),
    eligibility_level: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Search scholarships with filters.
    
    Args:
        keyword: Search in title, organization, description
        country: Filter by country
        funding_type: Filter by funding type
        field_of_study: Filter by field of study
        eligibility_level: Filter by eligibility level
        status: Filter by status
        skip: Pagination offset
        limit: Pagination limit
    """
    repository = ScholarshipRepository(db)
    
    scholarships = repository.search(
        keyword=keyword,
        country=country,
        funding_type=funding_type,
        field_of_study=field_of_study,
        eligibility_level=eligibility_level,
        status=status,
        skip=skip,
        limit=limit
    )
    
    return scholarships


def _api_to_domain(api_scholarship: ScholarshipCreate) -> Scholarship:
    """Convert API schema to domain model."""
    return Scholarship(
        source=api_scholarship.source,
        external_id=api_scholarship.external_id or "",
        title=api_scholarship.title,
        organization=api_scholarship.organization or "",
        description=api_scholarship.description or "",
        amount=api_scholarship.amount,
        currency=api_scholarship.currency,
        funding_type=FundingType(api_scholarship.funding_type) if api_scholarship.funding_type else None,
        number_of_awards=api_scholarship.number_of_awards,
        is_renewable=api_scholarship.is_renewable,
        duration_months=api_scholarship.duration_months,
        eligibility_level=EligibilityLevel(api_scholarship.eligibility_level) if api_scholarship.eligibility_level else None,
        field_of_study=api_scholarship.field_of_study or "",
        citizenship=CitizenshipRequirement(api_scholarship.citizenship) if api_scholarship.citizenship else CitizenshipRequirement.OPEN,
        eligible_countries=api_scholarship.eligible_countries,
        minimum_gpa=api_scholarship.minimum_gpa,
        age_requirement=api_scholarship.age_requirement,
        deadline=api_scholarship.deadline,
        status=ApplicationStatus(api_scholarship.status) if api_scholarship.status else ApplicationStatus.UNKNOWN,
        application_method=ApplicationMethod(api_scholarship.application_method) if api_scholarship.application_method else ApplicationMethod.ONLINE,
        application_url=api_scholarship.application_url or "",
        requirements=api_scholarship.requirements,
        essay_required=api_scholarship.essay_required,
        essay_topics=api_scholarship.essay_topics,
        interview_required=api_scholarship.interview_required,
        transcript_required=api_scholarship.transcript_required,
        recommendation_letters=api_scholarship.recommendation_letters,
        country=api_scholarship.country or "",
        country_code=api_scholarship.country_code or "",
        state=api_scholarship.state or "",
        city=api_scholarship.city or "",
        contact_email=api_scholarship.contact_email or "",
        contact_phone=api_scholarship.contact_phone or "",
        benefits=api_scholarship.benefits or "",
        tags=api_scholarship.tags,
        notes=api_scholarship.notes or "",
    )


def _db_to_domain(db_scholarship: ScholarshipDB) -> Scholarship:
    """Convert database model to domain model."""
    return Scholarship(
        id=db_scholarship.id,
        source=db_scholarship.source,
        external_id=db_scholarship.external_id or "",
        title=db_scholarship.title,
        organization=db_scholarship.organization or "",
        description=db_scholarship.description or "",
        amount=db_scholarship.amount,
        currency=db_scholarship.currency or "USD",
        funding_type=FundingType(db_scholarship.funding_type) if db_scholarship.funding_type else None,
        number_of_awards=db_scholarship.number_of_awards,
        is_renewable=db_scholarship.is_renewable or False,
        duration_months=db_scholarship.duration_months,
        eligibility_level=EligibilityLevel(db_scholarship.eligibility_level) if db_scholarship.eligibility_level else None,
        field_of_study=db_scholarship.field_of_study or "",
        citizenship=CitizenshipRequirement(db_scholarship.citizenship) if db_scholarship.citizenship else CitizenshipRequirement.OPEN,
        eligible_countries=db_scholarship.eligible_countries or [],
        minimum_gpa=db_scholarship.minimum_gpa,
        age_requirement=db_scholarship.age_requirement,
        deadline=db_scholarship.deadline,
        status=ApplicationStatus(db_scholarship.status) if db_scholarship.status else ApplicationStatus.UNKNOWN,
        application_method=ApplicationMethod(db_scholarship.application_method) if db_scholarship.application_method else ApplicationMethod.ONLINE,
        application_url=db_scholarship.application_url or "",
        requirements=db_scholarship.requirements or [],
        essay_required=db_scholarship.essay_required or False,
        essay_topics=db_scholarship.essay_topics or [],
        interview_required=db_scholarship.interview_required or False,
        transcript_required=db_scholarship.transcript_required or False,
        recommendation_letters=db_scholarship.recommendation_letters,
        country=db_scholarship.country or "",
        country_code=db_scholarship.country_code or "",
        state=db_scholarship.state or "",
        city=db_scholarship.city or "",
        contact_email=db_scholarship.contact_email or "",
        contact_phone=db_scholarship.contact_phone or "",
        benefits=db_scholarship.benefits or "",
        tags=db_scholarship.tags or [],
        notes=db_scholarship.notes or "",
        created_at=db_scholarship.created_at,
        updated_at=db_scholarship.updated_at,
        last_scraped_at=db_scholarship.last_scraped_at,
    )