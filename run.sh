#!/bin/bash
set -e
cd "$(dirname "$0")"

# Backend
source venv/bin/activate
uvicorn backend.main:app --port 8000 --reload &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"

# Frontend
cd frontend
npm run dev &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

echo ""
echo "Davinchi Cold running:"
echo "  App:  http://localhost:5173"
echo "  API:  http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop."
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT INT
wait
