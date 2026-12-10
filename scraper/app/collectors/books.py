"""
Book collector for books.toscrape.com.

A demonstration collector that fetches book data using HTML parsing.
This collector follows the BaseCollector pattern and demonstrates:
- Using HttpClient for HTTP requests
- Parsing HTML with BeautifulSoup
- Using CSS selectors for extraction
- Safe handling of missing elements
- Proper logging
"""
from typing import Iterator, List

from bs4 import BeautifulSoup

from scraper.app.collectors.base import BaseCollector, CollectorError
from scraper.app.models.book import Book
from scraper.utils.http import (
    HttpClient,
    HTTPStatusError,
    TimeoutError,
    ConnectionError
)
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


class BookCollector(BaseCollector):
    """
    Collector for books.toscrape.com.
    
    Scrapes book information including title, price, and availability
    from theBooks to Scrape demo website.
    
    Design decisions:
    - Uses CSS selectors for robust, maintainable selectors
    - Safe get() calls prevent KeyError on missing elements
    - Returns Book objects (not raw data) for type safety
    - Follows BaseCollector interface for consistency
    """
    
    BASE_URL = "https://books.toscrape.com"
    CATALOG_URL = f"{BASE_URL}/catalogue/category/books_1/index.html"
    
    # CSS selectors for book elements
    SELECTORS = {
        "book_container": "article.product_pod",
        "title": "h3 a",
        "price": ".price_color",
        "availability": ".availability"
    }
    
    def __init__(self) -> None:
        """Initialize the book collector."""
        super().__init__("books_toscrape")
        self._http_client: HttpClient | None = None
    
    @property
    def http_client(self) -> HttpClient:
        """Lazy initialization of HTTP client."""
        if self._http_client is None:
            self._http_client = HttpClient(
                timeout=30,
                user_agent="GSIS-BookCollector/1.0 (Educational)"
            )
        return self._http_client
    
    def is_available(self) -> bool:
        """
        Check if the book source is accessible.
        
        Returns:
            True if the website responds successfully
        """
        try:
            response = self.http_client.get(self.BASE_URL)
            return response.is_success
        except (TimeoutError, ConnectionError, HTTPStatusError) as e:
            self.logger.warning(f"Source unavailable: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error checking availability: {e}")
            return False
    
    def collect(self) -> Iterator[Book]:
        """
        Collect books from the website.
        
        Fetches the catalog page, parses HTML, and yields Book objects.
        
        Yields:
            Book objects with title, price, and availability
            
        Raises:
            CollectorError: If collection fails
        """
        self.logger.info("Starting book collection")
        
        try:
            response = self.http_client.get(self.CATALOG_URL)
            books = self._parse_html(response.text)
            
            self.logger.info(f"Successfully collected {len(books)} books")
            
            for book in books:
                yield book
                
        except TimeoutError as e:
            self.logger.error(f"Request timed out: {e}")
            raise CollectorError(f"Timeout collecting books: {e}") from e
            
        except ConnectionError as e:
            self.logger.error(f"Connection failed: {e}")
            raise CollectorError(f"Failed to connect: {e}") from e
            
        except HTTPStatusError as e:
            self.logger.error(f"HTTP error: {e}")
            raise CollectorError(f"HTTP error: {e}") from e
            
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            raise CollectorError(f"Collection failed: {e}") from e
    
    def _parse_html(self, html: str) -> List[Book]:
        """
        Parse HTML and extract book data.
        
        Uses BeautifulSoup with CSS selectors for extraction.
        
        Args:
            html: Raw HTML content
            
        Returns:
            List of Book objects
        """
        soup = BeautifulSoup(html, "lxml")
        book_containers = soup.select(self.SELECTORS["book_container"])
        
        books: List[Book] = []
        
        for container in book_containers:
            book = self._extract_book(container)
            if book:
                books.append(book)
        
        return books
    
    def _extract_book(self, container: BeautifulSoup) -> Book | None:
        """
        Extract book data from a single container element.
        
        Uses CSS selectors and safe .get() calls to handle
        missing elements gracefully.
        
        Args:
            container: BeautifulSoup element containing book data
            
        Returns:
            Book object or None if extraction failed
        """
        try:
            # Extract title using CSS selector
            title_element = container.select_one(self.SELECTORS["title"])
            title = title_element.get("title", "").strip() if title_element else ""
            
            # Skip if no title found
            if not title:
                self.logger.warning("Skipping book - no title found")
                return None
            
            # Extract price (handle missing element)
            price_element = container.select_one(self.SELECTORS["price"])
            price = price_element.text.strip() if price_element else "N/A"
            
            # Extract availability (handle missing element)
            availability_element = container.select_one(self.SELECTORS["availability"])
            availability = availability_element.text.strip() if availability_element else "Unknown"
            
            return Book(
                title=title,
                price=price,
                availability=availability,
                source=self.source_name
            )
            
        except Exception as e:
            self.logger.warning(f"Failed to extract book: {e}")
            return None
    
    def close(self) -> None:
        """Close HTTP client and release resources."""
        if self._http_client:
            self._http_client.close()
            self._http_client = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()