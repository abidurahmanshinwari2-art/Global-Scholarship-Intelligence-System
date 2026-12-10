#!/usr/bin/env python
"""
System verification script.

Checks that all components are properly installed and functional.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def check_imports():
    """Check that all required modules can be imported."""
    print("Checking imports...")
    
    try:
        import requests
        print("✓ requests")
    except ImportError:
        print("✗ requests - run: pip install requests")
        return False
    
    try:
        import sqlalchemy
        print("✓ sqlalchemy")
    except ImportError:
        print("✗ sqlalchemy - run: pip install sqlalchemy")
        return False
    
    try:
        import fastapi
        print("✓ fastapi")
    except ImportError:
        print("✗ fastapi - run: pip install fastapi")
        return False
    
    try:
        import uvicorn
        print("✓ uvicorn")
    except ImportError:
        print("✗ uvicorn - run: pip install uvicorn")
        return False
    
    try:
        from bs4 import BeautifulSoup
        print("✓ beautifulsoup4")
    except ImportError:
        print("✗ beautifulsoup4 - run: pip install beautifulsoup4")
        return False
    
    try:
        import pytest
        print("✓ pytest")
    except ImportError:
        print("✗ pytest - run: pip install pytest")
        return False
    
    return True


def check_project_structure():
    """Check that all required directories and files exist."""
    print("\nChecking project structure...")
    
    required_dirs = [
        "scraper",
        "scraper/api",
        "scraper/app",
        "scraper/app/collectors",
        "scraper/app/models",
        "scraper/config",
        "scraper/database",
        "scraper/services",
        "scraper/utils",
        "tests"
    ]
    
    for directory in required_dirs:
        path = Path(directory)
        if path.exists():
            print(f"✓ {directory}/")
        else:
            print(f"✗ {directory}/ - missing!")
            return False
    
    required_files = [
        "scraper/api/main.py",
        "scraper/api/schemas.py",
        "scraper/database/connection.py",
        "scraper/database/models.py",
        "scraper/database/repository.py",
        "scraper/services/scholarship_service.py",
        "scraper/collector_runner.py",
        "scraper/utils/cleaner.py",
        "scraper/utils/http.py",
        "init_db.py",
        "run_api.py",
        "run_collectors.py",
        "requirements.txt"
    ]
    
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} - missing!")
            return False
    
    return True


def check_database():
    """Check database connectivity."""
    print("\nChecking database...")
    
    try:
        from scraper.database.connection import init_db, engine
        from sqlalchemy import text
        
        # Try to connect
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("✓ Database connection successful")
        
        return True
    except Exception as e:
        print(f"✗ Database error: {e}")
        print("  Run: python init_db.py")
        return False


def check_api():
    """Check that API can be imported."""
    print("\nChecking API...")
    
    try:
        from scraper.api.main import app
        print("✓ FastAPI app imported successfully")
        return True
    except Exception as e:
        print(f"✗ API import error: {e}")
        return False


def main():
    """Run all checks."""
    print("=" * 60)
    print("GSIS System Verification")
    print("=" * 60)
    
    checks = [
        ("Dependencies", check_imports),
        ("Project Structure", check_project_structure),
        ("Database", check_database),
        ("API", check_api),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} check failed with error: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("Verification Summary")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - {name}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ All checks passed! System is ready to use.")
        print("\nNext steps:")
        print("1. python init_db.py          # Initialize database")
        print("2. python run_api.py           # Start API server")
        print("3. python run_collectors.py    # Run collectors")
        print("4. pytest                      # Run tests")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nTo install missing dependencies:")
        print("pip install -r requirements.txt")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())