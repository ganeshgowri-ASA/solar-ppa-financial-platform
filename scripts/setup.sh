#!/bin/bash
# Solar PPA Financial Platform - Setup Script
# This script sets up the development or production environment

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
print_info() {
    echo -e "${BLUE}ℹ ${1}${NC}"
}

print_success() {
    echo -e "${GREEN}✓ ${1}${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ ${1}${NC}"
}

print_error() {
    echo -e "${RED}✗ ${1}${NC}"
}

# Banner
echo "========================================="
echo "  Solar PPA Financial Platform Setup"
echo "========================================="
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    print_warning "This script should not be run as root"
    echo "Please run as a regular user"
    exit 1
fi

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
    print_info "Detected OS: Linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
    print_info "Detected OS: macOS"
else
    OS="unknown"
    print_warning "Unknown OS: $OSTYPE"
fi

# Check Python version
print_info "Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    REQUIRED_VERSION="3.10"

    if (( $(echo "$PYTHON_VERSION >= $REQUIRED_VERSION" | bc -l) )); then
        print_success "Python $PYTHON_VERSION found (required: $REQUIRED_VERSION+)"
    else
        print_error "Python $PYTHON_VERSION found, but $REQUIRED_VERSION+ is required"
        exit 1
    fi
else
    print_error "Python 3 not found. Please install Python 3.10 or higher"
    exit 1
fi

# Check for pip
print_info "Checking for pip..."
if command -v pip3 &> /dev/null; then
    print_success "pip found"
else
    print_error "pip not found. Please install pip"
    exit 1
fi

# Create virtual environment
print_info "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Upgrade pip
print_info "Upgrading pip..."
pip install --quiet --upgrade pip
print_success "pip upgraded"

# Install dependencies
print_info "Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip install --quiet -r requirements.txt
    print_success "Python dependencies installed"
else
    print_error "requirements.txt not found"
    exit 1
fi

# Install development dependencies (optional)
read -p "Install development dependencies? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Installing development dependencies..."
    pip install --quiet -e ".[dev,docs]"
    print_success "Development dependencies installed"

    # Setup pre-commit hooks
    read -p "Setup pre-commit hooks? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Setting up pre-commit hooks..."
        pip install --quiet pre-commit
        pre-commit install
        print_success "Pre-commit hooks installed"
    fi
fi

# Setup environment variables
print_info "Setting up environment variables..."
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_success ".env file created from .env.example"
        print_warning "Please edit .env file with your configuration"
    else
        print_error ".env.example not found"
    fi
else
    print_warning ".env file already exists"
fi

# Create necessary directories
print_info "Creating necessary directories..."
mkdir -p data logs uploads
print_success "Directories created"

# Database setup
read -p "Setup database? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    print_info "Database setup..."

    read -p "Use Docker for PostgreSQL? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Check for Docker
        if command -v docker &> /dev/null; then
            print_info "Starting PostgreSQL with Docker..."
            docker-compose up -d db
            print_success "PostgreSQL started"
        else
            print_error "Docker not found. Please install Docker"
        fi
    else
        print_info "Using SQLite for development (default)"
        print_info "For production, configure PostgreSQL in .env file"
    fi
fi

# Test installation
print_info "Testing installation..."
python3 -c "import streamlit; import pandas; import numpy; import pvlib" 2>/dev/null
if [ $? -eq 0 ]; then
    print_success "All core packages imported successfully"
else
    print_error "Some packages failed to import"
fi

# Summary
echo ""
echo "========================================="
echo "  Setup Complete!"
echo "========================================="
echo ""
print_success "Environment is ready"
echo ""
echo "Next steps:"
echo "  1. Edit .env file with your API keys and configuration"
echo "  2. Run 'source venv/bin/activate' to activate virtual environment"
echo "  3. Run 'streamlit run src/app.py' to start the application"
echo "  4. Visit http://localhost:8501 in your browser"
echo ""
print_info "For more information, see INSTALLATION.md"
echo ""
