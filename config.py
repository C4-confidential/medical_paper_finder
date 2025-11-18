"""Configuration settings for medical paper finder."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# NCBI/PubMed Configuration
NCBI_EMAIL = os.getenv('NCBI_EMAIL', 'user@example.com')
NCBI_API_KEY = os.getenv('NCBI_API_KEY', '')

# Output Configuration
OUTPUT_DIR = Path(os.getenv('OUTPUT_DIR', './data'))
OUTPUT_DIR.mkdir(exist_ok=True, parents=True)

# Rate Limiting (requests per second)
NCBI_RATE_LIMIT = 10 if NCBI_API_KEY else 3  # With API key: 10/sec, without: 3/sec
BIORXIV_RATE_LIMIT = 1  # Conservative rate limit for bioRxiv

# API Endpoints
PUBMED_BASE_URL = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
BIORXIV_API_URL = 'https://api.biorxiv.org/details/biorxiv'
MEDRXIV_API_URL = 'https://api.biorxiv.org/details/medrxiv'

# Default search parameters
DEFAULT_RESULTS_LIMIT = 100
MAX_RETRIES = 3
REQUEST_TIMEOUT = 30

