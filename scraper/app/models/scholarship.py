"""
Data models for scholarship information.

Defines the core entity structure for scholarships including
all relevant fields and metadata for a global scholarship platform.

Note: This model is database-agnostic. Database-specific logic
should be handled in a separate persistence layer.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class FundingType(Enum):
    """
    Types of scholarship funding.
    
    Uses uppercase naming convention for Enum members.
    """
    FULL = "full"              # Covers complete tuition/costs
    PARTIAL = "partial"        # Covers portion of costs
    GRANT = "grant"            # One-time financial award
    BURSARY = "bursary"        # Financial aid based on need
    FELLOWSHIP = "fellowship"  # Graduate-level funding


class EligibilityLevel(Enum):
    """
    Education level eligibility.
    
    Represents the academic level required to apply.
    """
    HIGH_SCHOOL = "high_school"
    UNDERGRADUATE = "undergraduate"
    MASTER = "master"          # Master's degree
    DOCTORAL = "doctoral"      # PhD programs
    POSTDOCTORAL = "postdoctoral"
    PROFESSIONAL = "professional"  # Professional degree (MD, JD, etc.)
    ANY = "any"                # Open to all levels


class ApplicationStatus(Enum):
    """
    Status of the scholarship opportunity.
    
    Used for filtering active vs inactive opportunities.
    """
    OPEN = "open"
    CLOSED = "closed"
    UPCOMING = "upcoming"      # Not yet accepting applications
    UNKNOWN = "unknown"


class ApplicationMethod(Enum):
    """
    Method of application submission.
    """
    ONLINE = "online"
    EMAIL = "email"
    MAIL = "mail"
    IN_PERSON = "in_person"
    AUTOMATIC = "automatic"    # No application needed


class CitizenshipRequirement(Enum):
    """
    Citizenship/eligibility requirements.
    
    Using ISO 3166-1 alpha-2 country codes for global support.
    """
    OPEN = "open"              # Open to all nationalities
    SPECIFIC_COUNTRIES = "specific_countries"
    US_ONLY = "us_only"        # US citizens only
    INTERNATIONAL = "international"  # Non-US citizens


@dataclass
class Scholarship:
    """
    Core scholarship entity for global scholarship search.
    
    This model is designed to be:
    - Database-agnostic (no ORM dependencies)
    - Comprehensive for global scholarship data
    - Validated but flexible (optional fields for incomplete data)
    
    Attributes are organized into logical groups:
    - Identity: id, source, external_id
    - Basic Info: title, organization, description
    - Funding: amount, currency, funding_type, duration
    - Eligibility: eligibility_level, citizenship, field_of_study, etc.
    - Deadline & Status: deadline, status, application_method
    - Requirements: requirements list, essay_required, gpa, etc.
    - Location: country, state, city (for global coverage)
    - Contact: application_url, contact_email, phone
    - Metadata: created_at, updated_at, tags
    """
    
    # === Identity ===
    id: Optional[int] = None
    source: str = ""                    # Platform name (e.g., "Fastweb")
    external_id: str = ""               # ID from source website
    
    # === Basic Information ===
    title: str = ""
    organization: str = ""
    description: str = ""
    
    # === Funding Details ===
    amount: Optional[float] = None      # Monetary value
    currency: str = "USD"               # ISO 4217 currency code
    funding_type: Optional[FundingType] = None
    number_of_awards: Optional[int] = None
    is_renewable: bool = False
    duration_months: Optional[int] = None
    
    # === Eligibility ===
    eligibility_level: Optional[EligibilityLevel] = None
    field_of_study: str = ""            # e.g., "Computer Science", "Medicine"
    citizenship: CitizenshipRequirement = CitizenshipRequirement.OPEN
    eligible_countries: list[str] = field(default_factory=list)  # ISO codes
    minimum_gpa: Optional[float] = None
    age_requirement: Optional[int] = None
    
    # === Application Details ===
    deadline: Optional[datetime] = None
    status: ApplicationStatus = ApplicationStatus.UNKNOWN
    application_method: ApplicationMethod = ApplicationMethod.ONLINE
    application_url: str = ""
    
    # === Requirements Checklist ===
    requirements: list[str] = field(default_factory=list)
    essay_required: bool = False
    essay_topics: list[str] = field(default_factory=list)
    interview_required: bool = False
    transcript_required: bool = False
    recommendation_letters: Optional[int] = None
    
    # === Geographic Location (for global search) ===
    country: str = ""                   # e.g., "United States", "Germany"
    country_code: str = ""              # ISO 3166-1 alpha-2: "US", "DE"
    state: str = ""                     # e.g., "California", "Bavaria"
    city: str = ""
    
    # === Contact Information ===
    contact_email: str = ""
    contact_phone: str = ""
    
    # === Additional Details ===
    benefits: str = ""                  # Non-monetary benefits
    tags: list[str] = field(default_factory=list)  # For search/filtering
    notes: str = ""                     # Internal notes
    
    # === Metadata ===
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    last_scraped_at: Optional[datetime] = None
    
    def __post_init__(self) -> None:
        """
        Validate required fields after initialization.
        
        Simple validation - raises ValueError for missing required data.
        """
        if not self.title:
            raise ValueError("Scholarship title is required")
        if not self.source:
            raise ValueError("Source is required")
        
        # Validate GPA range if provided
        if self.minimum_gpa is not None:
            if not 0.0 <= self.minimum_gpa <= 4.0:
                raise ValueError("GPA must be between 0.0 and 4.0")
        
        # Validate amount if provided
        if self.amount is not None and self.amount < 0:
            raise ValueError("Amount cannot be negative")
    
    def is_active(self) -> bool:
        """Check if scholarship is currently accepting applications."""
        return self.status == ApplicationStatus.OPEN
    
    def is_expired(self) -> bool:
        """Check if deadline has passed."""
        if self.deadline is None:
            return False
        return datetime.utcnow() > self.deadline
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"Scholarship(id={self.id!r}, title={self.title!r}, "
            f"source={self.source!r}, amount={self.amount}, "
            f"deadline={self.deadline!r})"
        )