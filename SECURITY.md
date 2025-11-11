# Security Policy

## Supported Versions

We release patches for security vulnerabilities in the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |
| < 0.1   | :x:                |

## Reporting a Vulnerability

We take the security of Solar PPA Financial Platform seriously. If you discover a security vulnerability, please follow these steps:

### 1. Do Not Create Public Issues

**Please do not report security vulnerabilities through public GitHub issues, discussions, or pull requests.**

### 2. Contact Us Privately

Send an email to **security@example.com** with the following information:

- **Type of vulnerability** (e.g., SQL injection, XSS, authentication bypass)
- **Full path** to the source file(s) related to the vulnerability
- **Location** of the affected source code (tag/branch/commit or direct URL)
- **Step-by-step instructions** to reproduce the issue
- **Proof-of-concept or exploit code** (if possible)
- **Impact** of the vulnerability and potential attack scenarios
- **Any potential mitigations** you've identified

### 3. Response Timeline

- **Acknowledgment**: Within 48 hours of report submission
- **Initial Assessment**: Within 5 business days
- **Status Updates**: At least every 7 days until resolved
- **Resolution**: Depends on severity and complexity

### 4. Disclosure Policy

- We request that you give us reasonable time to address the vulnerability before public disclosure
- We will work with you to understand and resolve the issue promptly
- Once fixed, we will:
  - Release a security patch
  - Publish a security advisory
  - Credit you (if desired) in the advisory

## Security Best Practices

### For Users

#### 1. Environment Variables

**Never commit `.env` files to version control.**

```bash
# Always use .env.example as a template
cp .env.example .env

# Add .env to .gitignore (already included)
echo ".env" >> .gitignore
```

**Secure API keys:**
```env
# Use strong, unique API keys
NREL_API_KEY=your_secure_api_key_here

# Rotate keys regularly
# Use key management services in production
```

#### 2. Database Security

**Use strong passwords:**
```env
# Bad
DB_PASSWORD=password123

# Good
DB_PASSWORD=k8$mP#9x2Qw@5nL!7vR&3zT
```

**Restrict database access:**
```sql
-- Only grant necessary permissions
GRANT SELECT, INSERT, UPDATE ON solar_ppa_db.* TO 'app_user'@'localhost';

-- Don't use root user for application
```

#### 3. Network Security

**Use HTTPS in production:**
```env
# Development
STREAMLIT_SERVER_HEADLESS=false

# Production
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_SSL_CERTFILE=/path/to/cert.pem
STREAMLIT_SERVER_SSL_KEYFILE=/path/to/key.pem
```

**Configure firewalls:**
```bash
# Allow only necessary ports
ufw allow 443/tcp  # HTTPS
ufw allow 22/tcp   # SSH (from specific IPs only)
ufw enable
```

#### 4. Dependency Management

**Keep dependencies updated:**
```bash
# Check for vulnerabilities
pip install safety
safety check

# Update dependencies
pip install --upgrade -r requirements.txt
```

**Use virtual environments:**
```bash
# Isolate project dependencies
python -m venv venv
source venv/bin/activate
```

#### 5. Authentication & Authorization

**Implement strong authentication:**
```python
# Use JWT tokens with expiration
from datetime import timedelta

ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Hash passwords with bcrypt
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```

**Implement role-based access control:**
```python
# Check user permissions
def require_admin(user: User):
    if not user.is_admin:
        raise PermissionDenied("Admin access required")
```

### For Developers

#### 1. Input Validation

**Always validate user input:**
```python
from pydantic import BaseModel, Field, validator

class ProjectInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    capacity_kw: float = Field(..., gt=0, le=10000)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

    @validator('name')
    def validate_name(cls, v):
        # Sanitize input
        if '<' in v or '>' in v:
            raise ValueError("Invalid characters in name")
        return v
```

#### 2. SQL Injection Prevention

**Use ORM or parameterized queries:**
```python
# Good - Using SQLAlchemy ORM
project = session.query(Project).filter_by(id=project_id).first()

# Good - Parameterized query
query = "SELECT * FROM projects WHERE id = ?"
cursor.execute(query, (project_id,))

# Bad - String interpolation (NEVER DO THIS)
query = f"SELECT * FROM projects WHERE id = {project_id}"
```

#### 3. XSS Prevention

**Escape output:**
```python
import html

# Escape HTML in user input
safe_output = html.escape(user_input)

# Streamlit automatically escapes output
st.write(user_input)  # Safe
```

#### 4. CSRF Protection

**Use CSRF tokens for forms:**
```python
from fastapi_csrf_protect import CsrfProtect

@app.post("/api/projects")
async def create_project(
    project: ProjectInput,
    csrf_protect: CsrfProtect = Depends()
):
    await csrf_protect.validate_csrf(request)
    # Process request
```

#### 5. API Security

**Implement rate limiting:**
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/api/production")
@limiter.limit("10/minute")
async def calculate_production():
    # API logic
    pass
```

**Validate API keys:**
```python
from fastapi import Security, HTTPException
from fastapi.security.api_key import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def get_api_key(api_key: str = Security(api_key_header)):
    if api_key not in valid_api_keys:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key
```

#### 6. Secure File Handling

**Validate file uploads:**
```python
import os
from pathlib import Path

ALLOWED_EXTENSIONS = {'.pdf', '.png', '.jpg', '.jpeg', '.xlsx'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB

def validate_file(file):
    # Check extension
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"File type {ext} not allowed")

    # Check size
    file.seek(0, os.SEEK_END)
    size = file.tell()
    if size > MAX_FILE_SIZE:
        raise ValueError("File too large")

    file.seek(0)
    return True
```

#### 7. Logging Security

**Don't log sensitive data:**
```python
from loguru import logger

# Good
logger.info("User login attempt", extra={"user_id": user.id})

# Bad - Don't log passwords or API keys
logger.info(f"Login with password: {password}")  # NEVER DO THIS
logger.info(f"API key: {api_key}")  # NEVER DO THIS
```

**Implement log rotation:**
```python
from loguru import logger

logger.add(
    "logs/app.log",
    rotation="100 MB",
    retention="30 days",
    compression="zip",
    enqueue=True
)
```

#### 8. Error Handling

**Don't expose sensitive information in errors:**
```python
from fastapi import HTTPException

# Good - Generic error message
try:
    result = database.query(sql)
except Exception as e:
    logger.error(f"Database error: {e}")
    raise HTTPException(status_code=500, detail="Internal server error")

# Bad - Exposing details
except Exception as e:
    raise HTTPException(status_code=500, detail=str(e))  # Don't do this
```

#### 9. Secrets Management

**Use environment variables:**
```python
import os
from dotenv import load_dotenv

load_dotenv()

# Get secrets from environment
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY not set")
```

**Use secrets management services in production:**
```python
# AWS Secrets Manager
import boto3
from botocore.exceptions import ClientError

def get_secret(secret_name):
    session = boto3.session.Session()
    client = session.client(service_name='secretsmanager')

    try:
        get_secret_value_response = client.get_secret_value(SecretId=secret_name)
        return get_secret_value_response['SecretString']
    except ClientError as e:
        raise e
```

#### 10. Dependency Security

**Pin dependency versions:**
```txt
# requirements.txt
streamlit==1.32.0  # Pinned version
pandas>=2.2.0,<3.0.0  # Range with upper bound
```

**Use security scanning:**
```bash
# Check for known vulnerabilities
pip install pip-audit
pip-audit

# Or use safety
pip install safety
safety check --file requirements.txt
```

### Docker Security

#### 1. Use Official Base Images

```dockerfile
# Use official Python image
FROM python:3.11-slim

# Don't use "latest" tag
# FROM python:latest  # Bad
```

#### 2. Run as Non-Root User

```dockerfile
# Create non-root user
RUN useradd -m -u 1000 appuser

# Switch to non-root user
USER appuser

# Run application
CMD ["streamlit", "run", "src/app.py"]
```

#### 3. Minimize Attack Surface

```dockerfile
# Use multi-stage builds
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt

FROM python:3.11-slim
COPY --from=builder /root/.local /root/.local
COPY src /app/src

# Only copy necessary files
# Don't copy .env, .git, tests, etc.
```

#### 4. Scan Images

```bash
# Scan with trivy
trivy image solar-ppa-platform:latest

# Scan with docker scout
docker scout cves solar-ppa-platform:latest
```

### Cloud Security (AWS)

#### 1. IAM Policies

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::solar-ppa-bucket/*"
    }
  ]
}
```

#### 2. Security Groups

```bash
# Restrict inbound traffic
aws ec2 authorize-security-group-ingress \
    --group-id sg-xxxxx \
    --protocol tcp \
    --port 443 \
    --cidr 0.0.0.0/0  # Only HTTPS

# Restrict SSH to specific IPs
aws ec2 authorize-security-group-ingress \
    --group-id sg-xxxxx \
    --protocol tcp \
    --port 22 \
    --cidr YOUR_IP/32
```

#### 3. Encryption

```bash
# Enable encryption at rest for RDS
aws rds modify-db-instance \
    --db-instance-identifier mydbinstance \
    --storage-encrypted \
    --apply-immediately

# Enable encryption for S3
aws s3api put-bucket-encryption \
    --bucket solar-ppa-bucket \
    --server-side-encryption-configuration '{
        "Rules": [{
            "ApplyServerSideEncryptionByDefault": {
                "SSEAlgorithm": "AES256"
            }
        }]
    }'
```

## Security Checklist

Before deploying to production:

### Application Security
- [ ] All dependencies updated to latest secure versions
- [ ] Security scanning completed (pip-audit, safety)
- [ ] Input validation implemented for all user inputs
- [ ] Output encoding/escaping implemented
- [ ] Authentication and authorization implemented
- [ ] Rate limiting configured
- [ ] CSRF protection enabled
- [ ] Security headers configured

### Data Security
- [ ] Database credentials secured (not hardcoded)
- [ ] Database encryption enabled
- [ ] API keys stored securely (secrets manager)
- [ ] Sensitive data not logged
- [ ] Data backups encrypted
- [ ] Personal data handling complies with regulations (GDPR, etc.)

### Network Security
- [ ] HTTPS/TLS enabled
- [ ] Strong TLS configuration (TLS 1.2+)
- [ ] Firewall configured (only necessary ports open)
- [ ] CORS properly configured
- [ ] DDoS protection enabled (CloudFlare, AWS Shield)

### Infrastructure Security
- [ ] Non-root user for application
- [ ] Docker images scanned for vulnerabilities
- [ ] IAM policies follow principle of least privilege
- [ ] Security groups properly configured
- [ ] Logs centralized and monitored
- [ ] Automated security updates enabled

### Monitoring
- [ ] Error tracking configured (Sentry)
- [ ] Log aggregation configured
- [ ] Security event monitoring enabled
- [ ] Alerts configured for suspicious activity
- [ ] Regular security audits scheduled

## Security Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)
- [Docker Security Best Practices](https://docs.docker.com/develop/security-best-practices/)
- [AWS Security Best Practices](https://aws.amazon.com/security/best-practices/)

## Security Contacts

- **Security Email**: security@example.com
- **PGP Key**: [Link to PGP public key]
- **Security Advisories**: [GitHub Security Advisories](https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform/security/advisories)

## Acknowledgments

We thank the security researchers and contributors who help keep Solar PPA Financial Platform secure. Responsible security researchers will be acknowledged in our security advisories (with permission).

---

**Last Updated**: 2025-01-15
**Version**: 1.0
