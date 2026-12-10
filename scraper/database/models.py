"""
SQLAlchemy database models.

Defines the database schema for scholarships.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, JSON
from sqlalchemy.sql import func

from scraper.database.connection import Base


class ScholarshipDB(Base):
    """
    Database model for scholarships.
    
    Maps to the 'scholarships' table in SQLite.
    """
    __tablename__ = "scholarships"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Identity
    source = Column(String(100), nullable=False, index=True)
    external_id = Column(String(255), index=True)
    
    # Basic Info
    title = Column(String(500), nullable=False)
    organization = Column(String(300))
    description = Column(Text)
    
    # Funding
    amount = Column(Float)
    currency = Column(String(10), default="USD")
    funding_type = Column(String(50))
    number_of_awards = Column(Integer)
    is_renewable = Column(Boolean, default=False)
    duration_months = Column(Integer)
    
    # Eligibility
    eligibility_level = Column(String(50))
    field_of_study = Column(String(200))
    citizenship = Column(String(50))
    eligible_countries = Column(JSON)  # List of country codes
    minimum_gpa = Column(Float)
    age_requirement = Column(Integer)
    
    # Application
    deadline = Column(DateTime)
    status = Column(String(50), index=True, default="unknown")
    application_method = Column(String(50))
    application_url = Column(String(1000), index=True)
    
    # Requirements
    requirements = Column(JSON)  # List of strings
    essay_required = Column(Boolean, default=False)
    essay_topics = Column(JSON)
    interview_required = Column(Boolean, default=False)
    transcript_required = Column(Boolean, default=False)
    recommendation_letters = Column(Integer)
    
    # Location
    country = Column(String(100), index=True)
    country_code = Column(String(10))
    state = Column(String(100))
    city = Column(String(100))
    
    # Contact
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    
    # Additional
    benefits = Column(Text)
    tags = Column(JSON)
    notes = Column(Text)
    
    # Metadata
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    last_scraped_at = Column(DateTime)
    
    def __repr__(self) -> str:
        return f"<ScholarshipDB(id={self.id}, title='{self.title}', source='{self.source}')>"