#!/bin/bash

# MASLD Diet Recommendation System - Conda Environment Runner
# This script activates conda environment and runs both backend and frontend with logging

echo "🚀 Starting MASLD Diet Recommendation System with Conda..."
echo "=========================================================="

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping all services..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "✅ Backend stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "✅ Frontend stopped"
    fi
    echo "✅ All services stopped"
    exit 0
}

# Trap Ctrl+C
trap cleanup SIGINT

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "❌ Conda is not installed or not in PATH"
    echo "Please install Anaconda/Miniconda first"
    exit 1
fi

# Check if the conda environment exists
ENV_NAME="python3.10.18"
if ! conda env list | grep -q "$ENV_NAME"; then
    echo "⚠️  Conda environment '$ENV_NAME' not found"
    echo "Creating conda environment..."
    conda create -n "$ENV_NAME" python=3.10 -y
fi

# Activate conda environment
echo "🐍 Activating conda environment: $ENV_NAME"
source $(conda info --base)/etc/profile.d/conda.sh
conda activate "$ENV_NAME"

# Verify Python version
PYTHON_VERSION=$(python --version 2>&1)
echo "✅ Python version: $PYTHON_VERSION"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

NODE_VERSION=$(node --version)
echo "✅ Node.js version: $NODE_VERSION"

# Setup Backend
echo ""
echo "🔧 Setting up Backend with Logging..."
cd backend

# Create log directory if it doesn't exist
mkdir -p logs

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Start backend server with logging
echo "🚀 Starting FastAPI backend server with logging..."
echo "📝 Backend logs will be saved to: backend/backend.log"
python app.py > logs/backend_console.log 2>&1 &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 5

# Check if backend is running
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend server started successfully on http://localhost:8000"
else
    echo "⚠️  Backend server might not be ready yet, but continuing..."
fi

# Setup Frontend
echo ""
echo "🔧 Setting up Frontend with Logging..."
cd ../frontend

# Install Node.js dependencies
echo "📦 Installing Node.js dependencies..."
npm install

# Start frontend server with logging
echo "🚀 Starting Next.js frontend server with logging..."
echo "📝 Frontend logs will be visible in console and browser dev tools"
npm run dev > ../logs/frontend_console.log 2>&1 &
FRONTEND_PID=$!

# Wait for frontend to start
echo "⏳ Waiting for frontend to start..."
sleep 10

# Check if frontend is running
if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ Frontend server started successfully on http://localhost:3000"
else
    echo "⚠️  Frontend server might not be ready yet, but continuing..."
fi

echo ""
echo "🎉 MASLD Diet Recommendation System is running!"
echo "=========================================================="
echo "📊 Backend API: http://localhost:8000"
echo "🌐 Frontend App: http://localhost:3000"
echo "📖 API Documentation: http://localhost:8000/docs"
echo "📝 Backend Logs: backend/logs/backend_console.log"
echo "📝 Frontend Logs: logs/frontend_console.log"
echo "📝 Backend API Logs: backend/backend.log"
echo ""
echo "🔍 To view logs in real-time:"
echo "   Backend: tail -f backend/logs/backend_console.log"
echo "   Frontend: tail -f logs/frontend_console.log"
echo "   API Logs: tail -f backend/backend.log"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user to stop
wait
