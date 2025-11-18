"""Data models for medical papers."""
from dataclasses import dataclass, asdict
from typing import List, Optional
from datetime import datetime
import json


@dataclass
class Paper:
    """Represents a medical/scientific paper."""
    
    # Identifiers
    pubmed_id: Optional[str] = None
    doi: Optional[str] = None
    pmc_id: Optional[str] = None
    
    # Basic information
    title: str = ""
    abstract: str = ""
    authors: List[str] = None
    
    # Publication details
    journal: str = ""
    publication_date: Optional[str] = None
    publication_type: List[str] = None
    
    # Keywords and classifications
    keywords: List[str] = None
    mesh_terms: List[str] = None
    
    # Links
    url: str = ""
    pdf_url: Optional[str] = None
    
    # Source
    source: str = ""  # e.g., 'PubMed', 'bioRxiv', 'medRxiv'
    
    # Metadata
    scraped_at: str = None
    
    def __post_init__(self):
        """Initialize mutable default values."""
        if self.authors is None:
            self.authors = []
        if self.publication_type is None:
            self.publication_type = []
        if self.keywords is None:
            self.keywords = []
        if self.mesh_terms is None:
            self.mesh_terms = []
        if self.scraped_at is None:
            self.scraped_at = datetime.now().isoformat()
    
    def to_dict(self):
        """Convert to dictionary."""
        return asdict(self)
    
    def to_json(self):
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create Paper instance from dictionary."""
        return cls(**data)

