#!/bin/bash

echo "Starting TinyCloud (without Docker)..."
echo "========================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install dependencies
echo "Installing/updating dependencies..."
source venv/bin/activate
pip install -q -r requirements.txt

echo ""
echo "Starting TinyCloud..."
echo ""

# Set Python path and run
export PYTHONPATH=/Users/tomarkel/tinycloud
python src/main.py
