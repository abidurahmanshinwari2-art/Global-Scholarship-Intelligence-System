"""
Repository layer for scholarship database operations.

Provides CRUD operations and search functionality.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from datetime import datetime

from scraper.database.models import ScholarshipDB
from scraper.app.models.scholarship import Scholarship
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


class ScholarshipRepository:
    """
    Repository for scholarship database operations.
    
    Handles all database interactions for scholarships.
    """
    
    def __init__(self, db: Session):
        """
        Initialize repository with database session.
        
        Args:
            db: SQLAlchemy session
        """
        self.db = db
    
    def create(self, scholarship: Scholarship) -> ScholarshipDB:
        """
        Create a new scholarship record.
        
        Args:
            scholarship: Scholarship domain model
            
        Returns:
            Created database model
        """
        db_scholarship = self._to_db_model(scholarship)
        self.db.add(db_scholarship)
        self.db.commit()
        self.db.refresh(db_scholarship)
        
        logger.info(f"Created scholarship: {db_scholarship.id} - {db_scholarship.title}")
        return db_scholarship
    
    def get_by_id(self, scholarship_id: int) -> Optional[ScholarshipDB]:
        """
        Get scholarship by ID.
        
        Args:
            scholarship_id: Scholarship ID
            
        Returns:
            Scholarship or None
        """
        return self.db.query(ScholarshipDB).filter(
            ScholarshipDB.id == scholarship_id
        ).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[ScholarshipDB]:
        """
        Get all scholarships with pagination.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records
            
        Returns:
            List of scholarships
        """
        return self.db.query(ScholarshipDB).offset(skip).limit(limit).all()
    
    def update(self, scholarship_id: int, scholarship: Scholarship) -> Optional[ScholarshipDB]:
        """
        Update an existing scholarship.
        
        Args:
            scholarship_id: ID of scholarship to update
            scholarship: Updated scholarship data
            
        Returns:
            Updated scholarship or None
        """
        db_scholarship = self.get_by_id(scholarship_id)
        if not db_scholarship:
            return None
        
        # Update fields
        update_data = self._to_dict(scholarship)
        for key, value in update_data.items():
            if hasattr(db_scholarship, key):
                setattr(db_scholarship, key, value)
        
        db_scholarship.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_scholarship)
        
        logger.info(f"Updated scholarship: {scholarship_id}")
        return db_scholarship
    
    def delete(self, scholarship_id: int) -> bool:
        """
        Delete a scholarship.
        
        Args:
            scholarship_id: ID of scholarship to delete
            
        Returns:
            True if deleted, False if not found
        """
        db_scholarship = self.get_by_id(scholarship_id)
        if not db_scholarship:
            return False
        
        self.db.delete(db_scholarship)
        self.db.commit()
        
        logger.info(f"Deleted scholarship: {scholarship_id}")
        return True
    
    def search(
        self,
        keyword: Optional[str] = None,
        country: Optional[str] = None,
        funding_type: Optional[str] = None,
        field_of_study: Optional[str] = None,
        eligibility_level: Optional[str] = None,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[ScholarshipDB]:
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
            
        Returns:
            List of matching scholarships
        """
        query = self.db.query(ScholarshipDB)
        
        # Keyword search
        if keyword:
            search_filter = or_(
                ScholarshipDB.title.ilike(f"%{keyword}%"),
                ScholarshipDB.organization.ilike(f"%{keyword}%"),
                ScholarshipDB.description.ilike(f"%{keyword}%")
            )
            query = query.filter(search_filter)
        
        # Country filter
        if country:
            query = query.filter(ScholarshipDB.country.ilike(f"%{country}%"))
        
        # Funding type filter
        if funding_type:
            query = query.filter(ScholarshipDB.funding_type == funding_type)
        
        # Field of study filter
        if field_of_study:
            query = query.filter(ScholarshipDB.field_of_study.ilike(f"%{field_of_study}%"))
        
        # Eligibility level filter
        if eligibility_level:
            query = query.filter(ScholarshipDB.eligibility_level == eligibility_level)
        
        # Status filter
        if status:
            query = query.filter(ScholarshipDB.status == status)
        
        return query.offset(skip).limit(limit).all()
    
    def find_duplicate(self, scholarship: Scholarship) -> Optional[ScholarshipDB]:
        """
        Find duplicate scholarship based on deduplication strategy.
        
        Priority:
        1. source + external_id
        2. application_url
        3. title + organization + deadline
        
        Args:
            scholarship: Scholarship to check
            
        Returns:
            Duplicate scholarship or None
        """
        # Strategy 1: source + external_id
        if scholarship.source and scholarship.external_id:
            duplicate = self.db.query(ScholarshipDB).filter(
                and_(
                    ScholarshipDB.source == scholarship.source,
                    ScholarshipDB.external_id == scholarship.external_id
                )
            ).first()
            if duplicate:
                logger.debug(f"Duplicate found by source+external_id: {duplicate.id}")
                return duplicate
        
        # Strategy 2: application_url
        if scholarship.application_url:
            duplicate = self.db.query(ScholarshipDB).filter(
                ScholarshipDB.application_url == scholarship.application_url
            ).first()
            if duplicate:
                logger.debug(f"Duplicate found by URL: {duplicate.id}")
                return duplicate
        
        # Strategy 3: title + organization + deadline fingerprint
        if scholarship.title and scholarship.organization:
            duplicate = self.db.query(ScholarshipDB).filter(
                and_(
                    ScholarshipDB.title == scholarship.title,
                    ScholarshipDB.organization == scholarship.organization,
                    ScholarshipDB.deadline == scholarship.deadline
                )
            ).first()
            if duplicate:
                logger.debug(f"Duplicate found by fingerprint: {duplicate.id}")
                return duplicate
        
        return None
    
    def count(self) -> int:
        """Get total count of scholarships."""
        return self.db.query(ScholarshipDB).count()
    
    def _to_db_model(self, scholarship: Scholarship) -> ScholarshipDB:
        """Convert domain model to database model."""
        return ScholarshipDB(
            source=scholarship.source,
            external_id=scholarship.external_id,
            title=scholarship.title,
            organization=scholarship.organization,
            description=scholarship.description,
            amount=scholarship.amount,
            currency=scholarship.currency,
            funding_type=scholarship.funding_type.value if scholarship.funding_type else None,
            number_of_awards=scholarship.number_of_awards,
            is_renewable=scholarship.is_renewable,
            duration_months=scholarship.duration_months,
            eligibility_level=scholarship.eligibility_level.value if scholarship.eligibility_level else None,
            field_of_study=scholarship.field_of_study,
            citizenship=scholarship.citizenship.value if scholarship.citizenship else None,
            eligible_countries=scholarship.eligible_countries,
            minimum_gpa=scholarship.minimum_gpa,
            age_requirement=scholarship.age_requirement,
            deadline=scholarship.deadline,
            status=scholarship.status.value if scholarship.status else "unknown",
            application_method=scholarship.application_method.value if scholarship.application_method else None,
            application_url=scholarship.application_url,
            requirements=scholarship.requirements,
            essay_required=scholarship.essay_required,
            essay_topics=scholarship.essay_topics,
            interview_required=scholarship.interview_required,
            transcript_required=scholarship.transcript_required,
            recommendation_letters=scholarship.recommendation_letters,
            country=scholarship.country,
            country_code=scholarship.country_code,
            state=scholarship.state,
            city=scholarship.city,
            contact_email=scholarship.contact_email,
            contact_phone=scholarship.contact_phone,
            benefits=scholarship.benefits,
            tags=scholarship.tags,
            notes=scholarship.notes,
            last_scraped_at=scholarship.last_scraped_at,
        )
    
    def _to_dict(self, scholarship: Scholarship) -> dict:
        """Convert scholarship to dictionary for updates."""
        return {
            "source": scholarship.source,
            "external_id": scholarship.external_id,
            "title": scholarship.title,
            "organization": scholarship.organization,
            "description": scholarship.description,
            "amount": scholarship.amount,
            "currency": scholarship.currency,
            "funding_type": scholarship.funding_type.value if scholarship.funding_type else None,
            "number_of_awards": scholarship.number_of_awards,
            "is_renewable": scholarship.is_renewable,
            "duration_months": scholarship.duration_months,
            "eligibility_level": scholarship.eligibility_level.value if scholarship.eligibility_level else None,
            "field_of_study": scholarship.field_of_study,
            "citizenship": scholarship.citizenship.value if scholarship.citizenship else None,
            "eligible_countries": scholarship.eligible_countries,
            "minimum_gpa": scholarship.minimum_gpa,
            "age_requirement": scholarship.age_requirement,
            "deadline": scholarship.deadline,
            "status": scholarship.status.value if scholarship.status else "unknown",
            "application_method": scholarship.application_method.value if scholarship.application_method else None,
            "application_url": scholarship.application_url,
            "requirements": scholarship.requirements,
            "essay_required": scholarship.essay_required,
            "essay_topics": scholarship.essay_topics,
            "interview_required": scholarship.interview_required,
            "transcript_required": scholarship.transcript_required,
            "recommendation_letters": scholarship.recommendation_letters,
            "country": scholarship.country,
            "country_code": scholarship.country_code,
            "state": scholarship.state,
            "city": scholarship.city,
            "contact_email": scholarship.contact_email,
            "contact_phone": scholarship.contact_phone,
            "benefits": scholarship.benefits,
            "tags": scholarship.tags,
            "notes": scholarship.notes,
            "last_scraped_at": scholarship.last_scraped_at,
        }