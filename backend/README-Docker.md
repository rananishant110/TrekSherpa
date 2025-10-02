# TrekSherpa Backend - Docker Setup

## Quick Start

### 1. Start Development Environment
```bash
# Start all services (PostgreSQL, Redis, Django)
./manage-docker.sh dev
```

### 2. Create Superuser
```bash
# In another terminal
./manage-docker.sh createsuperuser
```

### 3. Access the Application
- **Django Admin**: http://localhost:8000/admin/
- **API**: http://localhost:8000/api/
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## Available Commands

### Development Commands
```bash
./manage-docker.sh dev          # Start development environment
./manage-docker.sh shell        # Open shell in web container
./manage-docker.sh logs         # Show logs for all services
```

### Database Commands
```bash
./manage-docker.sh migrate      # Run Django migrations
./manage-docker.sh createsuperuser  # Create Django superuser
./manage-docker.sh reset        # Reset database (WARNING: deletes all data)
```

### Service Management
```bash
./manage-docker.sh up           # Start all services in background
./manage-docker.sh down         # Stop all services
./manage-docker.sh build        # Build Docker images
./manage-docker.sh clean        # Clean up Docker resources
```

### Django Commands
```bash
./manage-docker.sh collectstatic   # Collect static files
./manage-docker.sh test            # Run Django tests
```

## Docker Services

### 1. PostgreSQL Database (`db`)
- **Image**: postgres:15-alpine
- **Port**: 5432
- **Database**: treksherpa_db
- **User**: treksherpa_user
- **Password**: treksherpa_password

### 2. Redis Cache (`redis`)
- **Image**: redis:7-alpine
- **Port**: 6379
- **Purpose**: Caching and session storage

### 3. Django Web App (`web`)
- **Port**: 8000
- **Purpose**: Main application server
- **Auto-migrations**: Yes
- **Auto-collectstatic**: Yes (production only)

### 4. Celery Worker (`celery`)
- **Purpose**: Background task processing
- **Dependencies**: Redis, PostgreSQL

### 5. Celery Beat (`celery-beat`)
- **Purpose**: Scheduled task processing
- **Dependencies**: Redis, PostgreSQL

## Environment Variables

The following environment variables are configured in Docker:

```bash
DEBUG=True
SECRET_KEY=django-insecure-docker-development-key
ALLOWED_HOSTS=localhost,127.0.0.1,web
DATABASE_URL=postgresql://treksherpa_user:treksherpa_password@db:5432/treksherpa_db
REDIS_URL=redis://redis:6379/0
```

## File Structure

```
backend/
├── Dockerfile                 # Main Docker image definition
├── docker-compose.yml        # Production Docker Compose
├── docker-compose.dev.yml    # Development Docker Compose
├── .dockerignore             # Files to ignore in Docker build
├── init.sql                  # PostgreSQL initialization script
├── manage-docker.sh          # Docker management script
└── README-Docker.md          # This file
```

## Development Workflow

### 1. First Time Setup
```bash
# Clone and navigate to backend directory
cd backend

# Start development environment
./manage-docker.sh dev

# In another terminal, create superuser
./manage-docker.sh createsuperuser
```

### 2. Daily Development
```bash
# Start services
./manage-docker.sh up

# View logs
./manage-docker.sh logs

# Run migrations (if needed)
./manage-docker.sh migrate

# Stop services when done
./manage-docker.sh down
```

### 3. Database Management
```bash
# Connect to PostgreSQL directly
docker-compose exec db psql -U treksherpa_user -d treksherpa_db

# Reset database (WARNING: deletes all data)
./manage-docker.sh reset
```

## Troubleshooting

### 1. Port Already in Use
```bash
# Check what's using the port
lsof -i :8000
lsof -i :5432
lsof -i :6379

# Stop conflicting services or change ports in docker-compose.yml
```

### 2. Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose exec db pg_isready -U treksherpa_user -d treksherpa_db

# Check logs
./manage-docker.sh logs
```

### 3. Permission Issues
```bash
# Make sure script is executable
chmod +x manage-docker.sh

# Check Docker daemon is running
docker info
```

### 4. Clean Start
```bash
# Stop everything and clean up
./manage-docker.sh clean

# Start fresh
./manage-docker.sh dev
```

## Production Deployment

For production deployment, use `docker-compose.yml` (not the dev version):

```bash
# Production deployment
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f web
```

## Next Steps

1. **Start the development environment**: `./manage-docker.sh dev`
2. **Create a superuser**: `./manage-docker.sh createsuperuser`
3. **Access Django admin**: http://localhost:8000/admin/
4. **Begin development**: Edit code and see changes in real-time

The Docker setup provides a complete development environment with PostgreSQL, Redis, and Django running in containers, making it easy to develop TrekSherpa consistently across different machines.
