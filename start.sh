#!/bin/bash

# North Thailand News Monitor - Startup Script

echo "🗺️  North Thailand News Monitor"
echo "================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo -e "${RED}❌ Python not found. Please install Python 3.9 or higher.${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✅ Python found${NC}"

# Navigate to script directory
cd "$(dirname "$0")"

# Navigate to backend
cd backend

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv 2>/dev/null || python -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to install dependencies${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Dependencies installed${NC}"

echo ""
echo -e "${BLUE}🚀 Starting server...${NC}"
echo "📡 API will be available at: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "🌐 Dashboard: http://localhost:8000/static/index.html"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python run.py
