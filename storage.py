"""Storage and export functionality for scraped papers."""
import json
import csv
from pathlib import Path
from typing import List
from datetime import datetime

from models import Paper
import config


class PaperStorage:
    """Handle storage and export of papers in various formats."""
    
    def __init__(self, output_dir: Path = None):
        """
        Initialize storage handler.
        
        Args:
            output_dir: Directory to save files (default: config.OUTPUT_DIR)
        """
        self.output_dir = output_dir or config.OUTPUT_DIR
        self.output_dir.mkdir(exist_ok=True, parents=True)
    
    def save_as_json(self, papers: List[Paper], filename: str = None) -> Path:
        """
        Save papers as JSON file.
        
        Args:
            papers: List of Paper objects
            filename: Output filename (default: auto-generated with timestamp)
            
        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"papers_{timestamp}.json"
        
        filepath = self.output_dir / filename
        
        paper_dicts = [paper.to_dict() for paper in papers]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(paper_dicts, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(papers)} papers to {filepath}")
        return filepath
    
    def save_as_csv(self, papers: List[Paper], filename: str = None) -> Path:
        """
        Save papers as CSV file.
        
        Args:
            papers: List of Paper objects
            filename: Output filename (default: auto-generated with timestamp)
            
        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"papers_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        if not papers:
            print("No papers to save.")
            return filepath
        
        # Define CSV columns
        columns = [
            'pubmed_id', 'doi', 'pmc_id', 'title', 'abstract',
            'authors', 'journal', 'publication_date', 'publication_type',
            'keywords', 'mesh_terms', 'url', 'pdf_url', 'source', 'scraped_at'
        ]
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            
            for paper in papers:
                paper_dict = paper.to_dict()
                # Convert lists to strings
                for key in ['authors', 'publication_type', 'keywords', 'mesh_terms']:
                    if isinstance(paper_dict.get(key), list):
                        paper_dict[key] = '; '.join(paper_dict[key])
                
                writer.writerow(paper_dict)
        
        print(f"Saved {len(papers)} papers to {filepath}")
        return filepath
    
    def save_as_bibtex(self, papers: List[Paper], filename: str = None) -> Path:
        """
        Save papers as BibTeX file.
        
        Args:
            papers: List of Paper objects
            filename: Output filename (default: auto-generated with timestamp)
            
        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"papers_{timestamp}.bib"
        
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for i, paper in enumerate(papers, 1):
                bibtex_entry = self._paper_to_bibtex(paper, cite_key=f"paper{i}")
                f.write(bibtex_entry + "\n\n")
        
        print(f"Saved {len(papers)} papers to {filepath}")
        return filepath
    
    def _paper_to_bibtex(self, paper: Paper, cite_key: str) -> str:
        """
        Convert a Paper object to BibTeX format.
        
        Args:
            paper: Paper object
            cite_key: Citation key for the entry
            
        Returns:
            BibTeX entry as string
        """
        # Determine entry type
        entry_type = 'article'
        if paper.publication_type and 'Preprint' in paper.publication_type:
            entry_type = 'unpublished'
        
        lines = [f"@{entry_type}{{{cite_key},"]
        
        # Add fields
        if paper.title:
            lines.append(f'  title = {{{paper.title}}},')
        
        if paper.authors:
            authors_str = ' and '.join(paper.authors)
            lines.append(f'  author = {{{authors_str}}},')
        
        if paper.journal:
            lines.append(f'  journal = {{{paper.journal}}},')
        
        if paper.publication_date:
            year = paper.publication_date.split('-')[0]
            lines.append(f'  year = {{{year}}},')
        
        if paper.doi:
            lines.append(f'  doi = {{{paper.doi}}},')
        
        if paper.pubmed_id:
            lines.append(f'  pmid = {{{paper.pubmed_id}}},')
        
        if paper.url:
            lines.append(f'  url = {{{paper.url}}},')
        
        if paper.abstract:
            # Escape special BibTeX characters
            abstract = paper.abstract.replace('{', '\\{').replace('}', '\\}')
            lines.append(f'  abstract = {{{abstract}}},')
        
        lines.append('}')
        
        return '\n'.join(lines)
    
    def load_from_json(self, filepath: Path) -> List[Paper]:
        """
        Load papers from JSON file.
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            List of Paper objects
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            paper_dicts = json.load(f)
        
        papers = [Paper.from_dict(pd) for pd in paper_dicts]
        print(f"Loaded {len(papers)} papers from {filepath}")
        
        return papers

