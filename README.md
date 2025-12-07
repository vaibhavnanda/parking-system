# Parking System Payment API

A FastAPI-based backend service for handling parking payments through Stripe.

## Features

- Stripe payment integration
- Payment URL generation for customers
- RESTful API design
- Built with FastAPI and Python 3.13

## Prerequisites

- Python 3.13+
- PostgreSQL 14+
- [uv](https://github.com/astral-sh/uv) package manager
- Stripe account (get your API keys from [Stripe Dashboard](https://dashboard.stripe.com/apikeys))

### Installing Prerequisites

**Install uv (Python package manager):**
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or using pip
pip install uv
```

**Install PostgreSQL:**
```bash
# macOS with Homebrew
brew install postgresql@16
brew services start postgresql@16

# Or use Postgres.app for macOS (easier GUI option)
# Download from: https://postgresapp.com/
```

## Setup

### 1. Clone and navigate to the project
```bash
cd /path/to/parking-system
```

### 2. Install dependencies
```bash
make setup
```

This runs `cd api && uv sync` to install all Python dependencies.

### 3. Set up PostgreSQL database
```bash
# Create the database
createdb parking_system

# Verify it was created
psql -l | grep parking_system
```

### 4. Configure environment variables
```bash
cd api
cp .env.example .env
```

Edit `api/.env` with your actual values:
```bash
# Database - update username/password if needed
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/parking_system

# For macOS users without password, use:
# DATABASE_URL=postgresql+asyncpg://yourusername@localhost:5432/parking_system

# Stripe - get test keys from https://dashboard.stripe.com/test/apikeys
STRIPE_SECRET_KEY=sk_test_your_actual_secret_key_here
STRIPE_PUBLISHABLE_KEY=pk_test_your_actual_publishable_key_here
```

### 5. Create and run database migrations
```bash
# Create initial migration
make migration message="create users table"

# Apply migrations to database
make migrate
```

### 6. Start the development server
```bash
make dev
```

The API will be available at **http://localhost:8000**

### 7. Verify installation
Open your browser or use curl:

```bash
# Check health endpoint
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"healthy","stripe_configured":true}
```

**Access API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Troubleshooting

**Database connection errors:**
```bash
# Check if PostgreSQL is running
brew services list | grep postgresql

# Start PostgreSQL if needed
brew services start postgresql@16

# Test connection
psql -U postgres -h localhost
```

**If Stripe key is missing:**
- Get test keys from: https://dashboard.stripe.com/test/apikeys
- Make sure you're using test keys (they start with `sk_test_` and `pk_test_`)

**If uv command not found:**
```bash
# Restart your terminal after installation, or
source ~/.bashrc  # or ~/.zshrc depending on your shell
```

## Development Commands

- `make setup` - Install dependencies
- `make dev` - Run development server with hot reload
- `make run` - Run production server
- `make test` - Run tests
- `make migrate` - Run database migrations
- `make migration message="description"` - Create a new migration
- `make migration-down` - Rollback last migration

## Project Structure

```
parking-system/
├── api/                       # Backend API
│   ├── core/                 # Shared infrastructure
│   │   ├── config.py        # Application settings
│   │   ├── db.py           # Database session manager
│   │   ├── mixins.py       # SQLAlchemy base and mixins
│   │   └── models/         # Shared database models
│   │       └── user.py     # User model
│   ├── payment/            # Payment component
│   │   └── __init__.py    # Stripe integration and endpoints
│   ├── migrations/         # Alembic database migrations
│   ├── alembic.ini        # Alembic configuration
│   ├── pyproject.toml     # Python dependencies
│   ├── .env.example       # Environment variables template
│   └── README.md          # API documentation
├── Makefile               # Common commands
└── README.md             # This file
```

The project uses a component-based architecture:
- **core/** - Shared infrastructure (config, database, common models)
- **payment/** - Payment-specific logic and models
- **parking/** - (Future) Parking management logic and models

## Next Steps

- Implement Stripe payment URL generation endpoint
- Add payment session creation
- Set up webhooks for payment confirmation
- Add database for tracking payments
