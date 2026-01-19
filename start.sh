#!/bin/bash
# Simple startup script for trace annotation system

echo "Starting Trace Annotation Backend..."
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python3 -m uvicorn backend.trace_api:app --reload --port 8000
