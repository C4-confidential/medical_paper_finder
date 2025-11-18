#!/bin/bash

echo "🔬 Medical Paper Finder - Starting GUI..."
echo ""

# Check if streamlit is installed
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "📦 Installing GUI dependencies..."
    pip install streamlit plotly --quiet
    echo "✅ Dependencies installed"
    echo ""
fi

# Start the Streamlit app
echo "🚀 Launching application..."
echo ""
echo "Opening in your browser at http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

streamlit run app.py

