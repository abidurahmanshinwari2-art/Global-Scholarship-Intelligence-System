"""
Scholarship service layer.

Coordinates cleaning, deduplication, and persistence.
"""
from typing import List, Tuple
from datetime import datetime
from sqlalchemy.orm import Session

from scraper.app.models.scholarship import Scholarship
from scraper.database.repository import ScholarshipRepository
from scraper.database.models import ScholarshipDB
from scraper.utils.cleaner import ScholarshipCleaner
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


class ScholarshipService:
    """
    Service for managing scholarships.
    
    Responsibilities:
    - Clean incoming scholarship data
    - Check for duplicates
    - Save new scholarships
    - Update existing scholarships
    """
    
    def __init__(self, db: Session):
        """
        Initialize service.
        
        Args:
            db: Database session
        """
        self.repository = ScholarshipRepository(db)
        self.cleaner = ScholarshipCleaner()
    
    def process_scholarship(self, scholarship: Scholarship) -> Tuple[ScholarshipDB, bool]:
        """
        Process a single scholarship (clean, dedupe, save).
        
        Args:
            scholarship: Raw scholarship data
            
        Returns:
            Tuple of (scholarship_db, is_new)
            - scholarship_db: Saved scholarship
            - is_new: True if newly created, False if updated
        """
        # Step 1: Clean the data
        try:
            cleaned = self.cleaner.clean(scholarship)
            cleaned.last_scraped_at = datetime.utcnow()
        except Exception as e:
            logger.error(f"Failed to clean scholarship '{scholarship.title}': {e}")
            raise
        
        # Step 2: Check for duplicates
        duplicate = self.repository.find_duplicate(cleaned)
        
        if duplicate:
            # Update existing record
            logger.info(f"Updating existing scholarship: {duplicate.id}")
            updated = self.repository.update(duplicate.id, cleaned)
            return updated, False
        else:
            # Create new record
            logger.info(f"Creating new scholarship: {cleaned.title}")
            created = self.repository.create(cleaned)
            return created, True
    
    def process_batch(self, scholarships: List[Scholarship]) -> dict:
        """
        Process multiple scholarships.
        
        Args:
            scholarships: List of scholarships
            
        Returns:
            Summary dictionary with counts
        """
        results = {
            "total": len(scholarships),
            "created": 0,
            "updated": 0,
            "failed": 0,
            "errors": []
        }
        
        for scholarship in scholarships:
            try:
                _, is_new = self.process_scholarship(scholarship)
                if is_new:
                    results["created"] += 1
                else:
                    results["updated"] += 1
            except Exception as e:
                results["failed"] += 1
                results["errors"].append({
                    "title": scholarship.title,
                    "error": str(e)
                })
                logger.error(f"Failed to process scholarship: {e}")
        
        logger.info(
            f"Batch processed: {results['created']} created, "
            f"{results['updated']} updated, {results['failed']} failed"
        )
        
        return results