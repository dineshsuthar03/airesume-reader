#!/bin/bash
# Deploy AI Resume Reader application

set -e

APP_DIR="/home/ubuntu/ai-resume-reader"

echo "=================================================="
echo "Deploying AI Resume Reader Application"
echo "=================================================="

# Navigate to app directory
cd $APP_DIR

# Pull latest changes if using git
# git pull origin main

# Stop existing containers
echo "Stopping existing containers..."
docker compose down || true

# Remove old images (optional)
# docker compose down --rmi all

# Build and start containers
echo "Building and starting containers..."
docker compose up -d --build

# Wait for containers to be healthy
echo "Waiting for containers to be healthy..."
sleep 10

# Check container status
echo "Checking container status..."
docker compose ps

# Show logs
echo "Recent logs:"
docker compose logs --tail=50

echo "=================================================="
echo "Deployment completed!"
echo ""
echo "Services running:"
echo "  - Backend:  http://localhost:8000"
echo "  - Frontend: http://localhost:3000"
echo "  - Nginx:    http://localhost:80"
echo "=================================================="
