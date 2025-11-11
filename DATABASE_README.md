# Solar PPA Financial Platform - Database & Backend Services

Production-ready database and backend services layer for the Solar PPA Financial Platform.

## Overview

This implementation provides a comprehensive database and backend services layer with:

- **SQLAlchemy ORM** for database operations
- **PostgreSQL and SQLite** support
- **FastAPI REST API** with authentication
- **Alembic migrations** for schema management
- **Comprehensive test suite**
- **Audit logging** and security features

## Architecture

```
solar-ppa-financial-platform/
├── core/
│   ├── __init__.py
│   ├── database.py       # Database connection & session management
│   ├── models.py         # SQLAlchemy ORM models
│   ├── schemas.py        # Pydantic validation schemas
│   ├── crud.py           # CRUD operations
│   ├── auth.py           # Authentication & authorization
│   └── api.py            # FastAPI REST endpoints
├── migrations/
│   ├── __init__.py
│   ├── env.py            # Alembic environment
│   ├── script.py.mako    # Migration template
│   └── versions/
│       └── 001_initial.py # Initial schema migration
├── tests/
│   ├── __init__.py
│   └── test_database.py  # Comprehensive test suite
├── scripts/
│   └── example_usage.py  # Example usage script
├── main.py               # FastAPI application
├── alembic.ini          # Alembic configuration
└── requirements.txt      # Python dependencies
```

## Database Schema

### Tables

1. **users** - User accounts and authentication
2. **projects** - Main project entities
3. **project_versions** - Version history for projects
4. **site_surveys** - Geospatial and site data
5. **shadow_analyses** - Shadow analysis results
6. **risk_assessments** - Natural calamities risk assessment
7. **weather_data** - Weather API integration data
8. **solar_potentials** - Solar generation calculations
9. **layouts** - AutoCAD design layouts
10. **components** - BOS component selections
11. **financial_models** - Financial metrics and projections
12. **audit_logs** - Complete audit trail

### Key Features

- **Soft deletes** for projects and layouts
- **Version control** for projects
- **Timestamps** (created_at, updated_at) on all tables
- **Foreign key constraints** with cascading deletes
- **Indexes** for query performance
- **JSON fields** for flexible metadata storage

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Database

Set environment variables:

```bash
# For SQLite (default)
export DB_TYPE=sqlite
export SQLITE_DB_PATH=solar_ppa.db

# For PostgreSQL
export DB_TYPE=postgresql
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=solar_ppa
export DB_USER=postgres
export DB_PASSWORD=your_password

# Or use direct DATABASE_URL
export DATABASE_URL=postgresql://user:pass@localhost:5432/dbname
```

### 3. Set Secret Key

```bash
export SECRET_KEY=your-secret-key-here
export ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 4. Run Migrations

```bash
# Run initial migration
alembic upgrade head
```

## Usage

### Starting the API Server

```bash
# Development mode with auto-reload
uvicorn main:app --reload --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000
```

Access the API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Example Usage Script

```bash
python scripts/example_usage.py
```

This script demonstrates:
- Database initialization
- User creation and authentication
- Complete project workflow
- Data export

### Direct Database Usage

```python
from core.database import init_db, get_db_session
from core import crud, schemas, auth

# Initialize database
init_db()

# Create a user
with get_db_session() as db:
    user_data = schemas.UserCreate(
        email="user@example.com",
        username="user",
        password="password123"
    )
    hashed_password = auth.hash_password(user_data.password)
    user = crud.create_user(db, user_data, hashed_password)

# Create a project
with get_db_session() as db:
    project_data = schemas.ProjectCreate(
        name="My Solar Project",
        location="Phoenix, AZ",
        capacity_kw=1000.0
    )
    project = crud.create_project(db, project_data, user.id)
```

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info

### Projects

- `POST /api/projects/` - Create project
- `GET /api/projects/` - List projects
- `GET /api/projects/{id}` - Get project
- `PATCH /api/projects/{id}` - Update project
- `DELETE /api/projects/{id}` - Delete project (soft delete)
- `GET /api/projects/{id}/export` - Export complete project

### Site Surveys

- `POST /api/site-surveys/` - Create site survey
- `GET /api/site-surveys/project/{project_id}` - Get site survey
- `PATCH /api/site-surveys/project/{project_id}` - Update site survey

### Shadow Analysis

- `POST /api/shadow-analyses/` - Create shadow analysis
- `GET /api/shadow-analyses/project/{project_id}` - Get all analyses
- `GET /api/shadow-analyses/project/{project_id}/latest` - Get latest

### Risk Assessment

- `POST /api/risk-assessments/` - Create risk assessment
- `GET /api/risk-assessments/project/{project_id}` - Get assessment
- `PATCH /api/risk-assessments/project/{project_id}` - Update assessment

### Weather Data

- `POST /api/weather/` - Create weather data
- `GET /api/weather/project/{project_id}` - Get weather data
- `GET /api/weather/project/{project_id}/latest` - Get latest data

### Solar Potential

- `POST /api/solar-potential/` - Create calculation
- `GET /api/solar-potential/project/{project_id}` - Get potential
- `PATCH /api/solar-potential/project/{project_id}` - Update potential

### Layouts

- `POST /api/layouts/` - Create layout
- `GET /api/layouts/project/{project_id}` - Get layouts
- `GET /api/layouts/{id}` - Get layout
- `PATCH /api/layouts/{id}` - Update layout
- `DELETE /api/layouts/{id}` - Delete layout

### Components

- `POST /api/components/` - Create component
- `GET /api/components/project/{project_id}` - Get components
- `PATCH /api/components/{id}` - Update component
- `DELETE /api/components/{id}` - Delete component

### Financial Models

- `POST /api/financial-models/` - Create financial model
- `GET /api/financial-models/project/{project_id}` - Get model
- `PATCH /api/financial-models/project/{project_id}` - Update model

## Authentication

The API uses JWT (JSON Web Tokens) for authentication.

### Getting a Token

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user&password=password123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Using the Token

```bash
curl -X GET "http://localhost:8000/api/projects/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test File

```bash
pytest tests/test_database.py -v
```

### Run with Coverage

```bash
pytest tests/ --cov=core --cov-report=html
```

## Database Migrations

### Create New Migration

```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade to specific version
alembic upgrade 001

# Downgrade one version
alembic downgrade -1
```

### Check Current Version

```bash
alembic current
```

### View Migration History

```bash
alembic history
```

## Security Features

### Password Security

- Passwords hashed using bcrypt
- Configurable hash rounds
- Secure password verification

### JWT Tokens

- Signed with HS256 algorithm
- Configurable expiration time
- User information embedded in token

### Authorization

- User-based access control
- Project ownership validation
- Superuser permissions
- Resource-level access checks

### Audit Logging

- All operations logged
- User tracking
- IP address and user agent capture
- Change history tracking

## Performance Optimizations

### Database Indexes

- Primary key indexes on all tables
- Foreign key indexes
- Composite indexes for common queries
- Created/updated timestamp indexes

### Connection Pooling

- SQLAlchemy connection pool
- Configurable pool size
- Connection pre-ping for reliability
- Connection recycling

### Query Optimization

- Eager loading for relationships
- Pagination support
- Filtering and sorting
- Selective field loading

## Data Export/Import

### Export Project

```python
from core import crud
from core.database import get_db_session

with get_db_session() as db:
    export_data = crud.export_project(db, project_id=1)

    # Save to JSON
    import json
    with open('project.json', 'w') as f:
        json.dump(export_data, f, indent=2, default=str)
```

### Export Format

The export includes:
- Project details
- Site survey
- All shadow analyses
- Risk assessment
- All weather data
- Solar potential
- All layouts
- All components
- Financial model

## Multi-User Support

### User Roles

- **Regular User**: Can create and manage own projects
- **Superuser**: Can access and manage all projects

### Project Access Control

- Projects owned by creator
- Superusers can access all projects
- Authorization checks on all endpoints

## Backup and Restore

### SQLite Backup

```bash
# Backup
cp solar_ppa.db solar_ppa_backup_$(date +%Y%m%d).db

# Restore
cp solar_ppa_backup_20240101.db solar_ppa.db
```

### PostgreSQL Backup

```bash
# Backup
pg_dump -U postgres solar_ppa > backup_$(date +%Y%m%d).sql

# Restore
psql -U postgres solar_ppa < backup_20240101.sql
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Full database connection URL | `sqlite:///solar_ppa.db` |
| `DB_TYPE` | Database type (sqlite/postgresql) | `sqlite` |
| `DB_HOST` | PostgreSQL host | `localhost` |
| `DB_PORT` | PostgreSQL port | `5432` |
| `DB_NAME` | Database name | `solar_ppa` |
| `DB_USER` | Database user | `postgres` |
| `DB_PASSWORD` | Database password | `` |
| `SECRET_KEY` | JWT signing key | `` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration | `30` |

## Production Deployment

### Recommendations

1. **Use PostgreSQL** for production
2. **Set strong SECRET_KEY**
3. **Configure CORS** appropriately
4. **Enable HTTPS** with reverse proxy
5. **Set up monitoring** and logging
6. **Regular backups** of database
7. **Use connection pooling**
8. **Set resource limits**

### Example Systemd Service

```ini
[Unit]
Description=Solar PPA API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/solar-ppa
Environment="DATABASE_URL=postgresql://user:pass@localhost/solar_ppa"
Environment="SECRET_KEY=your-secret-key"
ExecStart=/opt/solar-ppa/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

## Troubleshooting

### Database Connection Issues

```python
from core.database import get_db_info

# Check database info
info = get_db_info()
print(info)
```

### Migration Conflicts

```bash
# Reset migrations (CAUTION: Data loss!)
alembic downgrade base
alembic upgrade head
```

### Test Database Cleanup

```bash
rm test_solar_ppa.db
```

## Contributing

When contributing to this project:

1. Run tests before committing
2. Follow PEP 8 style guidelines
3. Update documentation for API changes
4. Create migrations for schema changes
5. Add tests for new features

## License

See LICENSE file for details.

## Support

For issues and questions:
- GitHub Issues: [repository URL]
- Documentation: This README
- API Docs: http://localhost:8000/docs
