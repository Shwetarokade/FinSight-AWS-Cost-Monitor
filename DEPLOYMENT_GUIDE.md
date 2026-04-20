# FinSight - Deployment Guide

Complete guide to deploy your AWS Cloud Cost Monitoring System to production.

---

## Table of Contents
1. [Quick Deploy Options](#quick-deploy-options)
2. [Vercel + Railway (Recommended)](#option-1-vercel--railway-recommended)
3. [AWS Deployment](#option-2-aws-deployment)
4. [Docker Deployment](#option-3-docker-deployment)
5. [Environment Variables](#environment-variables)
6. [Post-Deployment](#post-deployment)

---

## Quick Deploy Options

| Platform | Frontend | Backend | Database | Difficulty | Cost |
|----------|----------|---------|----------|------------|------|
| **Vercel + Railway** | Vercel | Railway | Railway PostgreSQL | ⭐ Easy | Free tier |
| **AWS** | S3 + CloudFront | EC2/ECS | RDS | ⭐⭐⭐ Advanced | ~$20/month |
| **Docker** | Nginx | Docker | PostgreSQL | ⭐⭐ Medium | VPS cost |
| **Render** | Render | Render | Render PostgreSQL | ⭐ Easy | Free tier |

---

## Option 1: Vercel + Railway (Recommended) ⭐

**Best for:** Quick deployment, free tier, automatic scaling

### Step 1: Deploy Backend to Railway

1. **Sign up at [Railway.app](https://railway.app)**

2. **Create New Project**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Connect your GitHub account
   - Select your repository

3. **Configure Backend Service**
   ```bash
   # Railway will auto-detect Python
   # Add these settings in Railway dashboard:
   
   Root Directory: backend
   Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

4. **Add PostgreSQL Database**
   - In Railway project, click "New"
   - Select "Database" → "PostgreSQL"
   - Railway will auto-create and link it

5. **Set Environment Variables** (in Railway dashboard)
   ```env
   # AWS Credentials
   AWS_ACCESS_KEY_ID=your_key
   AWS_SECRET_ACCESS_KEY=your_secret
   AWS_REGION=us-east-1
   
   # Database (auto-provided by Railway)
   DATABASE_URL=${{Postgres.DATABASE_URL}}
   
   # Email
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASS=your-app-password
   
   # Google OAuth
   GOOGLE_CLIENT_ID=your_client_id
   GOOGLE_CLIENT_SECRET=your_client_secret
   
   # JWT
   JWT_SECRET_KEY=your-random-secret-key-here
   
   # Frontend URL (will update after Vercel deployment)
   FRONTEND_URL=https://your-app.vercel.app
   ```

6. **Deploy**
   - Railway will automatically deploy
   - Get your backend URL: `https://your-app.up.railway.app`

### Step 2: Deploy Frontend to Vercel

1. **Sign up at [Vercel.com](https://vercel.com)**

2. **Import Project**
   - Click "Add New" → "Project"
   - Import from GitHub
   - Select your repository

3. **Configure Build Settings**
   ```
   Framework Preset: Vite
   Root Directory: frontend
   Build Command: npm run build
   Output Directory: dist
   Install Command: npm install
   ```

4. **Set Environment Variables**
   ```env
   VITE_API_URL=https://your-backend.up.railway.app
   ```

5. **Deploy**
   - Click "Deploy"
   - Get your frontend URL: `https://your-app.vercel.app`

6. **Update Backend FRONTEND_URL**
   - Go back to Railway
   - Update `FRONTEND_URL` to your Vercel URL
   - Redeploy backend

### Step 3: Update Google OAuth (if using)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Update Authorized redirect URIs:
   ```
   https://your-backend.up.railway.app/auth/google/callback
   ```
3. Update Authorized JavaScript origins:
   ```
   https://your-app.vercel.app
   ```

---

## Option 2: AWS Deployment

**Best for:** Enterprise, full control, AWS integration

### Architecture
```
CloudFront → S3 (Frontend)
    ↓
ALB → ECS/EC2 (Backend)
    ↓
RDS PostgreSQL (Database)
```

### Step 1: Deploy Database (RDS)

```bash
# Create RDS PostgreSQL instance
aws rds create-db-instance \
  --db-instance-identifier finsight-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username finsight \
  --master-user-password YourSecurePassword123! \
  --allocated-storage 20 \
  --vpc-security-group-ids sg-xxxxx \
  --publicly-accessible
```

### Step 2: Deploy Backend (ECS Fargate)

1. **Create Dockerfile** (already exists in backend/)
   ```dockerfile
   FROM python:3.10-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   EXPOSE 8000
   
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Build and Push to ECR**
   ```bash
   # Create ECR repository
   aws ecr create-repository --repository-name finsight-backend
   
   # Build image
   cd backend
   docker build -t finsight-backend .
   
   # Tag and push
   docker tag finsight-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/finsight-backend:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/finsight-backend:latest
   ```

3. **Create ECS Task Definition**
   ```json
   {
     "family": "finsight-backend",
     "networkMode": "awsvpc",
     "requiresCompatibilities": ["FARGATE"],
     "cpu": "256",
     "memory": "512",
     "containerDefinitions": [{
       "name": "backend",
       "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/finsight-backend:latest",
       "portMappings": [{"containerPort": 8000}],
       "environment": [
         {"name": "DATABASE_URL", "value": "postgresql://..."},
         {"name": "AWS_ACCESS_KEY_ID", "value": "..."},
         {"name": "AWS_SECRET_ACCESS_KEY", "value": "..."}
       ]
     }]
   }
   ```

4. **Create ECS Service with ALB**

### Step 3: Deploy Frontend (S3 + CloudFront)

```bash
# Build frontend
cd frontend
npm run build

# Create S3 bucket
aws s3 mb s3://finsight-frontend

# Upload build
aws s3 sync dist/ s3://finsight-frontend --acl public-read

# Create CloudFront distribution
aws cloudfront create-distribution \
  --origin-domain-name finsight-frontend.s3.amazonaws.com \
  --default-root-object index.html
```

---

## Option 3: Docker Deployment (VPS)

**Best for:** Self-hosting, full control, any VPS provider

### Step 1: Create docker-compose.yml

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: finsight
      POSTGRES_PASSWORD: finsight123
      POSTGRES_DB: finsight
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://finsight:finsight123@postgres:5432/finsight
      AWS_ACCESS_KEY_ID: ${AWS_ACCESS_KEY_ID}
      AWS_SECRET_ACCESS_KEY: ${AWS_SECRET_ACCESS_KEY}
      EMAIL_USER: ${EMAIL_USER}
      EMAIL_PASS: ${EMAIL_PASS}
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    environment:
      VITE_API_URL: http://your-domain.com:8000
    depends_on:
      - backend

volumes:
  postgres_data:
```

### Step 2: Deploy to VPS

```bash
# SSH into your VPS
ssh user@your-server.com

# Clone repository
git clone https://github.com/your-username/finsight.git
cd finsight

# Create .env file
nano .env
# Add your environment variables

# Start services
docker-compose up -d

# Check logs
docker-compose logs -f
```

### Step 3: Setup Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Environment Variables

### Backend (.env)

```env
# AWS Credentials
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1

# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Email (Gmail)
EMAIL_USER=your-email@gmail.com
EMAIL_PASS=your-app-password

# Google OAuth
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...

# JWT
JWT_SECRET_KEY=generate-random-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Frontend URL
FRONTEND_URL=https://your-frontend-url.com
```

### Frontend (.env)

```env
VITE_API_URL=https://your-backend-url.com
```

---

## Post-Deployment Checklist

### 1. Database Migration
```bash
# SSH into backend or use Railway CLI
python init_db.py
```

### 2. Test Endpoints
```bash
# Health check
curl https://your-backend-url.com/

# Test registration
curl -X POST https://your-backend-url.com/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","email":"test@example.com","password":"Test123!","organization":"Test"}'
```

### 3. Setup Custom Domain (Optional)

**Vercel:**
- Go to Project Settings → Domains
- Add your custom domain
- Update DNS records

**Railway:**
- Go to Settings → Domains
- Add custom domain
- Update DNS records

### 4. Enable HTTPS
- Vercel/Railway: Automatic
- AWS: Use ACM certificate with CloudFront/ALB
- VPS: Use Let's Encrypt with Certbot

### 5. Setup Monitoring

**Sentry (Error Tracking):**
```bash
pip install sentry-sdk
```

```python
# In main.py
import sentry_sdk
sentry_sdk.init(dsn="your-sentry-dsn")
```

**Uptime Monitoring:**
- UptimeRobot (free)
- Pingdom
- StatusCake

### 6. Backup Strategy

**Database Backups:**
```bash
# PostgreSQL backup
pg_dump $DATABASE_URL > backup.sql

# Automated backups (cron)
0 2 * * * pg_dump $DATABASE_URL > /backups/finsight-$(date +\%Y\%m\%d).sql
```

---

## Troubleshooting

### CORS Errors
- Update `allow_origins` in `main.py` with your frontend URL
- Ensure FRONTEND_URL environment variable is set correctly

### Database Connection Errors
- Check DATABASE_URL format
- Verify database is accessible from backend
- Check firewall rules

### Email Not Sending
- Verify EMAIL_USER and EMAIL_PASS
- Enable "Less secure app access" or use App Password for Gmail
- Check spam folder

### AWS Cost Explorer Errors
- Verify AWS credentials have correct permissions
- Enable Cost Explorer in AWS Console
- Wait 24 hours after enabling

---

## Cost Estimates

### Free Tier (Vercel + Railway)
- Frontend: Free (Vercel)
- Backend: Free tier (Railway)
- Database: Free tier (Railway)
- **Total: $0/month** (with limits)

### AWS
- EC2 t3.micro: $8/month
- RDS t3.micro: $15/month
- S3 + CloudFront: $2/month
- **Total: ~$25/month**

### VPS (DigitalOcean/Linode)
- Droplet (2GB RAM): $12/month
- **Total: $12/month**

---

## Security Checklist

- [ ] Change all default passwords
- [ ] Use strong JWT_SECRET_KEY
- [ ] Enable HTTPS
- [ ] Set up firewall rules
- [ ] Use environment variables (never commit secrets)
- [ ] Enable database encryption
- [ ] Set up rate limiting
- [ ] Regular security updates
- [ ] Monitor logs for suspicious activity

---

## Support & Resources

- **Railway Docs:** https://docs.railway.app
- **Vercel Docs:** https://vercel.com/docs
- **AWS Docs:** https://docs.aws.amazon.com
- **Docker Docs:** https://docs.docker.com

---

## Quick Start Commands

### Railway + Vercel (Easiest)
```bash
# 1. Push to GitHub
git push origin main

# 2. Import to Railway (backend)
# 3. Import to Vercel (frontend)
# Done!
```

### Docker (Self-hosted)
```bash
docker-compose up -d
```

### AWS (Advanced)
```bash
# See detailed AWS section above
```

---

**Congratulations!** Your FinSight app is now deployed! 🎉

For issues or questions, check the troubleshooting section or create an issue on GitHub.
