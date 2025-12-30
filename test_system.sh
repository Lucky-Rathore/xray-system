#!/bin/bash

# X-Ray System Test Script
# This script verifies that all components are properly set up

set -e  # Exit on error

echo "🔍 X-Ray System Test"
echo "===================="
echo ""

# Check Python
echo "✓ Checking Python..."
python3 --version || { echo "❌ Python 3 not found"; exit 1; }

# Check Node
echo "✓ Checking Node.js..."
node --version || { echo "❌ Node.js not found"; exit 1; }

# Check backend dependencies
echo "✓ Checking backend dependencies..."
cd backend
if [ ! -d "venv" ] && [ ! -f ".venv" ]; then
    echo "  No virtual environment found, but continuing..."
fi

python3 -c "import fastapi" 2>/dev/null || { echo "❌ FastAPI not installed. Run: pip install -r requirements.txt"; exit 1; }
python3 -c "import pydantic" 2>/dev/null || { echo "❌ Pydantic not installed. Run: pip install -r requirements.txt"; exit 1; }
python3 -c "import uvicorn" 2>/dev/null || { echo "❌ Uvicorn not installed. Run: pip install -r requirements.txt"; exit 1; }

echo "✓ Backend dependencies OK"

# Test X-Ray library import
echo "✓ Testing X-Ray library..."
python3 -c "from xray import XRayTracer, XRayTrace, XRayStep" || { echo "❌ X-Ray library import failed"; exit 1; }
echo "✓ X-Ray library OK"

# Run demo
echo "✓ Running demo pipeline..."
python3 demo/competitor_selection.py > /dev/null || { echo "❌ Demo pipeline failed"; exit 1; }
echo "✓ Demo pipeline OK"

# Check traces created
TRACE_COUNT=$(ls traces/*.json 2>/dev/null | wc -l)
echo "✓ Found $TRACE_COUNT trace(s)"

cd ..

# Check frontend dependencies
echo "✓ Checking frontend dependencies..."
cd frontend
if [ ! -d "node_modules" ]; then
    echo "❌ Frontend dependencies not installed. Run: npm install"
    exit 1
fi
echo "✓ Frontend dependencies OK"

cd ..

echo ""
echo "✅ All tests passed!"
echo ""
echo "To start the system:"
echo "  1. Terminal 1: cd backend && python -m uvicorn api.main:app --reload"
echo "  2. Terminal 2: cd frontend && npm run dev"
echo "  3. Browser: http://localhost:3000"
echo ""
