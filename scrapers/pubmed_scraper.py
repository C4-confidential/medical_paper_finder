"""PubMed scraper using NCBI Entrez API."""
from typing import List, Optional
from xml.etree import ElementTree as ET
from tqdm import tqdm

from models import Paper
from scrapers.base_scraper import BaseScraper
import config


class PubMedScraper(BaseScraper):
    """Scraper for PubMed database using NCBI E-utilities."""
    
    def __init__(self):
        """Initialize PubMed scraper with appropriate rate limit."""
        super().__init__(rate_limit=1.0/config.NCBI_RATE_LIMIT)
        self.base_url = config.PUBMED_BASE_URL
        self.email = config.NCBI_EMAIL
        self.api_key = config.NCBI_API_KEY
    
    def search(self, query: str, max_results: int = None) -> List[Paper]:
        """
        Search PubMed for papers matching the query.
        
        Args:
            query: PubMed search query (supports PubMed syntax)
            max_results: Maximum number of results (default: config.DEFAULT_RESULTS_LIMIT)
            
        Returns:
            List of Paper objects
        """
        if max_results is None:
            max_results = config.DEFAULT_RESULTS_LIMIT
        
        print(f"Searching PubMed for: {query}")
        
        # Step 1: Search and get PMIDs
        pmids = self._search_pmids(query, max_results)
        
        if not pmids:
            print("No results found.")
            return []
        
        print(f"Found {len(pmids)} papers. Fetching details...")
        
        # Step 2: Fetch details for each PMID
        papers = []
        batch_size = 200  # Fetch in batches
        
        for i in tqdm(range(0, len(pmids), batch_size), desc="Fetching papers"):
            batch_pmids = pmids[i:i+batch_size]
            batch_papers = self._fetch_papers_batch(batch_pmids)
            papers.extend(batch_papers)
        
        return papers
    
    def _search_pmids(self, query: str, max_results: int) -> List[str]:
        """
        Search PubMed and return list of PMIDs.
        
        Args:
            query: Search query
            max_results: Maximum results
            
        Returns:
            List of PubMed IDs
        """
        url = f"{self.base_url}esearch.fcgi"
        params = {
            'db': 'pubmed',
            'term': query,
            'retmax': max_results,
            'retmode': 'xml',
            'email': self.email,
        }
        
        if self.api_key:
            params['api_key'] = self.api_key
        
        response = self._make_request(url, params)
        
        # Parse XML response
        root = ET.fromstring(response.content)
        pmids = [id_elem.text for id_elem in root.findall('.//Id')]
        
        return pmids
    
    def _fetch_papers_batch(self, pmids: List[str]) -> List[Paper]:
        """
        Fetch detailed information for a batch of PMIDs.
        
        Args:
            pmids: List of PubMed IDs
            
        Returns:
            List of Paper objects
        """
        url = f"{self.base_url}efetch.fcgi"
        params = {
            'db': 'pubmed',
            'id': ','.join(pmids),
            'retmode': 'xml',
            'email': self.email,
        }
        
        if self.api_key:
            params['api_key'] = self.api_key
        
        response = self._make_request(url, params)
        
        # Parse XML and extract paper information
        root = ET.fromstring(response.content)
        papers = []
        
        for article in root.findall('.//PubmedArticle'):
            try:
                paper = self._parse_article(article)
                papers.append(paper)
            except Exception as e:
                print(f"Error parsing article: {e}")
                continue
        
        return papers
    
    def _parse_article(self, article_elem: ET.Element) -> Paper:
        """
        Parse a PubMed article XML element into a Paper object.
        
        Args:
            article_elem: XML element containing article data
            
        Returns:
            Paper object
        """
        medline = article_elem.find('.//MedlineCitation')
        article = medline.find('.//Article')
        
        # Extract PMID
        pmid_elem = medline.find('.//PMID')
        pmid = pmid_elem.text if pmid_elem is not None else None
        
        # Extract title
        title_elem = article.find('.//ArticleTitle')
        title = ''.join(title_elem.itertext()) if title_elem is not None else ""
        
        # Extract abstract
        abstract_parts = []
        for abstract_text in article.findall('.//AbstractText'):
            label = abstract_text.get('Label', '')
            text = ''.join(abstract_text.itertext())
            if label:
                abstract_parts.append(f"{label}: {text}")
            else:
                abstract_parts.append(text)
        abstract = ' '.join(abstract_parts)
        
        # Extract authors
        authors = []
        for author in article.findall('.//Author'):
            last_name = author.findtext('LastName', '')
            fore_name = author.findtext('ForeName', '')
            if last_name:
                full_name = f"{fore_name} {last_name}".strip()
                authors.append(full_name)
        
        # Extract journal
        journal_elem = article.find('.//Journal/Title')
        journal = journal_elem.text if journal_elem is not None else ""
        
        # Extract publication date
        pub_date = article.find('.//Journal/JournalIssue/PubDate')
        publication_date = self._extract_date(pub_date) if pub_date is not None else None
        
        # Extract DOI and PMC ID
        doi = None
        pmc_id = None
        for article_id in article_elem.findall('.//ArticleId'):
            id_type = article_id.get('IdType', '')
            if id_type == 'doi':
                doi = article_id.text
            elif id_type == 'pmc':
                pmc_id = article_id.text
        
        # Extract MeSH terms
        mesh_terms = []
        for mesh in medline.findall('.//MeshHeading/DescriptorName'):
            mesh_terms.append(mesh.text)
        
        # Extract keywords
        keywords = []
        for keyword in medline.findall('.//Keyword'):
            keywords.append(keyword.text)
        
        # Extract publication types
        publication_types = []
        for pub_type in article.findall('.//PublicationTypeList/PublicationType'):
            publication_types.append(pub_type.text)
        
        # Build URL
        url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else ""
        
        # PDF URL (via PMC if available)
        pdf_url = None
        if pmc_id:
            pdf_url = f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmc_id}/pdf/"
        
        return Paper(
            pubmed_id=pmid,
            doi=doi,
            pmc_id=pmc_id,
            title=title,
            abstract=abstract,
            authors=authors,
            journal=journal,
            publication_date=publication_date,
            publication_type=publication_types,
            keywords=keywords,
            mesh_terms=mesh_terms,
            url=url,
            pdf_url=pdf_url,
            source='PubMed'
        )
    
    def _extract_date(self, pub_date_elem: ET.Element) -> Optional[str]:
        """
        Extract publication date from PubDate element.
        
        Args:
            pub_date_elem: XML element containing publication date
            
        Returns:
            ISO format date string or None
        """
        year = pub_date_elem.findtext('Year', '')
        month = pub_date_elem.findtext('Month', '01')
        day = pub_date_elem.findtext('Day', '01')
        
        # Convert month name to number if needed
        month_map = {
            'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04',
            'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08',
            'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'
        }
        month = month_map.get(month, month)
        
        if year:
            try:
                # Pad month and day with zeros
                month = month.zfill(2)
                day = day.zfill(2)
                return f"{year}-{month}-{day}"
            except:
                return year
        
        return None
    
    def get_paper_by_id(self, paper_id: str) -> Paper:
        """
        Retrieve a specific paper by PMID.
        
        Args:
            paper_id: PubMed ID
            
        Returns:
            Paper object
        """
        papers = self._fetch_papers_batch([paper_id])
        if papers:
            return papers[0]
        else:
            raise ValueError(f"Paper with PMID {paper_id} not found")

