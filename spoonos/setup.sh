#!/bin/bash
# PsychoHistory SpoonOS Integration Setup Script

set -e  # Exit on error

echo "============================================================"
echo "🔮 PsychoHistory SpoonOS Integration Setup"
echo "============================================================"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo ""
echo "📋 Checking prerequisites..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found${NC}"
    echo "Please install Python 3.12+ from https://python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✅ Python $PYTHON_VERSION found${NC}"

# Check if virtual environment exists
if [ -d "spoon-env" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
    read -p "Remove and recreate? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf spoon-env
    fi
fi

# Create virtual environment
if [ ! -d "spoon-env" ]; then
    echo ""
    echo "📦 Creating virtual environment..."
    python3 -m venv spoon-env
    echo -e "${GREEN}✅ Virtual environment created${NC}"
fi

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source spoon-env/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install -r requirements.txt --quiet
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Setup .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "🔑 Setting up environment configuration..."
    cp .env.example .env
    echo -e "${GREEN}✅ Created .env file${NC}"
    echo -e "${YELLOW}⚠️  Please edit .env and add your API keys${NC}"
else
    echo -e "${YELLOW}⚠️  .env already exists, skipping${NC}"
fi

# Test installation
echo ""
echo "🧪 Testing installation..."
python3 -c "import aiohttp; import anthropic; print('All imports successful')" 2>/dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ All dependencies working${NC}"
else
    echo -e "${RED}❌ Import test failed${NC}"
    exit 1
fi

echo ""
echo "============================================================"
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo "============================================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Configure API keys:"
echo "   ${YELLOW}nano .env${NC}"
echo ""
echo "2. Start PsychoHistory app (in another terminal):"
echo "   ${YELLOW}cd ..${NC}"
echo "   ${YELLOW}npm run dev${NC}"
echo ""
echo "3. Run the agent:"
echo "   ${YELLOW}source spoon-env/bin/activate${NC}"
echo "   ${YELLOW}python run_agent.py${NC}"
echo ""
echo "4. Or run tests:"
echo "   ${YELLOW}python run_agent.py --test${NC}"
echo ""
