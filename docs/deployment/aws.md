# AWS Deployment

Deploy the Solar PPA Financial Platform on AWS using EC2, ECS, or Elastic Beanstalk.

## Deployment Options

| Option | Best For | Complexity | Cost |
|--------|----------|------------|------|
| EC2 | Full control | Medium | $$ |
| ECS Fargate | Containers, auto-scaling | Medium | $$$ |
| Elastic Beanstalk | Quick deployment | Low | $$ |
| EKS | Large scale, Kubernetes | High | $$$$ |

## Option 1: AWS EC2

### Step 1: Launch EC2 Instance

```bash
# Create security group
aws ec2 create-security-group \
    --group-name solar-ppa-sg \
    --description "Solar PPA Platform security group"

# Allow HTTP/HTTPS
aws ec2 authorize-security-group-ingress \
    --group-name solar-ppa-sg \
    --protocol tcp \
    --port 80 \
    --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress \
    --group-name solar-ppa-sg \
    --protocol tcp \
    --port 443 \
    --cidr 0.0.0.0/0

# Launch instance
aws ec2 run-instances \
    --image-id ami-0c55b159cbfafe1f0 \
    --count 1 \
    --instance-type t3.medium \
    --key-name your-key-pair \
    --security-groups solar-ppa-sg \
    --user-data file://user-data.sh
```

### Step 2: Create user-data.sh

```bash
#!/bin/bash
# Update system
apt-get update
apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Clone repository
cd /home/ubuntu
git clone https://github.com/ganeshgowri-ASA/solar-ppa-financial-platform.git
cd solar-ppa-financial-platform

# Setup environment
cp .env.example .env
# Edit .env with AWS Secrets Manager

# Run application
docker-compose up -d
```

### Step 3: Configure DNS

```bash
# Get instance public IP
INSTANCE_IP=$(aws ec2 describe-instances \
    --instance-ids i-xxxx \
    --query 'Reservations[0].Instances[0].PublicIpAddress' \
    --output text)

# Create Route53 record
aws route53 change-resource-record-sets \
    --hosted-zone-id Z123456 \
    --change-batch file://dns-record.json
```

`dns-record.json`:
```json
{
  "Changes": [{
    "Action": "CREATE",
    "ResourceRecordSet": {
      "Name": "solarppa.yourdomain.com",
      "Type": "A",
      "TTL": 300,
      "ResourceRecords": [{"Value": "INSTANCE_IP"}]
    }
  }]
}
```

## Option 2: AWS ECS Fargate

### Step 1: Create ECR Repository

```bash
# Create repository
aws ecr create-repository --repository-name solar-ppa-platform

# Login to ECR
aws ecr get-login-password --region us-east-1 | \
    docker login --username AWS --password-stdin \
    123456789.dkr.ecr.us-east-1.amazonaws.com

# Build and push image
docker build -t solar-ppa-platform .
docker tag solar-ppa-platform:latest \
    123456789.dkr.ecr.us-east-1.amazonaws.com/solar-ppa-platform:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/solar-ppa-platform:latest
```

### Step 2: Create Task Definition

`task-definition.json`:
```json
{
  "family": "solar-ppa-platform",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [{
    "name": "app",
    "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/solar-ppa-platform:latest",
    "portMappings": [{
      "containerPort": 8501,
      "protocol": "tcp"
    }],
    "environment": [
      {"name": "ENVIRONMENT", "value": "production"}
    ],
    "secrets": [
      {
        "name": "NREL_API_KEY",
        "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:solar-ppa/api-keys:NREL_API_KEY::"
      }
    ],
    "logConfiguration": {
      "logDriver": "awslogs",
      "options": {
        "awslogs-group": "/ecs/solar-ppa-platform",
        "awslogs-region": "us-east-1",
        "awslogs-stream-prefix": "ecs"
      }
    }
  }]
}
```

Register task:
```bash
aws ecs register-task-definition --cli-input-json file://task-definition.json
```

### Step 3: Create ECS Service

```bash
aws ecs create-service \
    --cluster solar-ppa-cluster \
    --service-name solar-ppa-service \
    --task-definition solar-ppa-platform \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
    --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:123456789:targetgroup/solar-ppa-tg/xxx,containerName=app,containerPort=8501"
```

### Step 4: Setup Application Load Balancer

```bash
# Create ALB
aws elbv2 create-load-balancer \
    --name solar-ppa-alb \
    --subnets subnet-xxx subnet-yyy \
    --security-groups sg-xxx

# Create target group
aws elbv2 create-target-group \
    --name solar-ppa-tg \
    --protocol HTTP \
    --port 8501 \
    --vpc-id vpc-xxx \
    --target-type ip \
    --health-check-path /_stcore/health

# Create listener
aws elbv2 create-listener \
    --load-balancer-arn arn:aws:elasticloadbalancing:... \
    --protocol HTTPS \
    --port 443 \
    --certificates CertificateArn=arn:aws:acm:... \
    --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:...
```

## Option 3: Elastic Beanstalk

### Step 1: Initialize EB CLI

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p docker solar-ppa-platform --region us-east-1

# Create environment
eb create solar-ppa-env \
    --instance-type t3.medium \
    --database \
    --database.engine postgres \
    --database.version 13.7
```

### Step 2: Configure EB

`.ebextensions/01_packages.config`:
```yaml
packages:
  yum:
    postgresql-devel: []
    git: []

option_settings:
  aws:elasticbeanstalk:application:environment:
    PYTHONPATH: "/var/app/current:$PYTHONPATH"
  aws:elasticbeanstalk:container:python:
    WSGIPath: "application.py"
```

### Step 3: Deploy

```bash
# Deploy
eb deploy

# Open in browser
eb open

# View logs
eb logs

# SSH into instance
eb ssh
```

## Database Setup (RDS)

### Create PostgreSQL RDS Instance

```bash
aws rds create-db-instance \
    --db-instance-identifier solar-ppa-db \
    --db-instance-class db.t3.medium \
    --engine postgres \
    --engine-version 13.7 \
    --master-username admin \
    --master-user-password YourSecurePassword \
    --allocated-storage 20 \
    --vpc-security-group-ids sg-xxx \
    --db-subnet-group-name solar-ppa-subnet-group \
    --backup-retention-period 7 \
    --storage-encrypted \
    --publicly-accessible false
```

## Secrets Management

### Store Secrets in AWS Secrets Manager

```bash
aws secretsmanager create-secret \
    --name solar-ppa/api-keys \
    --description "API keys for Solar PPA Platform" \
    --secret-string '{
        "NREL_API_KEY":"your_key",
        "OPENWEATHER_API_KEY":"your_key",
        "DATABASE_URL":"postgresql://..."
    }'
```

### Retrieve Secrets in Application

```python
import boto3
import json
from botocore.exceptions import ClientError

def get_secret(secret_name):
    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name='us-east-1'
    )

    try:
        response = client.get_secret_value(SecretId=secret_name)
        return json.loads(response['SecretString'])
    except ClientError as e:
        raise e

secrets = get_secret('solar-ppa/api-keys')
NREL_API_KEY = secrets['NREL_API_KEY']
```

## S3 for File Storage

### Create S3 Bucket

```bash
aws s3 mb s3://solar-ppa-uploads

# Enable versioning
aws s3api put-bucket-versioning \
    --bucket solar-ppa-uploads \
    --versioning-configuration Status=Enabled

# Enable encryption
aws s3api put-bucket-encryption \
    --bucket solar-ppa-uploads \
    --server-side-encryption-configuration '{
        "Rules": [{
            "ApplyServerSideEncryptionByDefault": {
                "SSEAlgorithm": "AES256"
            }
        }]
    }'
```

### Use S3 in Application

```python
import boto3

s3 = boto3.client('s3')

# Upload file
s3.upload_file('local_file.pdf', 'solar-ppa-uploads', 'file.pdf')

# Download file
s3.download_file('solar-ppa-uploads', 'file.pdf', 'local_file.pdf')
```

## CloudWatch Logging

### Create Log Group

```bash
aws logs create-log-group --log-group-name /aws/ecs/solar-ppa-platform
```

### View Logs

```bash
aws logs tail /aws/ecs/solar-ppa-platform --follow
```

## Auto Scaling

### ECS Service Auto Scaling

```bash
# Register scalable target
aws application-autoscaling register-scalable-target \
    --service-namespace ecs \
    --scalable-dimension ecs:service:DesiredCount \
    --resource-id service/solar-ppa-cluster/solar-ppa-service \
    --min-capacity 2 \
    --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
    --service-namespace ecs \
    --scalable-dimension ecs:service:DesiredCount \
    --resource-id service/solar-ppa-cluster/solar-ppa-service \
    --policy-name cpu-scaling \
    --policy-type TargetTrackingScaling \
    --target-tracking-scaling-policy-configuration file://scaling-policy.json
```

`scaling-policy.json`:
```json
{
  "TargetValue": 70.0,
  "PredefinedMetricSpecification": {
    "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
  },
  "ScaleInCooldown": 60,
  "ScaleOutCooldown": 60
}
```

## SSL/TLS Certificate

### Request Certificate (ACM)

```bash
aws acm request-certificate \
    --domain-name solarppa.yourdomain.com \
    --validation-method DNS
```

### Validate Certificate

Follow the DNS validation instructions in AWS Console or CLI.

## Monitoring & Alerts

### CloudWatch Alarms

```bash
# CPU utilization alarm
aws cloudwatch put-metric-alarm \
    --alarm-name solar-ppa-high-cpu \
    --alarm-description "Alert when CPU exceeds 80%" \
    --metric-name CPUUtilization \
    --namespace AWS/ECS \
    --statistic Average \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 2
```

## Cost Optimization

1. **Use Spot Instances** for non-production environments
2. **Right-size instances** based on monitoring
3. **Use Auto Scaling** to scale down during low usage
4. **S3 Lifecycle policies** to move old data to Glacier
5. **Reserved Instances** for predictable workloads

## Infrastructure as Code (Terraform)

Example Terraform configuration:

```hcl
provider "aws" {
  region = "us-east-1"
}

resource "aws_ecs_cluster" "main" {
  name = "solar-ppa-cluster"
}

resource "aws_ecs_task_definition" "app" {
  family = "solar-ppa-platform"
  # ... (see task definition above)
}

resource "aws_ecs_service" "main" {
  name            = "solar-ppa-service"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count   = 2
  # ... (see service configuration above)
}
```

## Troubleshooting

### Check ECS Service Status

```bash
aws ecs describe-services \
    --cluster solar-ppa-cluster \
    --services solar-ppa-service
```

### View Container Logs

```bash
aws logs tail /aws/ecs/solar-ppa-platform --follow
```

### SSH into EC2 Instance

```bash
ssh -i your-key.pem ubuntu@ec2-xx-xx-xx-xx.compute-1.amazonaws.com
```

## Resources

- [AWS ECS Documentation](https://docs.aws.amazon.com/ecs/)
- [AWS Elastic Beanstalk Documentation](https://docs.aws.amazon.com/elasticbeanstalk/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)

---

**Next**: [Monitoring & Logging](monitoring.md)
