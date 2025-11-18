"""Citation and bibliography management."""
from typing import List
from models import Paper
from datetime import datetime


class CitationManager:
    """Generate citations and bibliographies in various formats."""
    
    @staticmethod
    def format_apa(paper: Paper) -> str:
        """Format paper citation in APA style."""
        parts = []
        
        # Authors
        if paper.authors:
            if len(paper.authors) == 1:
                parts.append(f"{paper.authors[0]}")
            elif len(paper.authors) <= 7:
                authors_str = ", ".join(paper.authors[:-1])
                authors_str += f", & {paper.authors[-1]}"
                parts.append(authors_str)
            else:
                authors_str = ", ".join(paper.authors[:6])
                authors_str += ", ... " + paper.authors[-1]
                parts.append(authors_str)
        
        # Year
        if paper.publication_date:
            year = paper.publication_date.split('-')[0]
            parts.append(f"({year})")
        
        # Title
        if paper.title:
            parts.append(f"{paper.title}.")
        
        # Journal
        if paper.journal:
            journal_part = f"*{paper.journal}*"
            parts.append(journal_part)
        
        # DOI
        if paper.doi:
            parts.append(f"https://doi.org/{paper.doi}")
        
        return ". ".join(parts)
    
    @staticmethod
    def format_mla(paper: Paper) -> str:
        """Format paper citation in MLA style."""
        parts = []
        
        # Authors (Last, First)
        if paper.authors:
            if len(paper.authors) == 1:
                parts.append(f"{paper.authors[0]}")
            else:
                parts.append(f"{paper.authors[0]}, et al")
        
        # Title in quotes
        if paper.title:
            parts.append(f'"{paper.title}."')
        
        # Journal in italics
        if paper.journal:
            parts.append(f"*{paper.journal}*,")
        
        # Date
        if paper.publication_date:
            parts.append(f"{paper.publication_date}.")
        
        # DOI or URL
        if paper.doi:
            parts.append(f"doi:{paper.doi}")
        elif paper.url:
            parts.append(paper.url)
        
        return " ".join(parts)
    
    @staticmethod
    def format_chicago(paper: Paper) -> str:
        """Format paper citation in Chicago style."""
        parts = []
        
        # Authors
        if paper.authors:
            if len(paper.authors) == 1:
                parts.append(f"{paper.authors[0]}.")
            else:
                parts.append(f"{paper.authors[0]}, et al.")
        
        # Title in quotes
        if paper.title:
            parts.append(f'"{paper.title}."')
        
        # Journal in italics
        if paper.journal:
            parts.append(f"*{paper.journal}*")
        
        # Date
        if paper.publication_date:
            parts.append(f"({paper.publication_date}).")
        
        # DOI
        if paper.doi:
            parts.append(f"https://doi.org/{paper.doi}.")
        
        return " ".join(parts)
    
    @staticmethod
    def format_vancouver(paper: Paper) -> str:
        """Format paper citation in Vancouver style (numbered)."""
        parts = []
        
        # Authors (surname initials)
        if paper.authors:
            if len(paper.authors) <= 6:
                author_str = ", ".join(paper.authors)
                parts.append(f"{author_str}.")
            else:
                author_str = ", ".join(paper.authors[:6])
                parts.append(f"{author_str}, et al.")
        
        # Title
        if paper.title:
            parts.append(f"{paper.title}.")
        
        # Journal abbreviation
        if paper.journal:
            parts.append(f"{paper.journal}.")
        
        # Year and other details
        if paper.publication_date:
            year = paper.publication_date.split('-')[0]
            parts.append(f"{year}.")
        
        # PMID or DOI
        if paper.pubmed_id:
            parts.append(f"PMID: {paper.pubmed_id}.")
        elif paper.doi:
            parts.append(f"doi: {paper.doi}.")
        
        return " ".join(parts)
    
    @staticmethod
    def generate_bibliography(papers: List[Paper], style: str = "APA") -> str:
        """Generate a complete bibliography."""
        citations = []
        
        for i, paper in enumerate(papers, 1):
            if style.upper() == "APA":
                citation = CitationManager.format_apa(paper)
            elif style.upper() == "MLA":
                citation = CitationManager.format_mla(paper)
            elif style.upper() == "CHICAGO":
                citation = CitationManager.format_chicago(paper)
            elif style.upper() == "VANCOUVER":
                citation = f"{i}. " + CitationManager.format_vancouver(paper)
            else:
                citation = CitationManager.format_apa(paper)
            
            citations.append(citation)
        
        return "\n\n".join(citations)
    
    @staticmethod
    def generate_in_text_citation(paper: Paper, style: str = "APA") -> str:
        """Generate in-text citation."""
        if style.upper() == "APA":
            if paper.authors and paper.publication_date:
                author = paper.authors[0].split()[-1] if paper.authors else "Unknown"
                year = paper.publication_date.split('-')[0]
                if len(paper.authors) == 1:
                    return f"({author}, {year})"
                elif len(paper.authors) == 2:
                    author2 = paper.authors[1].split()[-1]
                    return f"({author} & {author2}, {year})"
                else:
                    return f"({author} et al., {year})"
        
        elif style.upper() == "MLA":
            if paper.authors:
                author = paper.authors[0].split()[-1] if paper.authors else "Unknown"
                return f"({author})"
        
        return "(Author, Year)"

