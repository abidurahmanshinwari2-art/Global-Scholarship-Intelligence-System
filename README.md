# Global Scholarship Intelligence System (GSIS)

A production-grade scholarship data collection, management, and search platform.

## 🎯 Project Purpose

GSIS collects scholarship data from multiple sources, cleans and normalizes it, stores it in a database, and provides a REST API for searching and managing scholarships.

## 🏗️ Architecture

```
┌─────────────┐
│ Collectors  │  Scrape scholarship sources
└──────┬──────┘
       │
       v
┌─────────────┐
│   Cleaner   │  Normalize and validate data
└──────┬──────┘
       │
       v
┌─────────────┐
│Deduplication│  Check for existing records
└──────┬──────┘
       │
       v
┌─────────────┐
│  Database   │  SQLite + SQLAlchemy
└──────┬──────┘
       │
       v
┌─────────────┐
│  FastAPI    │  REST API
└─────────────┘
```

## 📁 Project Structure

```
gsis/
├── scraper/
│   ├── api/
│   │   ├── main.py              # FastAPI app
│   │   └── schemas.py           # Pydantic models
│   ├── app/
│   │   ├── collectors/
│   │   │   ├── base.py          # Base collector
│   │   │   ├── books.py         # Example collector
│   │   │   └── generic.py       # Scholarship collector template
│   │   └── models/
│   │       ├── scholarship.py   # Domain model
│   │       └── book.py          # Book model (example)
│   ├── database/
│   │   ├── connection.py        # DB setup
│   │   ├── models.py            # SQLAlchemy models
│   │   └── repository.py        # Data access layer
│   ├── services/
│   │   └── scholarship_service.py  # Business logic
│   ├── config/
│   │   └── settings.py          # Configuration
│   ├── utils/
│   │   ├── cleaner.py           # Data cleaning
│   │   ├── http.py              # HTTP client
│   │   └── logging.py           # Logging utils
│   └── collector_runner.py      # Collector orchestration
├── tests/                       # Unit tests
├── run_collectors.py            # CLI to run collectors
├── run_api.py                   # CLI to start API
├── init_db.py                   # CLI to initialize DB
├── requirements.txt             # Dependencies
└── README.md                    # This file
```

## 🚀 Installation

### Prerequisites

- Python 3.11+
- pip

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/MohammadAqaNoori/Global-Scholarship-Intelligence-System.git
   cd Global-Scholarship-Intelligence-System
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database**
   ```bash
   python init_db.py
   ```

## 📊 Database Setup

The system uses SQLite with SQLAlchemy ORM.

**Initialize database:**
```bash
python init_db.py
```

This creates `gsis.db` in the project root with the following schema:

- **scholarships** table with 40+ fields
- Indexes on: id, source, external_id, status, country, application_url
- JSON fields for: requirements, tags, eligible_countries, essay_topics

## 🔄 Running Collectors

Collectors scrape scholarship data from various sources.

**Run all registered collectors:**
```bash
python run_collectors.py
```

### Registering Collectors

Edit `run_collectors.py` to register your collectors:

```python
from scraper.collector_runner import register_collector
from scraper.app.collectors.your_collector import YourCollector

# Register collector
register_collector(YourCollector)
```

### Creating a New Collector

1. Extend `BaseCollector` or use `GenericScholarshipCollector` as template
2. Implement `is_available()` and `collect()` methods
3. Return `Scholarship` objects
4. Register in `run_collectors.py`

Example:
```python
from scraper.app.collectors.base import BaseCollector
from scraper.app.models.scholarship import Scholarship

class MyCollector(BaseCollector):
    def __init__(self):
        super().__init__("my_source")
    
    def is_available(self) -> bool:
        return True
    
    def collect(self):
        yield Scholarship(
            source=self.source_name,
            title="Example Scholarship",
            organization="Example Org"
        )
```

## 🌐 Running the API

**Start the FastAPI server:**
```bash
python run_api.py
```

The API will be available at: `http://localhost:8000`

**API Documentation:**
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 📡 API Endpoints

### Health Check
```http
GET /health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2026-08-26T19:30:00",
  "database": "connected",
  "total_scholarships": 42
}
```

### Get All Scholarships
```http
GET /scholarships?skip=0&limit=100
```

### Get Scholarship by ID
```http
GET /scholarships/{id}
```

### Create Scholarship
```http
POST /scholarships
Content-Type: application/json

{
  "source": "test",
  "title": "Merit Scholarship",
  "organization": "University",
  "amount": 5000,
  "currency": "USD",
  "status": "open"
}
```

### Update Scholarship
```http
PATCH /scholarships/{id}
Content-Type: application/json

{
  "status": "closed"
}
```

### Delete Scholarship
```http
DELETE /scholarships/{id}
```

### Search Scholarships
```http
GET /scholarships/search/?keyword=engineering&country=United%20States&status=open
```

Query parameters:
- `keyword` - Search in title, organization, description
- `country` - Filter by country
- `funding_type` - Filter by funding type (full, partial, grant, etc.)
- `field_of_study` - Filter by field of study
- `eligibility_level` - Filter by eligibility level
- `status` - Filter by status (open, closed, upcoming)
- `skip` - Pagination offset
- `limit` - Results per page (max 1000)

## 🧪 Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=scraper

# Run specific test file
pytest tests/test_cleaner.py
```

## 🔧 Configuration

Edit `scraper/config/settings.py` to configure:

- Database connection
- HTTP client settings (timeout, retries, rate limiting)
- User agent
- Logging levels

## 📦 Data Pipeline

1. **Collection**: Collectors scrape sources and yield `Scholarship` objects
2. **Cleaning**: `ScholarshipCleaner` normalizes data (whitespace, country names, GPA, etc.)
3. **Deduplication**: Checks for existing records using:
   - `source` + `external_id`
   - `application_url`
   - `title` + `organization` + `deadline`
4. **Storage**: Saves to SQLite via SQLAlchemy
5. **API**: FastAPI exposes REST endpoints for queries

## 🎨 Example API Usage

### Using cURL

```bash
# Health check
curl http://localhost:8000/health

# Get scholarships
curl http://localhost:8000/scholarships?limit=10

# Search
curl "http://localhost:8000/scholarships/search/?keyword=computer%20science&country=USA"

# Create scholarship
curl -X POST http://localhost:8000/scholarships \
  -H "Content-Type: application/json" \
  -d '{
    "source": "test",
    "title": "CS Scholarship",
    "organization": "Tech University",
    "amount": 10000,
    "field_of_study": "Computer Science",
    "status": "open"
  }'
```

### Using Python requests

```python
import requests

# Get scholarships
response = requests.get("http://localhost:8000/scholarships")
scholarships = response.json()

# Search
response = requests.get(
    "http://localhost:8000/scholarships/search/",
    params={
        "keyword": "engineering",
        "country": "United States",
        "status": "open"
    }
)
results = response.json()
```

## 🔍 Features

- ✅ HTTP client with retry and rate limiting
- ✅ BeautifulSoup-based HTML parsing
- ✅ Data cleaning and normalization
- ✅ Country name normalization with ISO codes
- ✅ Deduplication strategy
- ✅ SQLite database with SQLAlchemy
- ✅ Repository pattern for data access
- ✅ Service layer for business logic
- ✅ FastAPI REST API
- ✅ Pydantic validation
- ✅ Full-text search
- ✅ Comprehensive logging
- ✅ Unit tests

## 🛠️ Development

### Adding a New Collector

1. Create file in `scraper/app/collectors/`
2. Extend `BaseCollector`
3. Implement required methods
4. Register in `run_collectors.py`

### Running in Development

```bash
# Terminal 1: Start API with auto-reload
python run_api.py

# Terminal 2: Run collectors
python run_collectors.py
```

## 📝 License

MIT

## 👥 Contributors

- Mohammad Aqa Noori

## 🔮 Future Enhancements

- [ ] Authentication & authorization
- [ ] PostgreSQL support
- [ ] Celery for scheduled collection
- [ ] Redis for caching
- [ ] Selenium/Playwright for JS-heavy sites
- [ ] Docker containerization
- [ ] AI-powered matching
- [ ] Email notifications
- [ ] Frontend dashboard