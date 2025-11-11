# Docker Deployment

Deploy the Solar PPA Financial Platform using Docker for consistent, reproducible deployments.

## Prerequisites

- Docker 20.10+ installed
- Docker Compose 2.0+ installed
- At least 4GB RAM available

## Quick Start

```bash
# Clone the repository
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Build and run
docker-compose up -d

# Access at http://localhost:8501
```

## Using Docker Only

### Build Image

```bash
docker build -t solar-ppa-platform:latest .
```

### Run Container

```bash
docker run -d \
  --name solar-ppa \
  -p 8501:8501 \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  solar-ppa-platform:latest
```

### View Logs

```bash
docker logs -f solar-ppa
```

### Stop Container

```bash
docker stop solar-ppa
docker rm solar-ppa
```

## Using Docker Compose

### Services

The `docker-compose.yml` file defines the following services:

- **app**: Streamlit application
- **db**: PostgreSQL database
- **redis**: Redis cache (optional)

### Start All Services

```bash
docker-compose up -d
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
```

### Stop Services

```bash
docker-compose down
```

### Rebuild After Code Changes

```bash
docker-compose up -d --build
```

## Production Deployment

### Use Docker Compose Override

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  app:
    restart: always
    environment:
      - ENVIRONMENT=production
      - DEBUG=false

  db:
    restart: always
    volumes:
      - postgres_data_prod:/var/lib/postgresql/data

volumes:
  postgres_data_prod:
```

Deploy:

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Enable HTTPS with Nginx

Add nginx service to `docker-compose.yml`:

```yaml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - app

  app:
    expose:
      - "8501"
```

## Health Checks

Add health checks to services:

```yaml
services:
  app:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

## Data Persistence

### Database Volume

```yaml
volumes:
  postgres_data:
    driver: local
```

### Upload Files

```yaml
services:
  app:
    volumes:
      - ./uploads:/app/uploads
```

## Environment Variables

Configure in `.env` file:

```env
# Application
APP_NAME=Solar PPA Platform
ENVIRONMENT=production

# Database
DATABASE_URL=postgresql://user:password@db:5432/solar_ppa_db

# Redis
REDIS_URL=redis://redis:6379/0

# API Keys
NREL_API_KEY=your_key_here
```

## Resource Limits

Limit container resources:

```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

## Monitoring

### View Container Stats

```bash
docker stats solar-ppa
```

### Export Metrics

Use Prometheus and Grafana:

```yaml
services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    depends_on:
      - prometheus
```

## Backup & Restore

### Backup Database

```bash
docker-compose exec db pg_dump -U postgres solar_ppa_db > backup.sql
```

### Restore Database

```bash
cat backup.sql | docker-compose exec -T db psql -U postgres solar_ppa_db
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs app

# Check container status
docker-compose ps

# Restart services
docker-compose restart app
```

### Port Already in Use

```bash
# Find process using port 8501
lsof -i :8501

# Kill process or use different port
```

### Out of Memory

```bash
# Increase memory limit
docker-compose up -d --scale app=1 --memory=8g
```

## Best Practices

1. **Use .dockerignore**: Exclude unnecessary files
2. **Multi-stage builds**: Reduce image size
3. **Non-root user**: Run container as non-root
4. **Health checks**: Monitor container health
5. **Logging**: Centralize logs
6. **Secrets**: Use Docker secrets or env files
7. **Updates**: Keep base images updated

## Security

### Scan Image for Vulnerabilities

```bash
# Using trivy
trivy image solar-ppa-platform:latest

# Using docker scout
docker scout cves solar-ppa-platform:latest
```

### Use Read-only Filesystem

```yaml
services:
  app:
    read_only: true
    tmpfs:
      - /tmp
      - /var/run
```

## Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Docker Security Best Practices](https://docs.docker.com/develop/security-best-practices/)

---

**Next**: [AWS Deployment](aws.md)
