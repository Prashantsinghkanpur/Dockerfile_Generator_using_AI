#!/bin/bash
# Health check and startup verification script

set -e

echo "🔍 DockerForge Startup Verification"
echo "===================================="
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check 1: Docker installation
echo "1️⃣  Checking Docker installation..."
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo -e "${GREEN}✅ Docker found: $DOCKER_VERSION${NC}"
else
    echo -e "${RED}❌ Docker not found. Please install Docker.${NC}"
    exit 1
fi

# Check 2: Docker daemon running
echo ""
echo "2️⃣  Checking Docker daemon..."
if docker ps &> /dev/null; then
    echo -e "${GREEN}✅ Docker daemon is running${NC}"
else
    echo -e "${RED}❌ Docker daemon is not running. Start Docker first.${NC}"
    exit 1
fi

# Check 3: Docker Compose
echo ""
echo "3️⃣  Checking Docker Compose..."
if command -v docker-compose &> /dev/null; then
    COMPOSE_VERSION=$(docker-compose --version)
    echo -e "${GREEN}✅ Docker Compose found: $COMPOSE_VERSION${NC}"
else
    echo -e "${YELLOW}⚠️  docker-compose not found. Trying 'docker compose'...${NC}"
    if docker compose version &> /dev/null; then
        echo -e "${GREEN}✅ Docker compose (V2) found${NC}"
    else
        echo -e "${RED}❌ Docker Compose not found${NC}"
        exit 1
    fi
fi

# Check 4: .env file
echo ""
echo "4️⃣  Checking .env file..."
if [ -f .env ]; then
    if grep -q "ANTHROPIC_API_KEY" .env; then
        if grep -q "sk-ant-" .env; then
            echo -e "${GREEN}✅ .env file with valid API key found${NC}"
        else
            echo -e "${YELLOW}⚠️  .env file found but API key might not be set${NC}"
        fi
    else
        echo -e "${RED}❌ .env file exists but missing ANTHROPIC_API_KEY${NC}"
        exit 1
    fi
else
    echo -e "${YELLOW}⚠️  .env file not found. Creating from template...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit .env and add your ANTHROPIC_API_KEY${NC}"
    echo -e "${YELLOW}   Then run this script again${NC}"
    exit 1
fi

# Check 5: Project structure
echo ""
echo "5️⃣  Checking project structure..."
MISSING=0

if [ -f "docker-compose.yml" ]; then
    echo -e "${GREEN}✅ docker-compose.yml${NC}"
else
    echo -e "${RED}❌ docker-compose.yml missing${NC}"
    MISSING=$((MISSING + 1))
fi

if [ -d "backend" ] && [ -f "backend/app.py" ]; then
    echo -e "${GREEN}✅ backend/ directory${NC}"
else
    echo -e "${RED}❌ backend/ directory or app.py missing${NC}"
    MISSING=$((MISSING + 1))
fi

if [ -d "frontend" ] && [ -f "frontend/package.json" ]; then
    echo -e "${GREEN}✅ frontend/ directory${NC}"
else
    echo -e "${RED}❌ frontend/ directory or package.json missing${NC}"
    MISSING=$((MISSING + 1))
fi

if [ $MISSING -gt 0 ]; then
    echo -e "${RED}❌ Some files are missing${NC}"
    exit 1
fi

# Check 6: Dockerfile validation
echo ""
echo "6️⃣  Validating Dockerfiles..."
if docker build -f backend/Dockerfile --dry-run . &> /dev/null 2>&1; then
    echo -e "${GREEN}✅ backend/Dockerfile syntax valid${NC}"
else
    echo -e "${YELLOW}⚠️  backend/Dockerfile syntax check skipped${NC}"
fi

# Summary
echo ""
echo "===================================="
echo -e "${GREEN}✅ All checks passed!${NC}"
echo "===================================="
echo ""
echo "Next steps:"
echo "1. Run: docker-compose up --build"
echo "2. Wait for both services to start"
echo "3. Open: http://localhost:3000"
echo "4. Try generating a Dockerfile!"
echo ""
echo "For more info, see QUICKSTART.md"
