#!/usr/bin/env python3
"""
Simple test to verify the Medical Paper Finder installation is working correctly.
"""

import sys


def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    
    try:
        import requests
        print("  ✓ requests")
    except ImportError as e:
        print(f"  ✗ requests: {e}")
        return False
    
    try:
        from bs4 import BeautifulSoup
        print("  ✓ beautifulsoup4")
    except ImportError as e:
        print(f"  ✗ beautifulsoup4: {e}")
        return False
    
    try:
        import pandas
        print("  ✓ pandas")
    except ImportError as e:
        print(f"  ✗ pandas: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("  ✓ python-dotenv")
    except ImportError as e:
        print(f"  ✗ python-dotenv: {e}")
        return False
    
    try:
        from tqdm import tqdm
        print("  ✓ tqdm")
    except ImportError as e:
        print(f"  ✗ tqdm: {e}")
        return False
    
    return True


def test_modules():
    """Test that project modules can be imported."""
    print("\nTesting project modules...")
    
    try:
        import config
        print("  ✓ config")
    except ImportError as e:
        print(f"  ✗ config: {e}")
        return False
    
    try:
        from models import Paper
        print("  ✓ models (Paper)")
    except ImportError as e:
        print(f"  ✗ models: {e}")
        return False
    
    try:
        from scrapers import PubMedScraper, BioRxivScraper, MedRxivScraper
        print("  ✓ scrapers (PubMedScraper, BioRxivScraper, MedRxivScraper)")
    except ImportError as e:
        print(f"  ✗ scrapers: {e}")
        return False
    
    try:
        from storage import PaperStorage
        print("  ✓ storage (PaperStorage)")
    except ImportError as e:
        print(f"  ✗ storage: {e}")
        return False
    
    return True


def test_config():
    """Test configuration."""
    print("\nTesting configuration...")
    
    try:
        import config
        
        if config.NCBI_EMAIL and config.NCBI_EMAIL != 'user@example.com':
            print(f"  ✓ NCBI_EMAIL configured: {config.NCBI_EMAIL}")
        else:
            print(f"  ⚠ NCBI_EMAIL not configured (using default)")
        
        if config.NCBI_API_KEY:
            print(f"  ✓ NCBI_API_KEY configured")
        else:
            print(f"  ⚠ NCBI_API_KEY not configured (rate limit: 3/sec)")
        
        print(f"  ✓ OUTPUT_DIR: {config.OUTPUT_DIR}")
        
        if config.OUTPUT_DIR.exists():
            print(f"  ✓ Output directory exists")
        else:
            print(f"  ⚠ Output directory does not exist (will be created)")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Configuration error: {e}")
        return False


def test_paper_model():
    """Test Paper model creation."""
    print("\nTesting Paper model...")
    
    try:
        from models import Paper
        
        paper = Paper(
            title="Test Paper",
            abstract="This is a test abstract.",
            authors=["Test Author"],
            journal="Test Journal",
            source="Test"
        )
        
        print(f"  ✓ Created Paper object")
        print(f"  ✓ Paper.to_dict() works")
        
        paper_dict = paper.to_dict()
        paper2 = Paper.from_dict(paper_dict)
        print(f"  ✓ Paper.from_dict() works")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Paper model error: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Medical Paper Finder - Installation Test")
    print("=" * 60)
    print()
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
        print("\n✗ Some dependencies are missing. Run: pip install -r requirements.txt")
    
    # Test modules
    if not test_modules():
        all_passed = False
        print("\n✗ Some project modules failed to import.")
    
    # Test config
    if not test_config():
        all_passed = False
    
    # Test Paper model
    if not test_paper_model():
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed! Installation is working correctly.")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Try running: python main.py --query 'COVID-19' --max-results 5")
        print("  2. Or run examples: python example.py")
        print("  3. See README.md for more information")
        return 0
    else:
        print("✗ Some tests failed. Please check the errors above.")
        print("=" * 60)
        return 1


if __name__ == '__main__':
    sys.exit(main())

