#!/usr/bin/env python3
"""
Launcher script for Medical Paper Finder GUI.
"""
import subprocess
import sys
import os

def check_dependencies():
    """Check if required packages are installed."""
    try:
        import streamlit
        import plotly
        return True
    except ImportError:
        return False

def install_dependencies():
    """Install required GUI dependencies."""
    print("📦 Installing GUI dependencies...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install",
        "streamlit>=1.28.0", "plotly>=5.17.0", "--quiet"
    ])
    print("✅ Dependencies installed\n")

def main():
    """Main launcher."""
    print("🔬 Medical Paper Finder - GUI Launcher")
    print("=" * 50)
    print()
    
    # Check dependencies
    if not check_dependencies():
        print("⚠️  GUI dependencies not found")
        response = input("Install now? (y/n): ")
        if response.lower() == 'y':
            install_dependencies()
        else:
            print("❌ Cannot start GUI without dependencies")
            return
    
    print("🚀 Starting application...")
    print()
    print("📍 URL: http://localhost:8501")
    print("🛑 Press Ctrl+C to stop")
    print()
    print("-" * 50)
    print()
    
    # Start Streamlit
    try:
        subprocess.call([
            sys.executable, "-m", "streamlit", "run", "app.py"
        ])
    except KeyboardInterrupt:
        print("\n\n✅ Application stopped")

if __name__ == "__main__":
    main()

