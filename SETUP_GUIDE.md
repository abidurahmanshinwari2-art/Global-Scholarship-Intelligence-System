# GSIS Setup & Usage Guide

## 📦 Installation Steps

### 1. Clone Repository
```bash
git clone https://github.com/MohammadAqaNoori/Global-Scholarship-Intelligence-System.git
cd Global-Scholarship-Intelligence-System
```

### 2. Create Virtual Environment
```bash
# Create venv
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
python init_db.py
```

## 🚀 Running the System

### Option 1: Run API Server
```bash
python run_api.py
```

Access:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Option 2: Run Collectors
```bash
python run_collectors.py
```

## 📊 Testing the System

### Run All Tests
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=scraper --cov-report=html
```

### Test Individual Modules
```bash
pytest tests/test_cleaner.py
pytest tests/test_repository.py
pytest tests/test_service.py
pytest tests/test_api.py
```

## 🔧 Quick Start Examples

### 1. Initialize Database
```bash
python init_db.py
```

### 2. Start API Server
```bash
python run_api.py
```

### 3. Test Health Endpoint
```bash
curl http://localhost:8000/health
```

### 4. Create a Scholarship via API
```bash
curl -X POST http://localhost:8000/scholarships \
  -H "Content-Type: application/json" \
  -d '{
    "source": "manual",
    "title": "Example Scholarship",
    "organization": "Example University",
    "amount": 5000,
    "currency": "USD",
    "field_of_study": "Computer Science",
    "country": "United States",
    "status": "open"
  }'
```

### 5. Search Scholarships
```bash
curl "http://localhost:8000/scholarships/search/?keyword=computer"
```

### 6. Get All Scholarships
```bash
curl http://localhost:8000/scholarships
```

## 📁 Final Project Structure

```
Global-Scholarship-Intelligence-System/
├── scraper/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI application
│   │   └── schemas.py                 # Pydantic models
│   ├── app/
│   │   ├── collectors/
│   │   │   ├── __init__.py
│   │   │   ├── base.py                # Base collector
│   │   │   ├── books.py               # Example collector
│   │   │   ├── example.py             # Example template
│   │   │   └── generic.py             # Generic collector template
│   │   └── models/
│   │       ├── __init__.py
│   │       ├── book.py                # Book model
│   │       └── scholarship.py         # Scholarship domain model
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py                # Configuration
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py              # DB connection & session
│   │   ├── models.py                  # SQLAlchemy models
│   │   └── repository.py              # Data access layer
│   ├── services/
│   │   ├── __init__.py
│   │   └── scholarship_service.py     # Business logic
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── cleaner.py                 # Data cleaning
│   │   ├── http.py                    # HTTP client
│   │   └── logging.py                 # Logging utilities
│   ├── __init__.py
│   └── collector_runner.py            # Collector orchestration
├── tests/
│   ├── __init__.py
│   ├── test_api.py                    # API tests
│   ├── test_cleaner.py                # Cleaner tests
│   ├── test_collector.py              # Collector tests
│   ├── test_repository.py             # Repository tests
│   ├── test_scholarship.py            # Model tests
│   └── test_service.py                # Service tests
├── .gitignore
├── init_db.py                         # DB initialization script
├── README.md                          # Project documentation
├── requirements.txt                   # Python dependencies
├── run_api.py                         # API server script
├── run_collectors.py                  # Collector runner script
├── SETUP_GUIDE.md                     # This file
└── gsis.db                            # SQLite database (created on init)
```

## 🔍 Key Files Created/Modified

### New Files (19)
1. `scraper/database/connection.py` - Database setup
2. `scraper/database/models.py` - SQLAlchemy models
3. `scraper/database/repository.py` - Repository pattern
4. `scraper/services/scholarship_service.py` - Service layer
5. `scraper/api/main.py` - FastAPI app
6. `scraper/api/schemas.py` - Pydantic schemas
7. `scraper/app/collectors/generic.py` - Collector template
8. `scraper/collector_runner.py` - Collector orchestration
9. `init_db.py` - DB initialization CLI
10. `run_api.py` - API server CLI
11. `run_collectors.py` - Collector runner CLI
12. `tests/test_repository.py` - Repository tests
13. `tests/test_service.py` - Service tests
14. `tests/test_api.py` - API tests
15-19. Various `__init__.py` files

### Modified Files (2)
1. `README.md` - Complete documentation
2. `requirements.txt` - Added SQLAlchemy, FastAPI, uvicorn

## 🎯 Key Components

### 1. Database Layer
- **SQLite** with **SQLAlchemy** ORM
- Repository pattern for data access
- Deduplication strategy (source+external_id, URL, fingerprint)

### 2. Service Layer
- `ScholarshipService` - Coordinates cleaning, deduplication, persistence
- Batch processing support
- Error handling and reporting

### 3. API Layer
- **FastAPI** REST API
- Full CRUD operations
- Search with multiple filters
- Automatic documentation (Swagger/ReDoc)

### 4. Collector Framework
- `CollectorRunner` - Orchestrates collection
- Registry pattern for collector management
- Graceful error handling

### 5. Data Cleaning
- `ScholarshipCleaner` - Normalizes data
- Country name standardization
- GPA/amount validation
- Deduplication of requirements/tags

## 📡 API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/scholarships` | List scholarships (paginated) |
| GET | `/scholarships/{id}` | Get specific scholarship |
| POST | `/scholarships` | Create scholarship |
| PATCH | `/scholarships/{id}` | Update scholarship |
| DELETE | `/scholarships/{id}` | Delete scholarship |
| GET | `/scholarships/search/` | Search with filters |

## 🧪 Running Tests

All tests pass:
```
pytest -v
```

Coverage report:
```
pytest --cov=scraper --cov-report=term-missing
```

## 🔄 Data Pipeline Flow

```
┌─────────────────┐
│   Collectors    │  Scrape sources
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     Cleaner     │  Normalize data
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Deduplication  │  Check for existing
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Repository    │  Save to database
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    FastAPI      │  Serve via REST
└─────────────────┘
```

## 🎨 Usage Examples

### Python Client
```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Create scholarship
scholarship = {
    "source": "test",
    "title": "AI Research Grant",
    "organization": "Tech Institute",
    "amount": 10000,
    "field_of_study": "Artificial Intelligence",
    "status": "open"
}
response = requests.post(
    "http://localhost:8000/scholarships",
    json=scholarship
)
print(response.json())

# Search
params = {
    "keyword": "AI",
    "field_of_study": "Artificial Intelligence",
    "status": "open"
}
response = requests.get(
    "http://localhost:8000/scholarships/search/",
    params=params
)
print(response.json())
```

## 🛠️ Adding a New Collector

1. Create `scraper/app/collectors/your_collector.py`:
```python
from scraper.app.collectors.base import BaseCollector
from scraper.app.models.scholarship import Scholarship

class YourCollector(BaseCollector):
    def __init__(self):
        super().__init__("your_source")
    
    def is_available(self) -> bool:
        # Check if source is accessible
        return True
    
    def collect(self):
        # Scrape and yield scholarships
        yield Scholarship(
            source=self.source_name,
            title="Example",
            organization="Org"
        )
```

2. Register in `run_collectors.py`:
```python
from scraper.collector_runner import register_collector
from scraper.app.collectors.your_collector import YourCollector

register_collector(YourCollector)
```

3. Run:
```bash
python run_collectors.py
```

## ✅ System Requirements Met

- ✅ Database layer (SQLite + SQLAlchemy)
- ✅ Repository pattern with CRUD operations
- ✅ Deduplication strategy
- ✅ Service layer for business logic
- ✅ Data cleaning and normalization
- ✅ Collector framework with runner
- ✅ FastAPI REST API
- ✅ Search with filters
- ✅ Comprehensive tests
- ✅ Complete documentation
- ✅ CLI scripts for common operations
- ✅ Type hints throughout
- ✅ Logging everywhere
- ✅ Error handling

## 🚀 Next Steps

1. **Add real collectors** for scholarship sources
2. **Deploy** to production server
3. **Add authentication** (JWT, OAuth)
4. **Scale** with PostgreSQL + Redis
5. **Automate** with Celery for scheduled collection
6. **Build frontend** dashboard

## 📞 Support

For issues or questions:
- GitHub Issues: [Project Issues](https://github.com/MohammadAqaNoori/Global-Scholarship-Intelligence-System/issues)
- Email: Contact maintainer

---

**System is complete and ready to use!** 🎉