#!/bin/bash

# TrekSherpa Docker Management Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[TrekSherpa]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to show help
show_help() {
    echo "TrekSherpa Docker Management Script"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  dev         Start development environment"
    echo "  build       Build Docker images"
    echo "  up          Start all services"
    echo "  down        Stop all services"
    echo "  logs        Show logs for all services"
    echo "  shell       Open shell in web container"
    echo "  migrate     Run Django migrations"
    echo "  createsuperuser  Create Django superuser"
    echo "  collectstatic    Collect static files"
    echo "  test        Run Django tests"
    echo "  clean       Clean up Docker resources"
    echo "  reset       Reset database and restart"
    echo "  help        Show this help message"
}

# Function to start development environment
start_dev() {
    print_status "Starting TrekSherpa development environment..."
    docker-compose -f docker-compose.dev.yml up --build
}

# Function to build images
build_images() {
    print_status "Building Docker images..."
    docker-compose build
}

# Function to start services
start_services() {
    print_status "Starting TrekSherpa services..."
    docker-compose up -d
}

# Function to stop services
stop_services() {
    print_status "Stopping TrekSherpa services..."
    docker-compose down
}

# Function to show logs
show_logs() {
    print_status "Showing logs for all services..."
    docker-compose logs -f
}

# Function to open shell in web container
open_shell() {
    print_status "Opening shell in web container..."
    docker-compose exec web bash
}

# Function to run migrations
run_migrations() {
    print_status "Running Django migrations..."
    docker-compose exec web python manage.py migrate
    print_success "Migrations completed successfully!"
}

# Function to create superuser
create_superuser() {
    print_status "Creating Django superuser..."
    docker-compose exec web python manage.py createsuperuser
    print_success "Superuser created successfully!"
}

# Function to collect static files
collect_static() {
    print_status "Collecting static files..."
    docker-compose exec web python manage.py collectstatic --noinput
    print_success "Static files collected successfully!"
}

# Function to run tests
run_tests() {
    print_status "Running Django tests..."
    docker-compose exec web python manage.py test
    print_success "Tests completed!"
}

# Function to clean up Docker resources
clean_docker() {
    print_status "Cleaning up Docker resources..."
    docker-compose down -v
    docker system prune -f
    print_success "Docker cleanup completed!"
}

# Function to reset database and restart
reset_database() {
    print_warning "This will delete all data and restart the database!"
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_status "Resetting database..."
        docker-compose down -v
        docker volume rm backend_postgres_data backend_redis_data 2>/dev/null || true
        docker-compose -f docker-compose.dev.yml up -d db redis
        print_status "Waiting for database to be ready..."
        sleep 10
        run_migrations
        print_success "Database reset completed!"
    else
        print_status "Database reset cancelled."
    fi
}

# Main script logic
case "${1:-help}" in
    dev)
        start_dev
        ;;
    build)
        build_images
        ;;
    up)
        start_services
        ;;
    down)
        stop_services
        ;;
    logs)
        show_logs
        ;;
    shell)
        open_shell
        ;;
    migrate)
        run_migrations
        ;;
    createsuperuser)
        create_superuser
        ;;
    collectstatic)
        collect_static
        ;;
    test)
        run_tests
        ;;
    clean)
        clean_docker
        ;;
    reset)
        reset_database
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
