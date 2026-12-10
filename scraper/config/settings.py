"""
Configuration settings for the Scholarship Data Collector.

This module centralizes all configuration including API endpoints,
database connections, and scraping parameters.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class DatabaseConfig:
    """Database connection configuration."""
    host: str = "localhost"
    port: int = 5432
    username: str = "postgres"
    password: str = ""
    database: str = "scholarships"
    
    @property
    def url(self) -> str:
        """Generate PostgreSQL connection URL."""
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"


@dataclass
class ScraperConfig:
    """Web scraper configuration."""
    request_timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    user_agent: str = "GSIS-Bot/1.0 (Scholarship Research)"
    max_concurrent_requests: int = 5
    rate_limit_delay: float = 1.0


@dataclass
class AppConfig:
    """Main application configuration."""
    debug: bool = False
    database: DatabaseConfig = None
    scraper: ScraperConfig = None
    
    def __post_init__(self):
        if self.database is None:
            self.database = DatabaseConfig()
        if self.scraper is None:
            self.scraper = ScraperConfig()


# Global configuration instance
config = AppConfig()