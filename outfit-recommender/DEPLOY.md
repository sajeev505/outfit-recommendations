# Deployment Guide

Complete guide for deploying the Outfit Recommender system locally and to cloud platforms.

---

## Table of Contents

1. [Local Deployment with Docker](#local-deployment-with-docker)
2. [Cloud Deployment Options](#cloud-deployment-options)
   - [Railway](#railway)
   - [Render](#render)
   - [Vercel + Render](#vercel--render)
3. [Environment Setup](#environment-setup)
4. [Troubleshooting](#troubleshooting)

---

## Local Deployment with Docker

### Prerequisites

- **Docker Desktop** 4.0+ ([Download](https://www.docker.com/products/docker-desktop/))
- **Docker Compose** v2.0+ (included with Docker Desktop)
- **Git** for cloning the repository

### Quick Start (Production Mode)

```bash
# 1. Clone the repository
git clone <repository-url>
cd outfit-recommender

# 2. Copy environment file
cp .env.example .env

# 3. Build and start all services
docker-compose up --build -d

# 4. Check status
docker-compose ps

# 5. View logs
docker-compose logs -f
```

**Access the application:**
- Frontend: http://localhost:80
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Redis Commander: http://localhost:8081 (run with `--profile tools`)

### Development Mode

Development mode enables hot-reload for both frontend and backend:

```bash
# Start development services
docker-compose --profile dev up --build

# Access:
# - Frontend (Vite): http://localhost:5173
# - Backend (FastAPI): http://localhost:8000
```

### Useful Commands

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v

# Rebuild specific service
docker-compose build backend
docker-compose build frontend

# View logs for specific service
docker-compose logs -f backend
docker-compose logs -f frontend

# Execute command in container
docker-compose exec backend bash
docker-compose exec redis redis-cli

# Start with Redis UI
docker-compose --profile tools up -d

# Check Redis connection
docker-compose exec redis redis-cli ping
```

### Health Checks

```bash
# Check backend health
curl http://localhost:8000/api/v1/health

# Check frontend
curl http://localhost:80/health

# Check Redis
docker-compose exec redis redis-cli ping
```

---

## Cloud Deployment Options

### Railway

[Railway](https://railway.app/) offers simple deployment with automatic builds from GitHub.

#### Step 1: Prepare Repository

Ensure your repository has:
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `docker-compose.yml`

#### Step 2: Create Railway Project

1. Go to [railway.app](https://railway.app/) and sign in with GitHub
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Select your repository

#### Step 3: Configure Services

Create three services:

**Redis:**
1. Click **"Add New Service"** → **"Database"** → **"Redis"**
2. Railway automatically configures the connection

**Backend:**
1. Click **"Add New Service"** → **"GitHub Repo"**
2. Configure:
   - **Root Directory:** `backend`
   - **Build Command:** (auto-detected from Dockerfile)
3. Add environment variables:
   ```
   PORT=8000
   REDIS_HOST=${{Redis.REDIS_HOST}}
   REDIS_PORT=${{Redis.REDIS_PORT}}
   AI_PROVIDER=template
   ```
4. Add custom domain or use Railway's generated URL

**Frontend:**
1. Click **"Add New Service"** → **"GitHub Repo"**
2. Configure:
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Start Command:** `nginx -g 'daemon off;'`
3. Add environment variables:
   ```
   VITE_API_URL=https://your-backend.railway.app
   ```

#### Step 4: Deploy

Railway automatically deploys on push to main branch.

**Estimated Cost:** ~$5-20/month depending on usage

---

### Render

[Render](https://render.com/) provides free tier hosting with automatic deploys.

#### Step 1: Create render.yaml

Create `render.yaml` in project root:

```yaml
services:
  # Backend API
  - type: web
    name: outfit-backend
    runtime: docker
    dockerfilePath: ./backend/Dockerfile
    dockerContext: ./backend
    envVars:
      - key: PORT
        value: 8000
      - key: REDIS_HOST
        fromService:
          type: redis
          name: outfit-redis
          property: host
      - key: REDIS_PORT
        fromService:
          type: redis
          name: outfit-redis
          property: port
      - key: AI_PROVIDER
        value: template
    healthCheckPath: /api/v1/health

  # Frontend
  - type: web
    name: outfit-frontend
    runtime: static
    buildCommand: cd frontend && npm ci && npm run build
    staticPublishPath: ./frontend/dist
    headers:
      - path: /*
        name: X-Frame-Options
        value: SAMEORIGIN
    routes:
      - type: rewrite
        source: /*
        destination: /index.html
    envVars:
      - key: VITE_API_URL
        value: https://outfit-backend.onrender.com

  # Redis
  - type: redis
    name: outfit-redis
    plan: free
    maxmemoryPolicy: allkeys-lru
```

#### Step 2: Deploy on Render

1. Go to [render.com](https://render.com/) and connect GitHub
2. Click **"New"** → **"Blueprint"**
3. Select your repository
4. Render reads `render.yaml` and creates services

**Free Tier Limitations:**
- Services spin down after 15 minutes of inactivity
- Cold start takes ~30 seconds
- 750 hours/month free

---

### Vercel + Render

Best for frontend on Vercel (edge network) + backend on Render.

#### Frontend on Vercel

1. Go to [vercel.com](https://vercel.com/) and import project
2. Configure:
   - **Framework Preset:** Vite
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Add environment variables:
   ```
   VITE_API_URL=https://your-backend.onrender.com
   ```
4. Deploy

**Vercel Benefits:**
- Global edge network (fast worldwide)
- Automatic HTTPS
- Preview deployments for PRs
- Free tier: 100GB bandwidth/month

#### Backend on Render

Follow the Render steps above for backend and Redis only.

---

## Environment Setup

### Required Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `PORT` | No | 8000 | Backend server port |
| `REDIS_HOST` | Yes* | localhost | Redis hostname |
| `REDIS_PORT` | No | 6379 | Redis port |
| `AI_PROVIDER` | No | template | AI provider to use |

*Required for production with Redis

### Optional AI Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | If using OpenAI | - | OpenAI API key |
| `ANTHROPIC_API_KEY` | If using Anthropic | - | Anthropic API key |
| `AI_TIMEOUT` | No | 2.0 | AI request timeout |
| `AI_DAILY_BUDGET` | No | 10.0 | Max daily AI spend |

### Generate Secrets

```bash
# Generate secret key
openssl rand -hex 32

# Or using Python
python -c "import secrets; print(secrets.token_hex(32))"
```

### Environment by Platform

**Docker:**
```bash
cp .env.example .env
# Edit .env with your values
```

**Railway:**
- Use Railway's built-in variable references: `${{Redis.REDIS_HOST}}`

**Render:**
- Use `fromService` in render.yaml for service discovery

**Vercel:**
- Add in Project Settings → Environment Variables

---

## Production Checklist

### Before Deploying

- [ ] Set `DEBUG=false`
- [ ] Set `LOG_LEVEL=info` or `warning`
- [ ] Configure proper `CORS_ORIGINS`
- [ ] Generate secure `SECRET_KEY`
- [ ] Test locally with production config
- [ ] Verify health checks pass

### Security

- [ ] Use HTTPS (platforms provide this)
- [ ] Set secure Redis password if exposed
- [ ] Don't commit `.env` files
- [ ] Rotate API keys regularly

### Performance

- [ ] Enable Redis persistence
- [ ] Configure appropriate memory limits
- [ ] Set up monitoring/alerting

---

## Troubleshooting

### Common Issues

**Backend won't connect to Redis:**
```bash
# Check Redis is running
docker-compose ps redis

# Check Redis logs
docker-compose logs redis

# Test connection manually
docker-compose exec backend python -c "import redis; r=redis.Redis('redis'); print(r.ping())"
```

**Frontend can't reach backend:**
```bash
# Check CORS settings
# Ensure VITE_API_URL is correct
# Check network connectivity between containers

# Test from frontend container
docker-compose exec frontend wget -qO- http://backend:8000/api/v1/health
```

**Build failures:**
```bash
# Clean build cache
docker-compose build --no-cache

# Check disk space
docker system df

# Prune unused resources
docker system prune -a
```

**Memory issues:**
```bash
# Check container stats
docker stats

# Increase Docker memory limit in Docker Desktop settings
```

### Logs

```bash
# All logs
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Reset Everything

```bash
# Nuclear option - removes everything
docker-compose down -v
docker system prune -a
docker-compose up --build
```

---

## Monitoring

### Health Endpoints

- Backend: `GET /api/v1/health`
- Frontend: `GET /health`

### Metrics

The backend exposes metrics at `GET /api/v1/metrics`:

```json
{
  "cache": {
    "hits": 1234,
    "misses": 567,
    "hit_rate": 0.685
  },
  "ai": {
    "total_requests": 100,
    "daily_cost_usd": 0.45
  }
}
```

### Recommended Monitoring Tools

- **Uptime:** [UptimeRobot](https://uptimerobot.com/) (free)
- **Error Tracking:** [Sentry](https://sentry.io/) (free tier)
- **APM:** [Railway Metrics](https://docs.railway.app/guides/metrics) / Render Metrics

---

## Scaling

### Horizontal Scaling

**Railway/Render:**
- Add more instances via dashboard
- Use Redis for session/cache sharing

**Docker Swarm/Kubernetes:**
```bash
# Scale backend to 3 replicas
docker-compose up -d --scale backend=3
```

### Vertical Scaling

Increase resources per container:
- **Backend:** 512MB-2GB RAM, 0.5-2 CPU
- **Redis:** 256MB-1GB RAM
- **Frontend:** 256MB RAM (static)

---

## Cost Estimates

| Platform | Free Tier | Production (~1K users/day) |
|----------|-----------|---------------------------|
| Railway | $5 credit/month | $10-30/month |
| Render | Limited (spins down) | $7-25/month |
| Vercel + Render | Frontend free | $7-15/month |
| DigitalOcean | $200 credit | $20-50/month |
| AWS (ECS) | 12 months free | $30-100/month |

---

*Last updated: February 2026*
