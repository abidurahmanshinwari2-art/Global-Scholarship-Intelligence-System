#!/usr/bin/env python
"""
Script to initialize the database.

Usage:
    python init_db.py
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from scraper.database.connection import init_db, drop_db
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


def main():
    """Initialize database tables."""
    logger.info("Initializing GSIS database...")
    
    # Uncomment to drop existing tables first
    # logger.warning("Dropping existing tables...")
    # drop_db()
    
    init_db()
    logger.info("Database initialized successfully!")
    logger.info("Database file: gsis.db")


if __name__ == "__main__":
    main()