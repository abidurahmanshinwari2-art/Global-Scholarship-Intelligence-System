"""
Base collector class for scholarship data collection.

Provides the foundation for creating source-specific collectors
that can fetch scholarship data from different platforms.
"""
from abc import ABC, abstractmethod
from typing import Iterator

from scraper.app.models.scholarship import Scholarship
from scraper.utils.logging import get_logger


class BaseCollector(ABC):
    """
    Abstract base class for scholarship collectors.
    
    Each subclass implements logic to scrape scholarship data
    from a specific source (e.g., Fastweb, Scholarships.com, etc.)
    """
    
    def __init__(self, source_name: str):
        """
        Initialize the collector.
        
        Args:
            source_name: Identifier for the data source
        """
        self.source_name = source_name
        self.logger = get_logger(f"collector.{source_name}")
    
    @abstractmethod
    def collect(self) -> Iterator[Scholarship]:
        """
        Collect scholarships from the source.
        
        Yields:
            Scholarship objects found from the source
            
        Raises:
            CollectorError: If collection fails
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the source is currently accessible.
        
        Returns:
            True if the source can be reached
        """
        pass
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(source='{self.source_name}')"


class CollectorError(Exception):
    """Exception raised when a collector fails."""
    pass