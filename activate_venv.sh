#!/bin/bash
# Virtual Environment Activation Script for Voicebot Demo

echo "🚀 Activating Virtual Environment for Voicebot Demo..."
echo ""

# Navigate to project directory
cd /Users/satdixit/Documents/python_codes/voicebot-demo

# Activate virtual environment
source venv/bin/activate

echo "✅ Virtual environment activated!"
echo "📍 Current directory: $(pwd)"
echo "🐍 Python version: $(python --version)"
echo "📦 Virtual environment: $(which python)"
echo ""
echo "🎯 To run the application:"
echo "   python app.py"
echo ""
echo "🛑 To deactivate the virtual environment:"
echo "   deactivate"
echo ""

