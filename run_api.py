#!/usr/bin/env python
"""
Script to run the FastAPI server.

Usage:
    python run_api.py
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import uvicorn


def main():
    """Start the FastAPI server."""
    uvicorn.run(
        "scraper.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()