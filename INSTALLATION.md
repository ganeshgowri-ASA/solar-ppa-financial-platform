# Installation Guide

Complete installation instructions for the Solar PPA Financial Platform.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation Methods](#installation-methods)
3. [Development Setup](#development-setup)
4. [Database Setup](#database-setup)
5. [API Keys Configuration](#api-keys-configuration)
6. [Docker Installation](#docker-installation)
7. [Production Deployment](#production-deployment)
8. [Troubleshooting](#troubleshooting)
9. [Upgrading](#upgrading)

## System Requirements

### Minimum Requirements

- **Operating System**: Linux (Ubuntu 20.04+), macOS (10.15+), or Windows 10/11
- **Python**: 3.10 or higher
- **RAM**: 4 GB (8 GB recommended for large datasets)
- **Storage**: 2 GB free space (5 GB recommended)
- **Internet**: Stable connection for API calls

### Recommended Requirements

- **Python**: 3.11 or 3.12
- **RAM**: 16 GB
- **Storage**: 10 GB+ for data caching
- **CPU**: Multi-core processor for faster calculations

### Software Dependencies

- Git
- pip or uv (package manager)
- (Optional) PostgreSQL 13+
- (Optional) Redis for caching
- (Optional) Docker & Docker Compose

## Installation Methods

### Method 1: Quick Install (Recommended for Testing)

```bash
# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Run the application
streamlit run src/app.py
```

### Method 2: Using uv (Faster Alternative)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt

# Configure and run
cp .env.example .env
streamlit run src/app.py
```

### Method 3: Development Install with Editable Mode

```bash
# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install in editable mode with dev dependencies
pip install -e ".[dev,docs]"

# Setup pre-commit hooks (optional)
pip install pre-commit
pre-commit install

# Run tests to verify installation
pytest
```

## Development Setup

### 1. Fork and Clone (for Contributors)

```bash
# Fork the repository on GitHub first, then:
git clone https://github.com/YOUR_USERNAME/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Add upstream remote
git remote add upstream https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
```

### 2. Create Virtual Environment

**Using venv (built-in)**
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

**Using conda**
```bash
conda create -n solar-ppa python=3.11
conda activate solar-ppa
pip install -r requirements.txt
```

**Using virtualenv**
```bash
pip install virtualenv
virtualenv venv
source venv/bin/activate
```

### 3. Install Dependencies

**All dependencies**
```bash
pip install -r requirements.txt
```

**Development dependencies only**
```bash
pip install -e ".[dev]"
```

**Documentation dependencies**
```bash
pip install -e ".[docs]"
```

### 4. Install Pre-commit Hooks (Recommended)

```bash
pip install pre-commit
pre-commit install

# Run hooks manually on all files
pre-commit run --all-files
```

## Database Setup

### SQLite (Default - No Setup Required)

By default, the application uses SQLite, which requires no additional setup.

```bash
# Database will be created automatically at first run
# Location: ./solar_ppa.db
```

### PostgreSQL (Recommended for Production)

**1. Install PostgreSQL**

**Ubuntu/Debian**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

**macOS**
```bash
brew install postgresql
brew services start postgresql
```

**Windows**
Download from: https://www.postgresql.org/download/windows/

**2. Create Database and User**

```bash
# Login to PostgreSQL
sudo -u postgres psql

# In PostgreSQL shell:
CREATE DATABASE solar_ppa_db;
CREATE USER solar_ppa_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE solar_ppa_db TO solar_ppa_user;
\q
```

**3. Configure Database URL**

Edit `.env` file:
```env
DATABASE_URL=postgresql://solar_ppa_user:your_secure_password@localhost:5432/solar_ppa_db
```

**4. Run Migrations**

```bash
# Initialize migrations (first time only)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

### Redis Setup (Optional - for Caching)

**Install Redis**

**Ubuntu/Debian**
```bash
sudo apt install redis-server
sudo systemctl start redis
```

**macOS**
```bash
brew install redis
brew services start redis
```

**Configure in .env**
```env
REDIS_URL=redis://localhost:6379/0
ENABLE_CACHE=true
```

## API Keys Configuration

### Required API Keys

Edit your `.env` file and add the following API keys:

#### 1. NREL API (Required for Solar Data)

```bash
# Sign up at: https://developer.nrel.gov/signup/
NREL_API_KEY=your_nrel_api_key_here
```

#### 2. Weather APIs (Choose at least one)

**OpenWeatherMap**
```bash
# Sign up at: https://openweathermap.org/api
OPENWEATHER_API_KEY=your_openweather_api_key
```

**Visual Crossing**
```bash
# Sign up at: https://www.visualcrossing.com/
VISUAL_CROSSING_API_KEY=your_visual_crossing_api_key
```

**Solcast**
```bash
# Sign up at: https://solcast.com/
SOLCAST_API_KEY=your_solcast_api_key
```

#### 3. Mapping APIs (Optional)

**Mapbox**
```bash
# Sign up at: https://www.mapbox.com/
MAPBOX_API_KEY=your_mapbox_api_key
```

**Google Maps**
```bash
# Sign up at: https://developers.google.com/maps
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
```

### Testing API Keys

```bash
# Run the API key validator
python scripts/validate_api_keys.py
```

## Docker Installation

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+

### Quick Start with Docker

```bash
# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Copy and configure environment
cp .env.example .env
# Edit .env with your API keys

# Build and run
docker-compose up -d

# Access the application at http://localhost:8501
```

### Docker Commands

```bash
# Build the image
docker build -t solar-ppa-platform .

# Run container
docker run -p 8501:8501 --env-file .env solar-ppa-platform

# View logs
docker logs -f solar-ppa-platform

# Stop container
docker stop solar-ppa-platform

# Remove container
docker rm solar-ppa-platform
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

## Production Deployment

### Streamlit Cloud

See [docs/deployment/streamlit_cloud.md](docs/deployment/streamlit_cloud.md) for detailed instructions.

### AWS EC2

See [docs/deployment/aws.md](docs/deployment/aws.md) for detailed instructions.

### Google Cloud Run

See [docs/deployment/google_cloud.md](docs/deployment/google_cloud.md) for detailed instructions.

### Heroku

```bash
# Install Heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh

# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Set environment variables
heroku config:set NREL_API_KEY=your_key

# Deploy
git push heroku main

# Open app
heroku open
```

## Troubleshooting

### Common Issues

#### 1. Module Import Errors

```bash
# Ensure you're in the correct directory
cd solar-ppa-financial-platform

# Reinstall dependencies
pip install --upgrade --force-reinstall -r requirements.txt
```

#### 2. Streamlit Port Already in Use

```bash
# Use a different port
streamlit run src/app.py --server.port 8502
```

#### 3. Database Connection Errors

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify connection string in .env
# Test connection
psql -h localhost -U solar_ppa_user -d solar_ppa_db
```

#### 4. API Key Errors

```bash
# Verify API keys are set
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(os.getenv('NREL_API_KEY'))"

# Check API key validity
curl "https://developer.nrel.gov/api/solar/solar_resource/v1.json?api_key=YOUR_KEY&lat=40&lon=-105"
```

#### 5. GeoPandas/GDAL Installation Issues

**Ubuntu/Debian**
```bash
sudo apt-get install gdal-bin libgdal-dev
pip install gdal==$(gdal-config --version)
pip install geopandas
```

**macOS**
```bash
brew install gdal
pip install gdal==$(gdal-config --version)
pip install geopandas
```

**Windows**
```bash
# Use conda for easier installation
conda install geopandas
```

#### 6. Memory Issues with Large Datasets

```bash
# Increase memory limit for Node (if using npm)
export NODE_OPTIONS="--max-old-space-size=4096"

# Use pagination in Streamlit
# Modify config.toml:
[server]
maxUploadSize = 200
```

### Getting Help

If you encounter issues not listed here:

1. Check [GitHub Issues](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues)
2. Review [Troubleshooting Guide](docs/troubleshooting.md)
3. Check [FAQ](docs/faq.md)
4. Create a new issue with detailed information

## Upgrading

### Upgrading to Latest Version

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install --upgrade -r requirements.txt

# Run migrations (if applicable)
alembic upgrade head

# Restart application
streamlit run src/app.py
```

### Version-Specific Upgrade Notes

Check [CHANGELOG.md](CHANGELOG.md) for version-specific upgrade instructions.

## Verification

### Verify Installation

```bash
# Check Python version
python --version  # Should be 3.10+

# Check installed packages
pip list

# Run tests
pytest

# Start application
streamlit run src/app.py
```

### Health Check

Once the application is running, verify:

1. Application loads at http://localhost:8501
2. No errors in console
3. Can navigate through all pages
4. API connections work (test with sample location)
5. Database queries execute successfully

## Next Steps

After successful installation:

1. Read the [User Guide](USER_GUIDE.md)
2. Review [API Documentation](API_DOCUMENTATION.md)
3. Check [Architecture Guide](ARCHITECTURE.md)
4. Explore sample projects in `data/examples/`
5. Join the [Discussions](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/discussions)

## Support

- **Email**: support@example.com
- **GitHub Issues**: https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/issues
- **Documentation**: https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/docs

---

**Installation completed successfully?** Proceed to [USER_GUIDE.md](USER_GUIDE.md)
