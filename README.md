# 🐟 MatsyaLink — Backend API

Flask REST API for the MatsyaLink Fishermen & Fishery Management Platform.

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | Flask 3.0 + Flask-SocketIO |
| ORM | SQLAlchemy 2.0 + Flask-Migrate |
| Database | PostgreSQL 16 (Supabase / Neon.tech free tier) |
| Auth | JWT (Flask-JWT-Extended) + OTP via MSG91 |
| Cache | Redis (Upstash free tier) |
| Queue | Celery + Celery Beat |
| Realtime | Socket.IO (eventlet) |
| Docs | Swagger / Flasgger → /api/docs/ |

## Project Structure

```
matsyalink-backend/
├── app/
│   ├── __init__.py          # Application factory (create_app)
│   ├── config.py            # Environment-based configuration
│   ├── extensions.py        # Flask extension instances
│   ├── api/v1/              # REST API blueprints
│   │   ├── auth/            # POST /auth/register, /send-otp, /verify-otp ...
│   │   ├── weather/         # GET  /weather/current, /forecast, /alerts
│   │   ├── market/          # GET  /market/prices, POST /catch-listings ...
│   │   ├── schemes/         # GET  /schemes, POST /scheme-applications ...
│   │   ├── learning/        # GET  /videos, POST /videos, /webinars ...
│   │   ├── community/       # GET  /forum/posts, POST /messages ...
│   │   ├── facilities/      # GET  /facilities, /officials/directory
│   │   └── admin/           # GET  /admin/stats, /admin/users ...
│   ├── models/              # SQLAlchemy ORM models (21 tables)
│   ├── schemas/             # Marshmallow serialization schemas
│   ├── services/            # Business logic layer
│   ├── utils/               # Helpers: responses, decorators, pagination
│   ├── sockets/             # Socket.IO event handlers
│   └── tasks/               # Celery background tasks
├── migrations/              # Alembic migration files
├── tests/                   # Pytest test suite
│   ├── unit/
│   └── integration/
├── scripts/                 # CLI seed & utility scripts
├── .env.example             # Template for environment variables
├── run.py                   # Development server entry
├── wsgi.py                  # Production gunicorn entry
├── Dockerfile
├── docker-compose.yml
└── Makefile                 # Developer shortcuts
```

## Quick Start (Local)

### Option A — Docker (recommended)
```bash
cp .env.example .env          # Fill in your values
docker-compose up -d          # Starts postgres + redis + api + worker
docker-compose exec api flask db upgrade
docker-compose exec api python scripts/seed_data.py
docker-compose exec api python scripts/seed_schemes.py
```

### Option B — Manual
```bash
# Prerequisites: Python 3.12+, PostgreSQL, Redis running locally

python -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt

cp .env.example .env          # Fill DATABASE_URL, REDIS_URL etc.

flask db upgrade              # Run migrations
python scripts/seed_data.py   # Seed markets & facilities
python scripts/seed_schemes.py # Seed govt schemes
python run.py                 # Start dev server on :5000
```

## API Documentation
Once running: **http://localhost:5000/api/docs/**

## Key Endpoints

| Method | URL | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /api/v1/auth/send-otp | Send OTP to mobile |
| POST | /api/v1/auth/register | Register new user |
| POST | /api/v1/auth/verify-otp | Verify OTP → get JWT |
| GET | /api/v1/auth/me | Get current user |
| GET | /api/v1/weather/current | Weather for user district |
| GET | /api/v1/market/prices | Today's fish prices |
| GET | /api/v1/schemes | Government scheme list |
| GET | /api/v1/learning/videos | Training videos |
| GET | /api/v1/facilities | Nearby govt facilities |

## Running Tests
```bash
make test
# or
pytest tests/ -v --cov=app
```

## Running Celery Worker
```bash
make worker        # Start task worker
make beat          # Start periodic task scheduler (separate terminal)
```

## Environment Variables
See `.env.example` for the full list. Critical ones:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `REDIS_URL` | Redis connection string |
| `JWT_SECRET_KEY` | JWT signing secret — use a long random string |
| `OPENWEATHER_API_KEY` | OpenWeatherMap free-tier API key |
| `MSG91_API_KEY` | MSG91 OTP delivery key |

## Deployment (Render.com free tier)
1. Push to GitHub
2. Connect repo on render.com → Web Service
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn wsgi:application --worker-class eventlet -w 1 --bind 0.0.0.0:$PORT`
5. Add environment variables from `.env.example`
6. Add a free PostgreSQL database on Render or use Neon.tech

---
**MatsyaLink** · Phase 3 Backend · Built with Flask + PostgreSQL
