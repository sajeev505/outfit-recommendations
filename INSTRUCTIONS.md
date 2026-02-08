# Outfit Recommender - Complete Setup & Deployment Guide

This guide covers everything you need to run, test, and deploy the Culture Circle Outfit Recommendation System.

**Platform:** Windows 11 with Git Bash Terminal  
**Base Directory:** `d:/SanjeevProjects/culture_circle`

---

## Table of Contents

1. [Project Folder Structure](#project-folder-structure)
2. [Local Development (Offline)](#1-local-development-offline)
3. [Running Tests](#2-running-tests)
4. [Docker Setup (Optional)](#3-docker-setup-optional)
5. [Deploy to Free Cloud Services](#4-deploy-to-free-cloud-services)
6. [Troubleshooting](#5-troubleshooting)

---

## Project Folder Structure

```
culture_circle/
├── .agent/
│   └── workflows/
│       └── design.md
├── Agent-Skills/
│   └── skills/
├── docs/
│   ├── AI_INTEGRATION.md
│   ├── BACKEND_ARCHITECTURE.md
│   ├── DEVELOPER_INSTRUCTIONS.md
│   ├── MASTER_LEARNING_PLAN.md
│   └── QUICK_REFERENCE.md
├── outfit-recommender/
│   ├── backend/
│   │   ├── app/
│   │   │   ├── api/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── recommendations.py
│   │   │   │   └── routes.py
│   │   │   ├── core/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── cache.py
│   │   │   │   └── cache_warming.py
│   │   │   ├── models/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── enums.py
│   │   │   │   ├── outfit.py
│   │   │   │   └── product.py
│   │   │   ├── services/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── ai_service.py
│   │   │   │   ├── color_service.py
│   │   │   │   ├── recommendation_service.py
│   │   │   │   └── style_service.py
│   │   │   ├── utils/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── analyze_data.py
│   │   │   │   ├── load_data.py
│   │   │   │   └── monitoring.py
│   │   │   ├── workers/
│   │   │   │   ├── __init__.py
│   │   │   │   └── cache_warmer.py
│   │   │   └── __init__.py
│   │   ├── tests/
│   │   │   ├── performance/
│   │   │   │   ├── conftest.py
│   │   │   │   ├── locustfile.py
│   │   │   │   ├── test_cache_efficiency.py
│   │   │   │   ├── test_concurrent_requests.py
│   │   │   │   ├── test_recommendation_speed.py
│   │   │   │   └── README.md
│   │   │   ├── conftest.py
│   │   │   ├── test_api_endpoints.py
│   │   │   ├── test_color_service.py
│   │   │   ├── test_data_quality.py
│   │   │   ├── test_recommendation_engine.py
│   │   │   ├── test_style_service.py
│   │   │   └── README.md
│   │   ├── venv/                    # Virtual environment (auto-generated)
│   │   ├── .dockerignore
│   │   ├── Dockerfile
│   │   ├── main.py
│   │   ├── pytest.ini
│   │   └── requirements.txt
│   ├── data/
│   │   ├── category_mappings.json
│   │   ├── Culture Circle Project Data.xlsx
│   │   ├── data_analysis_report.md
│   │   ├── products.json
│   │   └── products_clean.json
│   ├── frontend/
│   │   ├── node_modules/            # Dependencies (auto-generated)
│   │   ├── public/
│   │   ├── src/
│   │   │   ├── assets/
│   │   │   ├── components/
│   │   │   │   ├── recommend/
│   │   │   │   └── ui/
│   │   │   ├── hooks/
│   │   │   ├── pages/
│   │   │   │   ├── DesignDemo.tsx
│   │   │   │   ├── ProductDetail.tsx
│   │   │   │   └── Recommend.tsx
│   │   │   ├── services/
│   │   │   ├── App.css
│   │   │   ├── App.tsx
│   │   │   ├── index.css
│   │   │   ├── main.tsx
│   │   │   └── types.ts
│   │   ├── .dockerignore
│   │   ├── .gitignore
│   │   ├── Dockerfile
│   │   ├── eslint.config.js
│   │   ├── index.html
│   │   ├── nginx.conf
│   │   ├── package.json
│   │   ├── package-lock.json
│   │   ├── postcss.config.js
│   │   ├── tailwind.config.js
│   │   ├── tsconfig.app.json
│   │   ├── tsconfig.json
│   │   ├── tsconfig.node.json
│   │   ├── vite.config.ts
│   │   └── README.md
│   ├── skills/
│   ├── .env.example
│   ├── .gitignore
│   ├── DEPLOY.md
│   ├── docker-compose.yml
│   ├── README.md
│   └── render.yaml
├── problem Statement/
│   ├── Culture Circle Problem Statement.md
│   ├── Culture Circle Project Data without images.xlsx
│   ├── Problem-statement_Culture__Circle.pdf
│   └── image*.png                   # Reference images
└── INSTRUCTIONS.md                  # This file
```

---

## 1. Local Development (Offline)

### Prerequisites

Make sure you have these installed:

| Tool | Version | Download |
|------|---------|----------|
| Python | 3.11+ | [python.org](https://www.python.org/downloads/) |
| Node.js | 18+ | [nodejs.org](https://nodejs.org/) |
| Git | Any | [git-scm.com](https://git-scm.com/) |
| Git Bash | Included with Git | [git-scm.com](https://git-scm.com/) |
| Docker | (Optional) | [docker.com](https://www.docker.com/products/docker-desktop/) |

### Step 1: Open Git Bash at Project Root

Open Git Bash and navigate to the project:

```bash
cd /d/SanjeevProjects/culture_circle
```

---

### Step 2: Backend Setup

#### 2.1 Navigate to Backend Directory

```bash
cd outfit-recommender/backend
```

#### 2.2 Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it (Git Bash on Windows)
source venv/Scripts/activate
```

> **Note:** In Git Bash, use `source venv/Scripts/activate` instead of `venv\Scripts\activate`

#### 2.3 Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2.4 Create Environment File (Optional)

```bash
# Navigate back to outfit-recommender and copy .env.example
cd ..
cp .env.example backend/.env
cd backend
```

Or create `.env` manually in `/outfit-recommender/backend/` with these contents:

```env
# AI Configuration (optional - works without these)
AI_PROVIDER=template
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
AI_TIMEOUT=2.0
AI_DAILY_BUDGET=10.0

# Redis (optional - falls back to in-memory cache)
REDIS_HOST=localhost
REDIS_PORT=6379

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=true
```

> **Note:** The app works perfectly without AI keys - it uses template-based reasoning as fallback.

#### 2.5 Start Backend Server

```bash
# From the backend folder with venv activated
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Loading 585 products...
INFO:     Building color compatibility matrix...
INFO:     Engine initialized successfully
```

**Test it:**
- Open browser: http://localhost:8000/docs (Swagger API docs)
- Health check: http://localhost:8000/api/v1/health

---

### Step 3: Frontend Setup

Open a **new Git Bash terminal window**:

```bash
cd /d/SanjeevProjects/culture_circle/outfit-recommender/frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

**Expected Output:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: http://192.168.x.x:5173/
```

**Open in browser:** http://localhost:5173

---

### Step 4: Using the Application

1. Open http://localhost:5173 in your browser
2. Browse products in the catalog
3. Click on any product to select it as base
4. Click "Generate Outfits" to get recommendations
5. View match scores and outfit combinations

---

## 2. Running Tests

### Backend Tests

```bash
cd /d/SanjeevProjects/culture_circle/outfit-recommender/backend

# Make sure venv is activated
source venv/Scripts/activate

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_color_service.py -v

# Run only performance tests
pytest tests/performance/ -v
```

### Test Coverage Report

After running with `--cov-report=html`, open:
```
/d/SanjeevProjects/culture_circle/outfit-recommender/backend/htmlcov/index.html
```

### Performance Tests

```bash
# Run recommendation speed tests
pytest tests/performance/test_recommendation_speed.py -v

# Run concurrent request tests
pytest tests/performance/test_concurrent_requests.py -v

# Run cache efficiency tests
pytest tests/performance/test_cache_efficiency.py -v
```

### Load Testing with Locust

```bash
cd /d/SanjeevProjects/culture_circle/outfit-recommender/backend

# Install locust if not installed
pip install locust

# Run load test
locust -f tests/performance/locustfile.py --host=http://localhost:8000

# Open browser at http://localhost:8089
# Set users: 50, spawn rate: 10
# Click "Start swarming"
```

---

## 3. Docker Setup (Optional)

Docker provides a complete isolated environment with Redis caching.

### Using Docker Compose

```bash
cd /d/SanjeevProjects/culture_circle/outfit-recommender

# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d --build

# Stop services
docker-compose down

# View logs
docker-compose logs -f
```

**Services started:**
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- Redis: localhost:6379

### Individual Docker Commands

```bash
# Build backend only
cd /d/SanjeevProjects/culture_circle/outfit-recommender/backend
docker build -t outfit-backend .
docker run -p 8000:8000 outfit-backend

# Build frontend only
cd /d/SanjeevProjects/culture_circle/outfit-recommender/frontend
docker build -t outfit-frontend .
docker run -p 3000:80 outfit-frontend
```

---

## 4. Deploy to Free Cloud Services

### Option A: Render.com (Recommended - Easiest)

**Backend Deployment:**

1. Go to [render.com](https://render.com) and sign up
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name:** `outfit-api`
   - **Root Directory:** `outfit-recommender/backend`
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add Environment Variables:
   - `AI_PROVIDER` = `template`
   - `PYTHON_VERSION` = `3.11.0`
6. Click "Create Web Service"

**Frontend Deployment:**

1. Click "New +" → "Static Site"
2. Connect same repository
3. Configure:
   - **Name:** `outfit-frontend`
   - **Root Directory:** `outfit-recommender/frontend`
   - **Build Command:** `npm install && npm run build`
   - **Publish Directory:** `dist`
4. Add Environment Variable:
   - `VITE_API_URL` = `https://outfit-api.onrender.com` (your backend URL)
5. Click "Create Static Site"

**Or use the render.yaml (Blueprint):**
```bash
# The project includes render.yaml for automatic deployment
# Just connect repo and Render will detect the blueprint
```

---

### Option B: Railway.app

**One-Click Deploy:**

1. Go to [railway.app](https://railway.app)
2. Click "Start a New Project"
3. Select "Deploy from GitHub repo"
4. Choose your repository
5. Railway will auto-detect the monorepo structure

**Manual Setup:**

1. Create new project
2. Add "New Service" → GitHub Repo
3. Configure backend:
   - **Root Directory:** `/outfit-recommender/backend`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add another service for frontend:
   - **Root Directory:** `/outfit-recommender/frontend`
   - **Build Command:** `npm run build`

---

### Option C: Vercel (Frontend) + Render (Backend)

Best for fastest frontend performance.

**Frontend on Vercel:**

1. Go to [vercel.com](https://vercel.com)
2. Import your GitHub repository
3. Configure:
   - **Framework Preset:** Vite
   - **Root Directory:** `outfit-recommender/frontend`
4. Add Environment Variable:
   - `VITE_API_URL` = `https://your-backend.onrender.com`
5. Deploy

**Backend on Render:**
Follow the Render backend steps above.

---

### Option D: Fly.io

**Install Fly CLI (Git Bash):**
```bash
# Using PowerShell (open separately)
powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"

# Or download from https://fly.io/docs/hands-on/install-flyctl/
```

**Deploy Backend:**
```bash
cd /d/SanjeevProjects/culture_circle/outfit-recommender/backend

# Login
fly auth login

# Launch (creates fly.toml)
fly launch --name outfit-api

# Deploy
fly deploy
```

---

### Free Tier Limits Summary

| Service | Free Tier | Best For |
|---------|-----------|----------|
| **Render** | 750 hours/month | Backend + Frontend |
| **Railway** | $5 credit/month | Quick prototypes |
| **Vercel** | Unlimited static | Frontend only |
| **Fly.io** | 3 shared VMs | Global edge |

---

## 5. Troubleshooting

### Common Issues

#### "Module not found" error
```bash
# Make sure venv is activated (Git Bash)
source venv/Scripts/activate

# Reinstall dependencies
pip install -r requirements.txt
```

#### "Port already in use"
```bash
# Windows - find and kill process using PowerShell or CMD
# Open CMD/PowerShell:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or use different port in Git Bash
uvicorn main:app --port 8001
```

#### "CORS error" in browser
Make sure backend is running on port 8000 before starting frontend.

#### "Cannot connect to Redis"
Redis is optional. The app falls back to in-memory caching automatically.

#### Frontend shows "Network Error"
1. Check backend is running: http://localhost:8000/api/v1/health
2. Check frontend `.env` has correct API URL
3. Check browser console for specific error

#### Tests failing
```bash
# Run with more verbose output
pytest -v --tb=long

# Run single test for debugging
pytest tests/test_color_service.py::test_color_harmony -v
```

#### Slow first request (3-4 seconds)
This is normal on first request after startup - the engine is building the color matrix. Subsequent requests are <1 second.

#### Permission denied when activating venv
```bash
# In Git Bash, use forward slashes
source venv/Scripts/activate

# NOT backslashes
# venv\Scripts\activate  <- This won't work in Git Bash
```

---

## Quick Reference Commands

```bash
# === NAVIGATE TO PROJECT ===
cd /d/SanjeevProjects/culture_circle

# === BACKEND ===
cd outfit-recommender/backend
source venv/Scripts/activate
uvicorn main:app --reload --port 8000

# === FRONTEND (new terminal) ===
cd /d/SanjeevProjects/culture_circle/outfit-recommender/frontend
npm run dev

# === TESTS ===
cd /d/SanjeevProjects/culture_circle/outfit-recommender/backend
source venv/Scripts/activate
pytest -v

# === DOCKER ===
cd /d/SanjeevProjects/culture_circle/outfit-recommender
docker-compose up --build

# === BUILD FOR PRODUCTION ===
cd /d/SanjeevProjects/culture_circle/outfit-recommender/frontend
npm run build
# Output in /dist folder
```

---

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `AI_PROVIDER` | `template` | `openai`, `anthropic`, or `template` |
| `OPENAI_API_KEY` | - | OpenAI API key (optional) |
| `ANTHROPIC_API_KEY` | - | Anthropic API key (optional) |
| `AI_TIMEOUT` | `2.0` | AI request timeout in seconds |
| `AI_DAILY_BUDGET` | `10.0` | Max daily AI spend |
| `REDIS_HOST` | `localhost` | Redis host (optional) |
| `REDIS_PORT` | `6379` | Redis port |
| `PORT` | `8000` | Backend server port |
| `DEBUG` | `false` | Enable debug mode |
| `VITE_API_URL` | `http://localhost:8000` | Backend URL for frontend |

---

## Links & Resources

- **Swagger API Docs:** http://localhost:8000/docs
- **ReDoc API Docs:** http://localhost:8000/redoc
- **Frontend Dev:** http://localhost:5173
- **Project README:** [outfit-recommender/README.md](./outfit-recommender/README.md)
- **Deployment Guide:** [outfit-recommender/DEPLOY.md](./outfit-recommender/DEPLOY.md)
- **Developer Docs:** [docs/DEVELOPER_INSTRUCTIONS.md](./docs/DEVELOPER_INSTRUCTIONS.md)
- **Architecture:** [docs/BACKEND_ARCHITECTURE.md](./docs/BACKEND_ARCHITECTURE.md)

---

*Last Updated: February 2026*
