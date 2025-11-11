# Setup Guide - Solar PPA Financial Platform

## Quick Start

Follow these steps to set up the database and backend services:

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
nano .env
```

At minimum, set a secure SECRET_KEY:
```
SECRET_KEY=your-very-secure-secret-key-here
```

### 3. Initialize Database

For SQLite (default, good for development):
```bash
# Database will be created automatically
python -c "from core.database import init_db; init_db()"
```

For PostgreSQL (recommended for production):
```bash
# 1. Create database
createdb solar_ppa

# 2. Set environment variables
export DATABASE_URL=postgresql://user:password@localhost:5432/solar_ppa

# 3. Initialize
python -c "from core.database import init_db; init_db()"
```

### 4. Run Migrations

```bash
alembic upgrade head
```

### 5. Run Example Script

```bash
python scripts/example_usage.py
```

This will:
- Create a test user
- Create a sample project
- Add all related data
- Export project to JSON

### 6. Start API Server

```bash
# Development mode (with auto-reload)
uvicorn main:app --reload

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000
```

Visit:
- API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## Testing

### Run Tests

```bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=core --cov-report=html

# Specific test file
pytest tests/test_database.py -v
```

## Verification Checklist

- [ ] Dependencies installed
- [ ] Environment configured
- [ ] Database initialized
- [ ] Migrations applied
- [ ] Example script runs successfully
- [ ] API server starts
- [ ] Tests pass
- [ ] API documentation accessible

## Project Structure Created

```
✓ core/
  ✓ database.py       (Database connection & session management)
  ✓ models.py         (12 SQLAlchemy models)
  ✓ schemas.py        (Pydantic validation schemas)
  ✓ crud.py           (Complete CRUD operations)
  ✓ auth.py           (Authentication & authorization)
  ✓ api.py            (FastAPI REST endpoints)

✓ migrations/
  ✓ env.py            (Alembic environment)
  ✓ script.py.mako    (Migration template)
  ✓ versions/
    ✓ 001_initial.py  (Initial schema with all tables)

✓ tests/
  ✓ test_database.py  (Comprehensive test suite)
  ✓ conftest.py       (Pytest configuration)

✓ scripts/
  ✓ example_usage.py  (Example usage demonstration)

✓ Configuration Files:
  ✓ main.py           (FastAPI application)
  ✓ alembic.ini       (Alembic configuration)
  ✓ requirements.txt  (Python dependencies)
  ✓ .env.example      (Environment template)
  ✓ DATABASE_README.md (Complete documentation)
  ✓ SETUP.md          (This file)
```

## Features Implemented

### Database Features
- ✓ SQLite support (development)
- ✓ PostgreSQL support (production)
- ✓ Connection pooling
- ✓ Session management
- ✓ Soft deletes
- ✓ Timestamps on all tables
- ✓ Database indexes
- ✓ Foreign key constraints
- ✓ JSON fields for flexible data

### Tables Created (12 total)
1. ✓ users - User accounts
2. ✓ projects - Main project entities
3. ✓ project_versions - Version control
4. ✓ site_surveys - Geospatial data
5. ✓ shadow_analyses - Shadow analysis
6. ✓ risk_assessments - Risk assessment
7. ✓ weather_data - Weather integration
8. ✓ solar_potentials - Generation calculations
9. ✓ layouts - AutoCAD designs
10. ✓ components - BOS components
11. ✓ financial_models - Financial metrics
12. ✓ audit_logs - Audit trail

### Backend Services
- ✓ CRUD operations for all entities
- ✓ Data validation with Pydantic
- ✓ Business logic layer
- ✓ Authentication (JWT tokens)
- ✓ Authorization (role-based)
- ✓ Password hashing (bcrypt)
- ✓ Audit logging
- ✓ Project export/import

### API Endpoints (50+ endpoints)
- ✓ Authentication endpoints
- ✓ User management
- ✓ Project management
- ✓ Site survey endpoints
- ✓ Shadow analysis endpoints
- ✓ Risk assessment endpoints
- ✓ Weather data endpoints
- ✓ Solar potential endpoints
- ✓ Layout endpoints
- ✓ Component endpoints
- ✓ Financial model endpoints
- ✓ Health check endpoint

### Additional Features
- ✓ Alembic migrations
- ✓ Comprehensive test suite
- ✓ API documentation (Swagger/ReDoc)
- ✓ Example usage scripts
- ✓ Complete documentation
- ✓ Environment configuration
- ✓ CORS support
- ✓ Error handling

## Common Issues

### Issue: ModuleNotFoundError

**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: Database connection error

**Solution**: Check environment variables
```bash
# Verify configuration
python -c "from core.database import get_database_url; print(get_database_url())"
```

### Issue: Migration fails

**Solution**: Reset migrations (CAUTION: data loss)
```bash
alembic downgrade base
alembic upgrade head
```

### Issue: JWT token errors

**Solution**: Set SECRET_KEY
```bash
export SECRET_KEY=your-secret-key
```

## Next Steps

1. **Configure for production**
   - Use PostgreSQL
   - Set strong SECRET_KEY
   - Configure CORS properly
   - Set up HTTPS

2. **Integrate with frontend**
   - Use API endpoints
   - Implement authentication flow
   - Handle JWT tokens

3. **Add monitoring**
   - Set up logging
   - Add performance monitoring
   - Configure alerts

4. **Set up backups**
   - Regular database backups
   - Backup retention policy
   - Test restore procedures

## Support

- Documentation: See DATABASE_README.md
- API Docs: http://localhost:8000/docs
- Tests: Run `pytest tests/ -v`

## Production Checklist

Before deploying to production:

- [ ] PostgreSQL configured
- [ ] SECRET_KEY set (strong, random)
- [ ] CORS configured for your domain
- [ ] HTTPS enabled
- [ ] Database backups configured
- [ ] Monitoring and logging set up
- [ ] Environment variables secured
- [ ] API rate limiting configured
- [ ] Error tracking enabled
- [ ] Load testing performed
