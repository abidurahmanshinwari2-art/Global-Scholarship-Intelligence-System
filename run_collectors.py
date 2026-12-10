#!/usr/bin/env python
"""
Script to run scholarship collectors.

Usage:
    python run_collectors.py
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from scraper.collector_runner import run_all_collectors, registry, register_collector
from scraper.app.collectors.books import BookCollector
from scraper.app.collectors.generic import GenericScholarshipCollector
from scraper.database.connection import init_db
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


def main():
    """Main entry point."""
    logger.info("=" * 60)
    logger.info("GSIS Collector Runner")
    logger.info("=" * 60)
    
    # Initialize database
    logger.info("Initializing database...")
    init_db()
    
    # Register collectors (add your collectors here)
    # Note: BookCollector is just an example, doesn't collect scholarships
    # Uncomment to register real collectors:
    # register_collector(GenericScholarshipCollector)
    
    logger.info(f"Registered collectors: {len(registry.get_all())}")
    
    if not registry.get_all():
        logger.warning("No collectors registered!")
        logger.info("To register collectors, edit run_collectors.py")
        logger.info("Example: register_collector(YourCollectorClass)")
        return
    
    # Run all collectors
    logger.info("Starting collection...")
    results = run_all_collectors()
    
    # Print summary
    logger.info("=" * 60)
    logger.info("Collection Summary")
    logger.info("=" * 60)
    logger.info(f"Collectors run: {results['collectors_run']}")
    logger.info(f"Collectors failed: {results['collectors_failed']}")
    logger.info(f"Total collected: {results['total_collected']}")
    logger.info(f"Total saved: {results['total_saved']}")
    logger.info(f"Total updated: {results['total_updated']}")
    logger.info(f"Total failed: {results['total_failed']}")
    logger.info(f"Duration: {results['duration_seconds']:.2f}s")
    logger.info("=" * 60)
    
    # Print per-collector results
    for result in results['collector_results']:
        status = "✓" if result['success'] else "✗"
        logger.info(
            f"{status} {result['collector']}: "
            f"collected={result['collected']}, "
            f"saved={result['saved']}, "
            f"updated={result['updated']}, "
            f"failed={result['failed']}"
        )
        if result['error']:
            logger.error(f"  Error: {result['error']}")


if __name__ == "__main__":
    main()