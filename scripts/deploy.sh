#!/bin/bash
# Solar PPA Financial Platform - Deployment Script
# This script handles deployment to various platforms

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
echo "  Solar PPA Platform - Deployment"
echo "========================================="
echo ""

# Parse arguments
DEPLOYMENT_TYPE=${1:-"docker"}
ENVIRONMENT=${2:-"production"}

print_info "Deployment type: $DEPLOYMENT_TYPE"
print_info "Environment: $ENVIRONMENT"
echo ""

# Validate environment file
if [ ! -f ".env" ]; then
    print_error ".env file not found"
    print_info "Please create .env file from .env.example"
    exit 1
fi

# Function: Docker deployment
deploy_docker() {
    print_info "Deploying with Docker..."

    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker not found. Please install Docker"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose not found. Please install Docker Compose"
        exit 1
    fi

    # Build and start containers
    print_info "Building Docker images..."
    docker-compose build --no-cache

    print_info "Starting containers..."
    docker-compose up -d

    print_info "Waiting for services to be healthy..."
    sleep 10

    # Check container status
    if docker-compose ps | grep -q "Up"; then
        print_success "Containers started successfully"

        # Show running containers
        echo ""
        docker-compose ps

        echo ""
        print_success "Deployment complete!"
        print_info "Application available at: http://localhost:8501"
    else
        print_error "Some containers failed to start"
        docker-compose logs
        exit 1
    fi
}

# Function: AWS EC2 deployment
deploy_aws_ec2() {
    print_info "Deploying to AWS EC2..."

    # Check AWS CLI
    if ! command -v aws &> /dev/null; then
        print_error "AWS CLI not found. Please install AWS CLI"
        exit 1
    fi

    # Check SSH key
    if [ ! -f "$AWS_KEY_PATH" ]; then
        print_error "SSH key not found at $AWS_KEY_PATH"
        exit 1
    fi

    print_info "Connecting to EC2 instance: $EC2_INSTANCE"

    # Copy files to EC2
    print_info "Copying files to EC2..."
    scp -i "$AWS_KEY_PATH" -r ./* "$EC2_USER@$EC2_HOST:/home/$EC2_USER/solar-ppa-platform/"

    # Execute deployment commands on EC2
    print_info "Executing deployment commands..."
    ssh -i "$AWS_KEY_PATH" "$EC2_USER@$EC2_HOST" << 'EOF'
cd /home/ubuntu/solar-ppa-platform
docker-compose down
docker-compose build
docker-compose up -d
EOF

    print_success "Deployed to AWS EC2"
    print_info "Application available at: http://$EC2_HOST:8501"
}

# Function: Streamlit Cloud deployment
deploy_streamlit_cloud() {
    print_info "Preparing for Streamlit Cloud deployment..."

    # Check git
    if ! command -v git &> /dev/null; then
        print_error "Git not found. Please install Git"
        exit 1
    fi

    # Check for uncommitted changes
    if [ -n "$(git status --porcelain)" ]; then
        print_warning "You have uncommitted changes"
        read -p "Commit changes now? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            git add .
            read -p "Enter commit message: " commit_msg
            git commit -m "$commit_msg"
        else
            print_warning "Deployment may not include latest changes"
        fi
    fi

    # Push to GitHub
    print_info "Pushing to GitHub..."
    git push origin main

    print_success "Code pushed to GitHub"
    echo ""
    print_info "Next steps:"
    echo "  1. Go to https://share.streamlit.io"
    echo "  2. Click 'New app'"
    echo "  3. Select your repository"
    echo "  4. Set main file path: src/app.py"
    echo "  5. Configure secrets in Streamlit Cloud"
    echo "  6. Click 'Deploy'"
}

# Function: Heroku deployment
deploy_heroku() {
    print_info "Deploying to Heroku..."

    # Check Heroku CLI
    if ! command -v heroku &> /dev/null; then
        print_error "Heroku CLI not found. Please install Heroku CLI"
        exit 1
    fi

    # Login to Heroku
    print_info "Checking Heroku login..."
    heroku auth:whoami || heroku login

    # Create Heroku app (if not exists)
    if [ -z "$HEROKU_APP_NAME" ]; then
        read -p "Enter Heroku app name: " HEROKU_APP_NAME
    fi

    # Check if app exists
    if ! heroku apps:info --app "$HEROKU_APP_NAME" &> /dev/null; then
        print_info "Creating Heroku app..."
        heroku create "$HEROKU_APP_NAME"
        print_success "Heroku app created"
    else
        print_info "Using existing Heroku app: $HEROKU_APP_NAME"
    fi

    # Set environment variables
    print_info "Setting environment variables..."
    while IFS='=' read -r key value; do
        if [[ ! $key =~ ^#.* ]] && [ -n "$key" ]; then
            heroku config:set "$key=$value" --app "$HEROKU_APP_NAME"
        fi
    done < .env

    # Deploy
    print_info "Deploying to Heroku..."
    git push heroku main

    print_success "Deployed to Heroku"
    print_info "Application available at: https://$HEROKU_APP_NAME.herokuapp.com"
}

# Function: Health check
health_check() {
    local url=$1
    local max_attempts=30
    local attempt=1

    print_info "Performing health check..."

    while [ $attempt -le $max_attempts ]; do
        if curl -f -s "$url/_stcore/health" > /dev/null 2>&1; then
            print_success "Health check passed"
            return 0
        fi

        echo -n "."
        sleep 2
        ((attempt++))
    done

    echo ""
    print_error "Health check failed after $max_attempts attempts"
    return 1
}

# Main deployment logic
case $DEPLOYMENT_TYPE in
    docker)
        deploy_docker
        health_check "http://localhost:8501"
        ;;

    aws-ec2)
        # Load AWS configuration
        if [ -f ".aws-config" ]; then
            source .aws-config
        else
            print_error ".aws-config file not found"
            print_info "Create .aws-config with AWS_KEY_PATH, EC2_USER, EC2_HOST"
            exit 1
        fi
        deploy_aws_ec2
        ;;

    streamlit-cloud)
        deploy_streamlit_cloud
        ;;

    heroku)
        deploy_heroku
        ;;

    *)
        print_error "Unknown deployment type: $DEPLOYMENT_TYPE"
        echo ""
        echo "Usage: $0 [deployment-type] [environment]"
        echo ""
        echo "Deployment types:"
        echo "  docker          - Deploy using Docker Compose (default)"
        echo "  aws-ec2         - Deploy to AWS EC2"
        echo "  streamlit-cloud - Deploy to Streamlit Cloud"
        echo "  heroku          - Deploy to Heroku"
        echo ""
        echo "Environments:"
        echo "  development     - Development environment"
        echo "  staging         - Staging environment"
        echo "  production      - Production environment (default)"
        exit 1
        ;;
esac

echo ""
print_success "Deployment completed successfully!"
echo ""
