"""
Collector runner - orchestrates scholarship collection.

Runs registered collectors and sends results to ScholarshipService.
"""
from typing import List, Type
from datetime import datetime

from scraper.app.collectors.base import BaseCollector, CollectorError
from scraper.app.models.scholarship import Scholarship
from scraper.database.connection import SessionLocal
from scraper.services.scholarship_service import ScholarshipService
from scraper.utils.logging import get_logger


logger = get_logger(__name__)


class CollectorRegistry:
    """Registry of available collectors."""
    
    def __init__(self):
        self._collectors: List[Type[BaseCollector]] = []
    
    def register(self, collector_class: Type[BaseCollector]):
        """Register a collector class."""
        self._collectors.append(collector_class)
        logger.info(f"Registered collector: {collector_class.__name__}")
    
    def get_all(self) -> List[Type[BaseCollector]]:
        """Get all registered collectors."""
        return self._collectors


# Global registry
registry = CollectorRegistry()


class CollectorRunner:
    """
    Runs collectors and processes results.
    """
    
    def __init__(self):
        self.registry = registry
    
    def run_all(self) -> dict:
        """
        Run all registered collectors.
        
        Returns:
            Summary dictionary with results
        """
        start_time = datetime.now()
        
        results = {
            "start_time": start_time.isoformat(),
            "collectors_run": 0,
            "collectors_failed": 0,
            "total_collected": 0,
            "total_saved": 0,
            "total_updated": 0,
            "total_failed": 0,
            "collector_results": []
        }
        
        collectors = self.registry.get_all()
        
        if not collectors:
            logger.warning("No collectors registered")
            return results
        
        logger.info(f"Running {len(collectors)} collectors...")
        
        for collector_class in collectors:
            collector_result = self._run_collector(collector_class)
            results["collector_results"].append(collector_result)
            
            if collector_result["success"]:
                results["collectors_run"] += 1
                results["total_collected"] += collector_result["collected"]
                results["total_saved"] += collector_result["saved"]
                results["total_updated"] += collector_result["updated"]
                results["total_failed"] += collector_result["failed"]
            else:
                results["collectors_failed"] += 1
        
        end_time = datetime.now()
        results["end_time"] = end_time.isoformat()
        results["duration_seconds"] = (end_time - start_time).total_seconds()
        
        logger.info(
            f"Collection complete: {results['collectors_run']} collectors, "
            f"{results['total_saved']} saved, {results['total_updated']} updated"
        )
        
        return results
    
    def run_collector(self, collector_class: Type[BaseCollector]) -> dict:
        """
        Run a specific collector.
        
        Args:
            collector_class: Collector class to instantiate and run
            
        Returns:
            Result dictionary
        """
        return self._run_collector(collector_class)
    
    def _run_collector(self, collector_class: Type[BaseCollector]) -> dict:
        """
        Internal method to run a collector.
        
        Args:
            collector_class: Collector class
            
        Returns:
            Result dictionary
        """
        collector_name = collector_class.__name__
        result = {
            "collector": collector_name,
            "success": False,
            "collected": 0,
            "saved": 0,
            "updated": 0,
            "failed": 0,
            "error": None
        }
        
        logger.info(f"Running collector: {collector_name}")
        
        try:
            with collector_class() as collector:
                # Check availability
                if not collector.is_available():
                    logger.warning(f"Collector unavailable: {collector_name}")
                    result["error"] = "Source unavailable"
                    return result
                
                # Collect scholarships
                scholarships = list(collector.collect())
                result["collected"] = len(scholarships)
                
                if not scholarships:
                    logger.info(f"No scholarships collected from {collector_name}")
                    result["success"] = True
                    return result
                
                # Process through service
                db = SessionLocal()
                try:
                    service = ScholarshipService(db)
                    batch_result = service.process_batch(scholarships)
                    
                    result["saved"] = batch_result["created"]
                    result["updated"] = batch_result["updated"]
                    result["failed"] = batch_result["failed"]
                    result["success"] = True
                    
                finally:
                    db.close()
                
                logger.info(
                    f"{collector_name}: {result['saved']} saved, "
                    f"{result['updated']} updated, {result['failed']} failed"
                )
                
        except CollectorError as e:
            logger.error(f"Collector error in {collector_name}: {e}")
            result["error"] = str(e)
        except Exception as e:
            logger.error(f"Unexpected error in {collector_name}: {e}")
            result["error"] = str(e)
        
        return result


def register_collector(collector_class: Type[BaseCollector]):
    """
    Decorator to register a collector.
    
    Usage:
        @register_collector
        class MyCollector(BaseCollector):
            ...
    """
    registry.register(collector_class)
    return collector_class


def run_all_collectors() -> dict:
    """
    Convenience function to run all collectors.
    
    Returns:
        Results summary
    """
    runner = CollectorRunner()
    return runner.run_all()