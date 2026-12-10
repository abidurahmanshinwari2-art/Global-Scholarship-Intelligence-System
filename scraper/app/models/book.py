"""
Data models for books.

Defines the core entity structure for book information
scraped from websites like books.toscrape.com
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Book:
    """
    Book entity representing a scraped book.
    
    This model captures essential book information from e-commerce
    or book catalog websites.
    
    Attributes:
        title: Book title
        price: Price in the site's currency (as string for flexibility)
        availability: Stock availability text
        source: Website where the book was found
    """
    title: str
    price: str
    availability: str
    source: str = "books.toscrape.com"
    
    def __post_init__(self) -> None:
        """Validate required fields."""
        if not self.title:
            raise ValueError("Book title is required")
    
    def __repr__(self) -> str:
        return f"Book(title={self.title!r}, price={self.price!r})"