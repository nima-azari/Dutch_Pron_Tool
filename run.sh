#!/bin/bash
# Quick start script for Dutch Pronunciation Trainer

echo "🇳🇱 Starting Dutch Pronunciation Trainer..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "No virtual environment found. Creating one..."
    python3 -m venv venv
    echo "Virtual environment created!"
fi

# Activate virtual environment
source venv/bin/activate

# Check if requirements are installed (check for streamlit specifically)
if ! venv/bin/python -c "import streamlit" 2>/dev/null; then
    echo "Installing requirements..."
    venv/bin/pip install -r requirements.txt
    echo "Requirements installed!"
fi

echo ""
echo "Launching app..."
# Set SSL certificate path for model download
export SSL_CERT_FILE=$(venv/bin/python -c "import certifi; print(certifi.where())")
export REQUESTS_CA_BUNDLE=$SSL_CERT_FILE
venv/bin/streamlit run main.py
