#!/bin/bash

# Medical Paper Finder - Setup Script

echo "=========================================="
echo "Medical Paper Finder - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python version: $python_version"
echo ""

# Create virtual environment (optional)
read -p "Create a virtual environment? (recommended) [y/N]: " create_venv
if [[ $create_venv == "y" || $create_venv == "Y" ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    echo "✓ Virtual environment created and activated"
    echo "  To activate later, run: source venv/bin/activate"
    echo ""
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "✗ Error installing dependencies"
    exit 1
fi
echo ""

# Setup environment file
if [ ! -f .env ]; then
    echo "Setting up environment configuration..."
    cp .env.example .env
    echo "✓ Created .env file from template"
    echo ""
    
    read -p "Enter your email address for NCBI API: " user_email
    if [ ! -z "$user_email" ]; then
        sed -i.bak "s/your_email@example.com/$user_email/" .env
        rm .env.bak 2>/dev/null
        echo "✓ Email configured"
    fi
    echo ""
else
    echo "✓ .env file already exists"
    echo ""
fi

# Create data directory
echo "Creating data directory..."
mkdir -p data
echo "✓ Data directory created"
echo ""

# Make scripts executable
chmod +x main.py
chmod +x example.py
echo "✓ Scripts made executable"
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Quick Start:"
echo "  1. Run a test search:"
echo "     python main.py --query 'COVID-19' --max-results 5"
echo ""
echo "  2. Try the examples:"
echo "     python example.py"
echo ""
echo "  3. View help:"
echo "     python main.py --help"
echo ""
echo "For more information, see README.md"
echo ""

