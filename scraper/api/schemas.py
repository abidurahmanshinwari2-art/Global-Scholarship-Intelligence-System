"""
Pydantic schemas for API request/response models.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class ScholarshipBase(BaseModel):
    """Base scholarship schema."""
    source: str
    external_id: Optional[str] = None
    title: str
    organization: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    currency: str = "USD"
    funding_type: Optional[str] = None
    number_of_awards: Optional[int] = None
    is_renewable: bool = False
    duration_months: Optional[int] = None
    eligibility_level: Optional[str] = None
    field_of_study: Optional[str] = None
    citizenship: Optional[str] = None
    eligible_countries: List[str] = Field(default_factory=list)
    minimum_gpa: Optional[float] = None
    age_requirement: Optional[int] = None
    deadline: Optional[datetime] = None
    status: str = "unknown"
    application_method: Optional[str] = None
    application_url: Optional[str] = None
    requirements: List[str] = Field(default_factory=list)
    essay_required: bool = False
    essay_topics: List[str] = Field(default_factory=list)
    interview_required: bool = False
    transcript_required: bool = False
    recommendation_letters: Optional[int] = None
    country: Optional[str] = None
    country_code: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    benefits: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


class ScholarshipCreate(ScholarshipBase):
    """Schema for creating a scholarship."""
    pass


class ScholarshipUpdate(BaseModel):
    """Schema for updating a scholarship (all fields optional)."""
    source: Optional[str] = None
    external_id: Optional[str] = None
    title: Optional[str] = None
    organization: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = None
    funding_type: Optional[str] = None
    eligibility_level: Optional[str] = None
    field_of_study: Optional[str] = None
    deadline: Optional[datetime] = None
    status: Optional[str] = None
    application_url: Optional[str] = None
    country: Optional[str] = None


class ScholarshipResponse(ScholarshipBase):
    """Schema for scholarship response."""
    id: int
    created_at: datetime
    updated_at: datetime
    last_scraped_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ScholarshipSearchParams(BaseModel):
    """Schema for search parameters."""
    keyword: Optional[str] = None
    country: Optional[str] = None
    funding_type: Optional[str] = None
    field_of_study: Optional[str] = None
    eligibility_level: Optional[str] = None
    status: Optional[str] = None
    skip: int = 0
    limit: int = 100


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    database: str
    total_scholarships: int