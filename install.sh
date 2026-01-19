#!/bin/bash
# Installation script for trace annotation system

echo "Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "Installation complete!"
echo ""
echo "To start the backend:"
echo "  ./start.sh"
echo ""
echo "Then open your frontend and point it to:"
echo "  http://localhost:8000"
