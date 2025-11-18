"""PDF downloader for medical papers."""
import os
import time
from pathlib import Path
from typing import List, Optional
import requests
from tqdm import tqdm

from models import Paper
import config


class PDFDownloader:
    """Download PDFs from paper URLs."""
    
    def __init__(self, output_dir: Path = None):
        """
        Initialize PDF downloader.
        
        Args:
            output_dir: Directory to save PDFs (default: config.OUTPUT_DIR/pdfs)
        """
        if output_dir is None:
            output_dir = config.OUTPUT_DIR / "pdfs"
        
        self.output_dir = output_dir
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
    
    def download_paper(self, paper: Paper, force: bool = False) -> Optional[Path]:
        """
        Download PDF for a single paper.
        
        Args:
            paper: Paper object with pdf_url
            force: Force re-download even if file exists
            
        Returns:
            Path to downloaded PDF or None if failed
        """
        if not paper.pdf_url:
            return None
        
        # Generate filename
        if paper.pubmed_id:
            filename = f"PMID_{paper.pubmed_id}.pdf"
        elif paper.doi:
            # Clean DOI for filename
            clean_doi = paper.doi.replace('/', '_').replace('\\', '_')
            filename = f"DOI_{clean_doi}.pdf"
        else:
            # Use hash of title
            import hashlib
            title_hash = hashlib.md5(paper.title.encode()).hexdigest()[:10]
            filename = f"paper_{title_hash}.pdf"
        
        filepath = self.output_dir / filename
        
        # Check if already exists
        if filepath.exists() and not force:
            return filepath
        
        try:
            # Download PDF
            response = self.session.get(
                paper.pdf_url,
                timeout=30,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Check if response is actually a PDF
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and not response.content.startswith(b'%PDF'):
                print(f"  Warning: URL did not return a PDF for {filename}")
                return None
            
            # Save PDF
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            return filepath
            
        except Exception as e:
            print(f"  Error downloading {filename}: {e}")
            return None
    
    def download_papers(self, papers: List[Paper], max_downloads: int = None,
                       delay: float = 1.0, force: bool = False) -> dict:
        """
        Download PDFs for multiple papers.
        
        Args:
            papers: List of Paper objects
            max_downloads: Maximum number of PDFs to download (None = all)
            delay: Seconds to wait between downloads
            force: Force re-download even if files exist
            
        Returns:
            Dictionary with download statistics and file paths
        """
        papers_with_pdfs = [p for p in papers if p.pdf_url]
        
        if not papers_with_pdfs:
            print("No papers have PDF URLs available.")
            return {'downloaded': 0, 'failed': 0, 'skipped': 0, 'files': []}
        
        if max_downloads:
            papers_with_pdfs = papers_with_pdfs[:max_downloads]
        
        print(f"Downloading {len(papers_with_pdfs)} PDFs...")
        
        downloaded = 0
        failed = 0
        skipped = 0
        files = []
        
        for paper in tqdm(papers_with_pdfs, desc="Downloading PDFs"):
            # Check if exists
            if not force:
                # Generate expected filename to check
                if paper.pubmed_id:
                    filename = f"PMID_{paper.pubmed_id}.pdf"
                elif paper.doi:
                    clean_doi = paper.doi.replace('/', '_').replace('\\', '_')
                    filename = f"DOI_{clean_doi}.pdf"
                else:
                    import hashlib
                    title_hash = hashlib.md5(paper.title.encode()).hexdigest()[:10]
                    filename = f"paper_{title_hash}.pdf"
                
                filepath = self.output_dir / filename
                if filepath.exists():
                    skipped += 1
                    files.append(str(filepath))
                    continue
            
            filepath = self.download_paper(paper, force=force)
            
            if filepath:
                downloaded += 1
                files.append(str(filepath))
            else:
                failed += 1
            
            # Rate limiting
            if delay > 0:
                time.sleep(delay)
        
        stats = {
            'downloaded': downloaded,
            'failed': failed,
            'skipped': skipped,
            'total': len(papers_with_pdfs),
            'files': files
        }
        
        print(f"\nDownload complete:")
        print(f"  ✓ Downloaded: {downloaded}")
        print(f"  ⊘ Skipped (already exists): {skipped}")
        print(f"  ✗ Failed: {failed}")
        
        return stats
    
    def get_pdf_path(self, paper: Paper) -> Optional[Path]:
        """
        Get the path to a paper's PDF if it exists.
        
        Args:
            paper: Paper object
            
        Returns:
            Path to PDF or None if not found
        """
        # Try multiple filename patterns
        patterns = []
        
        if paper.pubmed_id:
            patterns.append(f"PMID_{paper.pubmed_id}.pdf")
        
        if paper.doi:
            clean_doi = paper.doi.replace('/', '_').replace('\\', '_')
            patterns.append(f"DOI_{clean_doi}.pdf")
        
        if paper.title:
            import hashlib
            title_hash = hashlib.md5(paper.title.encode()).hexdigest()[:10]
            patterns.append(f"paper_{title_hash}.pdf")
        
        for pattern in patterns:
            filepath = self.output_dir / pattern
            if filepath.exists():
                return filepath
        
        return None

