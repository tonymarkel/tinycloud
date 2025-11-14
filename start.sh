#!/bin/bash

echo "Starting TinyCloud..."
echo "===================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed"
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Error: docker-compose is not installed"
    exit 1
fi

# Build and start TinyCloud
echo "Building TinyCloud container..."
docker-compose build

echo ""
echo "Starting TinyCloud..."
docker-compose up -d

echo ""
echo "Waiting for TinyCloud to be ready..."
sleep 3

# Check if TinyCloud is running
if curl -s http://localhost:8080/health > /dev/null; then
    echo ""
    echo "✅ TinyCloud is running!"
    echo ""
    echo "Services available at:"
    echo "  - API: http://localhost:8080"
    echo "  - Health: http://localhost:8080/health"
    echo ""
    echo "To view logs: docker-compose logs -f"
    echo "To stop: docker-compose down"
else
    echo ""
    echo "❌ TinyCloud failed to start"
    echo "Check logs with: docker-compose logs"
    exit 1
fi
