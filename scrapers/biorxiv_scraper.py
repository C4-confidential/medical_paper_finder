"""Scrapers for bioRxiv and medRxiv preprint servers."""
from typing import List
from datetime import datetime, timedelta
from tqdm import tqdm

from models import Paper
from scrapers.base_scraper import BaseScraper
import config


class BioRxivScraper(BaseScraper):
    """Scraper for bioRxiv preprint server."""
    
    def __init__(self):
        """Initialize bioRxiv scraper."""
        super().__init__(rate_limit=config.BIORXIV_RATE_LIMIT)
        self.api_url = config.BIORXIV_API_URL
        self.server_name = 'bioRxiv'
    
    def search(self, query: str = None, max_results: int = None, 
               start_date: str = None, end_date: str = None) -> List[Paper]:
        """
        Search bioRxiv for papers within a date range.
        
        Note: bioRxiv API doesn't support keyword search, only date range queries.
        If you need keyword filtering, use get_papers_by_date_range() and filter locally.
        
        Args:
            query: Search term (will be used for local filtering)
            max_results: Maximum number of results
            start_date: Start date (YYYY-MM-DD format)
            end_date: End date (YYYY-MM-DD format)
            
        Returns:
            List of Paper objects
        """
        if max_results is None:
            max_results = config.DEFAULT_RESULTS_LIMIT
        
        # Default to last 30 days if no dates specified
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        print(f"Fetching {self.server_name} papers from {start_date} to {end_date}")
        
        papers = self.get_papers_by_date_range(start_date, end_date)
        
        # Filter by query if provided
        if query:
            query_lower = query.lower()
            papers = [
                p for p in papers 
                if query_lower in p.title.lower() or query_lower in p.abstract.lower()
            ]
            print(f"Filtered to {len(papers)} papers matching '{query}'")
        
        # Limit results
        papers = papers[:max_results]
        
        return papers
    
    def get_papers_by_date_range(self, start_date: str, end_date: str) -> List[Paper]:
        """
        Fetch all papers posted between start_date and end_date.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            List of Paper objects
        """
        url = f"{self.api_url}/{start_date}/{end_date}"
        
        try:
            response = self._make_request(url)
            data = response.json()
            
            if 'collection' not in data:
                print(f"No papers found for date range {start_date} to {end_date}")
                return []
            
            papers = []
            for item in tqdm(data['collection'], desc=f"Parsing {self.server_name} papers"):
                try:
                    paper = self._parse_paper(item)
                    papers.append(paper)
                except Exception as e:
                    print(f"Error parsing paper: {e}")
                    continue
            
            return papers
            
        except Exception as e:
            print(f"Error fetching papers: {e}")
            return []
    
    def _parse_paper(self, data: dict) -> Paper:
        """
        Parse bioRxiv/medRxiv paper data into Paper object.
        
        Args:
            data: Dictionary containing paper data from API
            
        Returns:
            Paper object
        """
        # Extract authors
        author_string = data.get('authors', '')
        authors = [a.strip() for a in author_string.split(';') if a.strip()]
        
        # Build DOI and URL
        doi = data.get('doi', '')
        url = f"https://www.{self.server_name.lower()}.org/content/{doi}" if doi else ""
        pdf_url = f"{url}.full.pdf" if url else None
        
        # Extract publication date
        date = data.get('date', '') or data.get('posted', '')
        
        return Paper(
            doi=doi,
            title=data.get('title', ''),
            abstract=data.get('abstract', ''),
            authors=authors,
            journal=self.server_name,
            publication_date=date,
            publication_type=['Preprint'],
            url=url,
            pdf_url=pdf_url,
            source=self.server_name
        )
    
    def get_paper_by_id(self, paper_id: str) -> Paper:
        """
        Retrieve a specific paper by DOI.
        
        Args:
            paper_id: DOI of the paper
            
        Returns:
            Paper object
        """
        # Extract date from DOI if possible (format: year.month.day.version)
        try:
            doi_parts = paper_id.split('/')[-1].split('.')
            year = '20' + doi_parts[0] if len(doi_parts[0]) == 2 else doi_parts[0]
            month = doi_parts[1].zfill(2)
            day = doi_parts[2].zfill(2)
            date_str = f"{year}-{month}-{day}"
            
            # Search within a range around this date
            start_date = (datetime.strptime(date_str, '%Y-%m-%d') - timedelta(days=1)).strftime('%Y-%m-%d')
            end_date = (datetime.strptime(date_str, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%d')
            
            papers = self.get_papers_by_date_range(start_date, end_date)
            
            # Find the paper with matching DOI
            for paper in papers:
                if paper.doi == paper_id:
                    return paper
            
            raise ValueError(f"Paper with DOI {paper_id} not found")
            
        except Exception as e:
            raise ValueError(f"Could not retrieve paper {paper_id}: {e}")


class MedRxivScraper(BioRxivScraper):
    """Scraper for medRxiv preprint server."""
    
    def __init__(self):
        """Initialize medRxiv scraper."""
        super().__init__()
        self.api_url = config.MEDRXIV_API_URL
        self.server_name = 'medRxiv'

