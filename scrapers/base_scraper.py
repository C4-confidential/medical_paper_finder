"""Base scraper class with common functionality."""
from abc import ABC, abstractmethod
from typing import List
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from tqdm import tqdm

from models import Paper
import config


class BaseScraper(ABC):
    """Abstract base class for all scrapers."""
    
    def __init__(self, rate_limit: float = 1.0):
        """
        Initialize scraper.
        
        Args:
            rate_limit: Minimum seconds between requests
        """
        self.rate_limit = rate_limit
        self.last_request_time = 0
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create a requests session with retry logic."""
        session = requests.Session()
        
        retry_strategy = Retry(
            total=config.MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def _rate_limit_wait(self):
        """Enforce rate limiting between requests."""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.rate_limit:
            time.sleep(self.rate_limit - time_since_last_request)
        
        self.last_request_time = time.time()
    
    def _make_request(self, url: str, params: dict = None) -> requests.Response:
        """
        Make a rate-limited HTTP request.
        
        Args:
            url: URL to request
            params: Query parameters
            
        Returns:
            Response object
        """
        self._rate_limit_wait()
        
        try:
            response = self.session.get(
                url,
                params=params,
                timeout=config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            raise
    
    @abstractmethod
    def search(self, query: str, max_results: int = None) -> List[Paper]:
        """
        Search for papers matching the query.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of Paper objects
        """
        pass
    
    @abstractmethod
    def get_paper_by_id(self, paper_id: str) -> Paper:
        """
        Retrieve a specific paper by its ID.
        
        Args:
            paper_id: Paper identifier
            
        Returns:
            Paper object
        """
        pass

