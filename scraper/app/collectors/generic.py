"""
Generic scholarship collector template.

Demonstrates how to build a real scholarship collector.
This serves as a template for creating new source-specific collectors.
"""
from typing import Iterator
from datetime import datetime

from bs4 import BeautifulSoup

from scraper.app.collectors.base import BaseCollector, CollectorError
from scraper.app.models.scholarship import (
    Scholarship,
    FundingType,
    EligibilityLevel,
    ApplicationStatus,
    CitizenshipRequirement
)
from scraper.utils.http import HttpClient, HTTPStatusError, TimeoutError, ConnectionError
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


class GenericScholarshipCollector(BaseCollector):
    """
    Generic template for scholarship collectors.
    
    To create a new collector:
    1. Extend this class or BaseCollector
    2. Set BASE_URL and CATALOG_URL
    3. Define CSS selectors or XPath for data extraction
    4. Implement is_available() and collect()
    5. Parse HTML and yield Scholarship objects
    
    This is a demonstration - replace with actual scraping logic.
    """
    
    BASE_URL = "https://example-scholarship-site.com"
    CATALOG_URL = f"{BASE_URL}/scholarships"
    
    def __init__(self):
        super().__init__("generic_scholarships")
        self._http_client: HttpClient | None = None
    
    @property
    def http_client(self) -> HttpClient:
        """Lazy HTTP client initialization."""
        if self._http_client is None:
            self._http_client = HttpClient(
                timeout=30,
                user_agent="GSIS-Collector/1.0 (Educational)"
            )
        return self._http_client
    
    def is_available(self) -> bool:
        """Check if source is accessible."""
        try:
            response = self.http_client.get(self.BASE_URL)
            return response.is_success
        except (TimeoutError, ConnectionError, HTTPStatusError) as e:
            self.logger.warning(f"Source unavailable: {e}")
            return False
    
    def collect(self) -> Iterator[Scholarship]:
        """
        Collect scholarships from the source.
        
        Template implementation - replace with actual scraping logic.
        """
        self.logger.info(f"Starting collection from {self.source_name}")
        
        try:
            # Step 1: Fetch the page
            response = self.http_client.get(self.CATALOG_URL)
            
            # Step 2: Parse HTML
            scholarships = self._parse_scholarships(response.text)
            
            # Step 3: Yield scholarships
            for scholarship in scholarships:
                yield scholarship
            
            self.logger.info(f"Collected {len(scholarships)} scholarships")
            
        except TimeoutError as e:
            raise CollectorError(f"Request timed out: {e}") from e
        except ConnectionError as e:
            raise CollectorError(f"Connection failed: {e}") from e
        except HTTPStatusError as e:
            raise CollectorError(f"HTTP error: {e}") from e
        except Exception as e:
            raise CollectorError(f"Collection failed: {e}") from e
    
    def _parse_scholarships(self, html: str) -> list[Scholarship]:
        """
        Parse HTML and extract scholarships.
        
        TEMPLATE - Replace with actual parsing logic for your source.
        """
        soup = BeautifulSoup(html, "lxml")
        scholarships = []
        
        # Example: Find scholarship containers
        # containers = soup.select(".scholarship-card")
        # for container in containers:
        #     scholarship = self._extract_scholarship(container)
        #     if scholarship:
        #         scholarships.append(scholarship)
        
        # For template purposes, return empty list
        # Real collectors should extract actual data
        
        return scholarships
    
    def _extract_scholarship(self, element: BeautifulSoup) -> Scholarship | None:
        """
        Extract scholarship from HTML element.
        
        TEMPLATE - Customize for your source's HTML structure.
        """
        try:
            # Example extraction (customize for your source):
            # title = element.select_one(".title").text.strip()
            # organization = element.select_one(".org").text.strip()
            # amount_text = element.select_one(".amount").text
            # deadline_text = element.select_one(".deadline").text
            
            # Parse and create scholarship
            return Scholarship(
                source=self.source_name,
                external_id="",  # Extract from source
                title="",  # Extract from HTML
                organization="",  # Extract from HTML
                description="",
                amount=None,  # Parse from text
                funding_type=None,  # Infer from text
                eligibility_level=None,  # Extract or infer
                deadline=None,  # Parse date string
                application_url="",  # Extract from link
                country="",  # Extract if available
                status=ApplicationStatus.UNKNOWN,
            )
        except Exception as e:
            self.logger.warning(f"Failed to extract scholarship: {e}")
            return None
    
    def close(self) -> None:
        """Release resources."""
        if self._http_client:
            self._http_client.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()