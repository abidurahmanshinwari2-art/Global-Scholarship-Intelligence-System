"""
Example scholarship collector demonstrating the base collector pattern.

This collector serves as a template for implementing new source collectors.
Replace with actual scraping logic for each scholarship source.
"""
from datetime import datetime
from typing import Iterator

from scraper.app.collectors.base import BaseCollector, CollectorError
from scraper.app.models.scholarship import (
    Scholarship, FundingType, EligibilityLevel, ApplicationStatus
)
from scraper.utils.http import HttpClient


class ExampleCollector(BaseCollector):
    """
    Example collector for demonstration purposes.
    
    In production, implement actual scraping logic for specific
    scholarship sources (e.g., Fastweb, Scholarships.com, etc.)
    """
    
    BASE_URL = "https://example-scholarship-site.com"
    
    def __init__(self):
        super().__init__("example_scholarships")
        self.client = HttpClient()
    
    def is_available(self) -> bool:
        """
        Check if the example source is accessible.
        
        Returns:
            True if the source responds successfully
        """
        try:
            response = self.client.get(self.BASE_URL)
            return response.status_code == 200
        except Exception as e:
            self.logger.warning(f"Source unavailable: {e}")
            return False
    
    def collect(self) -> Iterator[Scholarship]:
        """
        Collect scholarships from the example source.
        
        Yields:
            Scholarship objects populated with data from the source
            
        Note:
            This is a placeholder implementation. Replace with
            actual web scraping or API integration logic.
        """
        self.logger.info(f"Starting collection from {self.source_name}")
        
        try:
            # Example: Make request to the scholarship listing page
            # response = self.client.get(f"{self.BASE_URL}/scholarships")
            
            # Example: Parse the response and yield scholarships
            # for item in self._parseScholarships(response):
            #     yield item
            
            # Placeholder: Yield an example scholarship
            yield self._create_example_scholarship()
            
        except Exception as e:
            self.logger.error(f"Collection failed: {e}")
            raise CollectorError(f"Failed to collect from {self.source_name}: {e}")
    
    def _create_example_scholarship(self) -> Scholarship:
        """
        Create an example scholarship for demonstration.
        
        Replace this with actual data extraction logic.
        """
        return Scholarship(
            source=self.source_name,
            title="Example Merit Scholarship",
            organization="Example Education Foundation",
            description="A sample scholarship for demonstrating the collector pattern. "
                        "Replace this with actual scholarship data.",
            amount=5000.00,
            funding_type=FundingType.FULL,
            eligibility=EligibilityLevel.UNDERGRADUATE,
            deadline=datetime(2026, 12, 31),
            requirements=[
                "Minimum 3.0 GPA",
                "Enrolled in accredited institution",
                "Demonstrated financial need"
            ],
            application_url=f"{self.BASE_URL}/apply/example-merit",
            contact_email="scholarships@example.org",
            location="United States",
            benefits="Tuition coverage, mentorship program",
            status=ApplicationStatus.OPEN
        )