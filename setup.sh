#!/bin/bash
# DockerForge Setup Script
# This script helps set up DockerForge for development

set -e

echo "🚀 DockerForge Setup"
echo "===================="
echo ""

# Check for Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check for Docker daemon
if ! docker info &> /dev/null; then
    echo "❌ Docker daemon is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker found and running"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your ANTHROPIC_API_KEY"
    echo ""
    read -p "Enter your Anthropic API Key: " api_key
    sed -i "s/sk-ant-your-api-key-here/$api_key/" .env
    echo "✅ API key configured"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "Building Docker images..."
docker-compose build

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start DockerForge, run:"
echo "  docker-compose up"
echo ""
echo "Then open:"
echo "  - Frontend: http://localhost:3000"
echo "  - Backend API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
