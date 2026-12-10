"""
Data cleaning and normalization layer for GSIS.

This module provides services for cleaning and validating scholarship data
before storage or further processing.

Responsibilities:
- Normalize text fields (whitespace, casing)
- Parse and convert date strings to datetime objects
- Normalize country names using ISO standards
- Standardize funding types
- Remove duplicate requirements
- Validate required fields

Design Decisions:
- Pure data transformation - no I/O (no scraping, no DB)
- Immutable operations - returns new objects, doesn't modify input
- Fail-safe - returns partially cleaned data on errors
- Logging for debugging and monitoring
"""
import re
from datetime import datetime
from typing import Optional, List

from dateutil import parser as date_parser

from scraper.app.models.scholarship import (
    Scholarship,
    FundingType,
    EligibilityLevel,
    ApplicationStatus,
    CitizenshipRequirement
)
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


class CleaningError(Exception):
    """Exception raised when cleaning fails critically."""
    pass


class ScholarshipCleaner:
    """
    Service for cleaning and normalizing scholarship data.
    
    Why this design?
    - Single responsibility: only handles data cleaning
    - Stateless: all methods can work independently
    - Type-safe: returns validated Scholarship objects
    - Logging: tracks what was cleaned and why
    
    Usage:
        cleaner = ScholarshipCleaner()
        clean_scholarship = cleaner.clean(raw_scholarship)
    """
    
    # Country name normalization mapping (common variations -> standard)
    COUNTRY_MAPPINGS = {
        "usa": "United States",
        "u.s.a": "United States",
        "u.s.": "United States",
        "united states of america": "United States",
        "us": "United States",
        "uk": "United Kingdom",
        "u.k.": "United Kingdom",
        "britain": "United Kingdom",
        "great britain": "United Kingdom",
        "england": "United Kingdom",
        "uae": "United Arab Emirates",
        "u.a.e.": "United Arab Emirates",
    }
    
    # ISO 3166-1 alpha-2 country codes
    COUNTRY_CODES = {
        "United States": "US",
        "United Kingdom": "GB",
        "Canada": "CA",
        "Australia": "AU",
        "Germany": "DE",
        "France": "FR",
        "Japan": "JP",
        "China": "CN",
        "India": "IN",
        "Brazil": "BR",
        "Mexico": "MX",
        "Spain": "ES",
        "Italy": "IT",
        "South Africa": "ZA",
        "United Arab Emirates": "AE",
        "Singapore": "SG",
        "Netherlands": "NL",
        "Switzerland": "CH",
        "Sweden": "SE",
        "Norway": "NO",
    }
    
    # Funding type keywords for normalization
    FUNDING_KEYWORDS = {
        "full": FundingType.FULL,
        "100%": FundingType.FULL,
        "complete": FundingType.FULL,
        "full tuition": FundingType.FULL,
        "partial": FundingType.PARTIAL,
        "50%": FundingType.PARTIAL,
        "grant": FundingType.GRANT,
        "bursary": FundingType.BURSARY,
        "fellowship": FundingType.FELLOWSHIP,
        "research fellowship": FundingType.FELLOWSHIP,
    }
    
    def clean(self, scholarship: Scholarship) -> Scholarship:
        """
        Clean and normalize a scholarship object.
        
        Performs all cleaning operations and returns a new,
        validated Scholarship object.
        
        Args:
            scholarship: Raw scholarship data
            
        Returns:
            Cleaned and validated Scholarship object
            
        Raises:
            CleaningError: If critical validation fails
        """
        logger.info(f"Cleaning scholarship: {scholarship.title}")
        
        try:
            # Create a new scholarship with cleaned data
            cleaned = Scholarship(
                # Identity (preserve as-is)
                id=scholarship.id,
                source=self._clean_text(scholarship.source),
                external_id=self._clean_text(scholarship.external_id),
                
                # Basic Info
                title=self._clean_title(scholarship.title),
                organization=self._clean_text(scholarship.organization),
                description=self._clean_description(scholarship.description),
                
                # Funding
                amount=self._clean_amount(scholarship.amount),
                currency=scholarship.currency.upper() if scholarship.currency else "USD",
                funding_type=self._normalize_funding_type(scholarship.funding_type),
                number_of_awards=scholarship.number_of_awards,
                is_renewable=scholarship.is_renewable,
                duration_months=scholarship.duration_months,
                
                # Eligibility
                eligibility_level=scholarship.eligibility_level,
                field_of_study=self._clean_text(scholarship.field_of_study),
                citizenship=scholarship.citizenship,
                eligible_countries=self._clean_country_list(scholarship.eligible_countries),
                minimum_gpa=self._clean_gpa(scholarship.minimum_gpa),
                age_requirement=scholarship.age_requirement,
                
                # Application
                deadline=self._parse_deadline(scholarship.deadline),
                status=scholarship.status,
                application_method=scholarship.application_method,
                application_url=self._clean_url(scholarship.application_url),
                
                # Requirements
                requirements=self._clean_requirements(scholarship.requirements),
                essay_required=scholarship.essay_required,
                essay_topics=self._clean_list(scholarship.essay_topics),
                interview_required=scholarship.interview_required,
                transcript_required=scholarship.transcript_required,
                recommendation_letters=scholarship.recommendation_letters,
                
                # Location
                country=self._normalize_country(scholarship.country),
                country_code=self._get_country_code(
                    self._normalize_country(scholarship.country)
                ),
                state=self._clean_text(scholarship.state),
                city=self._clean_text(scholarship.city),
                
                # Contact
                contact_email=self._clean_email(scholarship.contact_email),
                contact_phone=self._clean_phone(scholarship.contact_phone),
                
                # Additional
                benefits=self._clean_text(scholarship.benefits),
                tags=self._clean_tags(scholarship.tags),
                notes=self._clean_text(scholarship.notes),
                
                # Metadata
                created_at=scholarship.created_at,
                updated_at=datetime.utcnow(),
                last_scraped_at=scholarship.last_scraped_at,
            )
            
            logger.info(f"Successfully cleaned scholarship: {cleaned.title}")
            return cleaned
            
        except ValueError as e:
            logger.error(f"Validation error during cleaning: {e}")
            raise CleaningError(f"Failed to clean scholarship: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error during cleaning: {e}")
            raise CleaningError(f"Cleaning failed: {e}") from e
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text fields.
        
        - Strips leading/trailing whitespace
        - Collapses multiple spaces into one
        - Removes special characters that are artifacts
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def _clean_title(self, title: str) -> str:
        """Clean scholarship title with special handling."""
        if not title:
            return ""
        
        # Clean basic whitespace
        title = self._clean_text(title)
        
        # Remove common artifacts
        title = re.sub(r'\s*\(\s*\)\s*', '', title)  # Empty parentheses
        title = re.sub(r'\s*\[\s*\]\s*', '', title)  # Empty brackets
        
        return title
    
    def _clean_description(self, description: str) -> str:
        """Clean long-form description text."""
        if not description:
            return ""
        
        # Basic cleaning
        description = self._clean_text(description)
        
        # Normalize line breaks
        description = re.sub(r'\n\s*\n', '\n\n', description)
        
        return description
    
    def _clean_amount(self, amount: Optional[float]) -> Optional[float]:
        """Validate and clean monetary amounts."""
        if amount is None:
            return None
        
        # Ensure non-negative
        if amount < 0:
            logger.warning(f"Negative amount detected: {amount}, setting to None")
            return None
        
        # Round to 2 decimal places
        return round(amount, 2)
    
    def _normalize_funding_type(
        self,
        funding_type: Optional[FundingType]
    ) -> Optional[FundingType]:
        """Normalize funding type (currently just validates)."""
        return funding_type
    
    def _clean_gpa(self, gpa: Optional[float]) -> Optional[float]:
        """Validate and clean GPA values."""
        if gpa is None:
            return None
        
        # Ensure within valid range
        if not 0.0 <= gpa <= 4.0:
            logger.warning(f"GPA out of range: {gpa}, setting to None")
            return None
        
        # Round to 2 decimal places
        return round(gpa, 2)
    
    def _parse_deadline(
        self,
        deadline: Optional[datetime]
    ) -> Optional[datetime]:
        """
        Parse and validate deadline.
        
        If already datetime, just validate.
        If string, attempt to parse.
        """
        if deadline is None:
            return None
        
        # Already a datetime object
        if isinstance(deadline, datetime):
            return deadline
        
        # Try parsing string
        if isinstance(deadline, str):
            try:
                return date_parser.parse(deadline)
            except (ValueError, TypeError) as e:
                logger.warning(f"Failed to parse deadline '{deadline}': {e}")
                return None
        
        return None
    
    def _clean_requirements(self, requirements: List[str]) -> List[str]:
        """
        Clean and deduplicate requirements list.
        
        - Removes empty strings
        - Removes duplicates (case-insensitive)
        - Normalizes whitespace
        """
        if not requirements:
            return []
        
        cleaned = []
        seen = set()
        
        for req in requirements:
            req_clean = self._clean_text(req)
            
            # Skip empty
            if not req_clean:
                continue
            
            # Check for duplicates (case-insensitive)
            req_lower = req_clean.lower()
            if req_lower not in seen:
                cleaned.append(req_clean)
                seen.add(req_lower)
        
        return cleaned
    
    def _clean_list(self, items: List[str]) -> List[str]:
        """Clean a generic list of strings."""
        if not items:
            return []
        
        return [self._clean_text(item) for item in items if item]
    
    def _clean_tags(self, tags: List[str]) -> List[str]:
        """
        Clean and normalize tags.
        
        - Lowercase
        - Remove duplicates
        - Remove empty
        """
        if not tags:
            return []
        
        cleaned = []
        seen = set()
        
        for tag in tags:
            tag_clean = self._clean_text(tag).lower()
            
            if tag_clean and tag_clean not in seen:
                cleaned.append(tag_clean)
                seen.add(tag_clean)
        
        return sorted(cleaned)  # Sort for consistency
    
    def _normalize_country(self, country: str) -> str:
        """
        Normalize country names to standard format.
        
        Uses mapping table to convert common variations.
        """
        if not country:
            return ""
        
        country_clean = self._clean_text(country)
        country_lower = country_clean.lower()
        
        # Check mapping
        if country_lower in self.COUNTRY_MAPPINGS:
            return self.COUNTRY_MAPPINGS[country_lower]
        
        # Return title case if not in mapping
        return country_clean.title()
    
    def _clean_country_list(self, countries: List[str]) -> List[str]:
        """Clean and normalize list of country codes."""
        if not countries:
            return []
        
        cleaned = []
        seen = set()
        
        for country in countries:
            country_clean = country.upper().strip()
            
            if country_clean and country_clean not in seen:
                cleaned.append(country_clean)
                seen.add(country_clean)
        
        return sorted(cleaned)
    
    def _get_country_code(self, country: str) -> str:
        """
        Get ISO 3166-1 alpha-2 country code.
        
        Returns empty string if country not in mapping.
        """
        if not country:
            return ""
        
        return self.COUNTRY_CODES.get(country, "")
    
    def _clean_url(self, url: str) -> str:
        """Clean and validate URL."""
        if not url:
            return ""
        
        url = url.strip()
        
        # Basic URL validation (starts with http)
        if url and not url.startswith(('http://', 'https://')):
            logger.warning(f"URL missing protocol: {url}")
        
        return url
    
    def _clean_email(self, email: str) -> str:
        """Clean and validate email address."""
        if not email:
            return ""
        
        email = email.strip().lower()
        
        # Basic email validation
        if email and '@' not in email:
            logger.warning(f"Invalid email format: {email}")
            return ""
        
        return email
    
    def _clean_phone(self, phone: str) -> str:
        """Clean phone number (remove extra characters)."""
        if not phone:
            return ""
        
        # Remove common non-digit characters but keep +
        phone = re.sub(r'[^\d\+\-\(\)\s]', '', phone)
        
        return phone.strip()