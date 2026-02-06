#!/bin/bash

# Kill ports if running
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:3000 | xargs kill -9 2>/dev/null
lsof -ti:5173 | xargs kill -9 2>/dev/null

echo "Setup Backend (Python)..."
cd backend
# Create venv if not exists
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt

echo "Starting Backend..."
# Run in background
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

echo "Setup Frontend (Node)..."
cd frontend
# Install node_modules if not exists
if [ ! -d "node_modules" ]; then
  npm install
fi

echo "Starting Frontend..."
npm run dev -- --host &
FRONTEND_PID=$!
cd ..

echo "---"
echo "APP RUNNING WITHOUT DOCKER"
echo "Frontend: http://localhost:5173"
echo "Backend: http://localhost:8000/docs"
echo "Press CTRL+C to stop everything"
echo "---"

trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
