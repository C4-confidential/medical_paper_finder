"""Search through PDF content for keywords and relevant passages."""
import re
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
import math

from models import Paper
from pdf_extractor import PDFExtractor
from pdf_downloader import PDFDownloader


class ContentMatch:
    """Represents a content match in a paper."""
    
    def __init__(self, paper: Paper, score: float, matches: List[Dict], 
                 pdf_path: Optional[Path] = None):
        """
        Initialize content match.
        
        Args:
            paper: Paper object
            score: Relevance score
            matches: List of match dictionaries with context
            pdf_path: Path to PDF file
        """
        self.paper = paper
        self.score = score
        self.matches = matches
        self.pdf_path = pdf_path
    
    def __repr__(self):
        return f"ContentMatch(paper='{self.paper.title[:50]}...', score={self.score:.2f}, matches={len(self.matches)})"


class ContentSearcher:
    """Search through paper PDFs for specific content."""
    
    def __init__(self, pdf_dir: Path = None):
        """
        Initialize content searcher.
        
        Args:
            pdf_dir: Directory containing PDFs
        """
        self.extractor = PDFExtractor()
        self.downloader = PDFDownloader(pdf_dir)
        self.pdf_dir = self.downloader.output_dir
    
    def search_papers(self, papers: List[Paper], keywords: List[str],
                     context_length: int = 200, max_matches_per_paper: int = 5,
                     download_pdfs: bool = True) -> List[ContentMatch]:
        """
        Search through papers for keywords.
        
        Args:
            papers: List of Paper objects
            keywords: List of keywords to search for
            context_length: Characters of context around each match
            max_matches_per_paper: Maximum matches to return per paper
            download_pdfs: Whether to download PDFs if not present
            
        Returns:
            List of ContentMatch objects, sorted by relevance
        """
        print(f"\nSearching {len(papers)} papers for keywords: {', '.join(keywords)}")
        
        # Download PDFs if needed
        if download_pdfs:
            print("\nChecking for PDFs...")
            self.downloader.download_papers(papers, delay=0.5)
        
        matches = []
        
        print("\nSearching content...")
        for paper in papers:
            pdf_path = self.downloader.get_pdf_path(paper)
            
            if not pdf_path:
                continue
            
            # Extract text
            text = self.extractor.extract_text(pdf_path)
            if not text:
                continue
            
            # Search for keywords
            paper_matches = self._search_text(text, keywords, context_length, max_matches_per_paper)
            
            if paper_matches:
                # Calculate relevance score
                score = self._calculate_score(text, keywords, paper_matches)
                
                match = ContentMatch(
                    paper=paper,
                    score=score,
                    matches=paper_matches,
                    pdf_path=pdf_path
                )
                matches.append(match)
        
        # Sort by score
        matches.sort(key=lambda x: x.score, reverse=True)
        
        print(f"\nFound matches in {len(matches)} papers")
        
        return matches
    
    def _search_text(self, text: str, keywords: List[str], 
                    context_length: int, max_matches: int) -> List[Dict]:
        """
        Search text for keywords and extract context.
        
        Args:
            text: Full text to search
            keywords: Keywords to find
            context_length: Characters of context
            max_matches: Maximum matches to return
            
        Returns:
            List of match dictionaries
        """
        matches = []
        text_lower = text.lower()
        
        # Find all matches for all keywords
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Find all occurrences
            start = 0
            while True:
                pos = text_lower.find(keyword_lower, start)
                if pos == -1:
                    break
                
                # Extract context
                context_start = max(0, pos - context_length // 2)
                context_end = min(len(text), pos + len(keyword) + context_length // 2)
                
                context = text[context_start:context_end]
                
                # Add ellipsis if truncated
                if context_start > 0:
                    context = "..." + context
                if context_end < len(text):
                    context = context + "..."
                
                matches.append({
                    'keyword': keyword,
                    'position': pos,
                    'context': context,
                    'match_text': text[pos:pos+len(keyword)]
                })
                
                start = pos + 1
                
                if len(matches) >= max_matches * len(keywords):
                    break
            
            if len(matches) >= max_matches * len(keywords):
                break
        
        # Sort by position and limit
        matches.sort(key=lambda x: x['position'])
        return matches[:max_matches]
    
    def _calculate_score(self, text: str, keywords: List[str], 
                        matches: List[Dict]) -> float:
        """
        Calculate relevance score for a paper.
        
        Args:
            text: Full text
            keywords: Keywords
            matches: List of matches
            
        Returns:
            Relevance score
        """
        if not matches:
            return 0.0
        
        score = 0.0
        text_lower = text.lower()
        
        # Term frequency
        for keyword in keywords:
            count = text_lower.count(keyword.lower())
            # TF-IDF inspired scoring (without IDF component)
            tf = count / max(1, len(text.split()))
            score += math.log(1 + count) * 10
        
        # Bonus for multiple different keywords found
        unique_keywords = len(set(m['keyword'] for m in matches))
        score += unique_keywords * 5
        
        # Bonus for matches in different parts of document
        positions = [m['position'] / len(text) for m in matches]
        position_spread = max(positions) - min(positions) if len(positions) > 1 else 0
        score += position_spread * 10
        
        return score
    
    def search_by_phrase(self, papers: List[Paper], phrase: str,
                        context_length: int = 200) -> List[ContentMatch]:
        """
        Search for an exact phrase in papers.
        
        Args:
            papers: List of Paper objects
            phrase: Exact phrase to search for
            context_length: Characters of context
            
        Returns:
            List of ContentMatch objects
        """
        return self.search_papers(papers, [phrase], context_length)
    
    def search_with_regex(self, papers: List[Paper], pattern: str,
                         context_length: int = 200) -> List[ContentMatch]:
        """
        Search papers using a regular expression.
        
        Args:
            papers: List of Paper objects
            pattern: Regex pattern
            context_length: Characters of context
            
        Returns:
            List of ContentMatch objects
        """
        matches = []
        
        for paper in papers:
            pdf_path = self.downloader.get_pdf_path(paper)
            if not pdf_path:
                continue
            
            text = self.extractor.extract_text(pdf_path)
            if not text:
                continue
            
            # Find regex matches
            paper_matches = []
            for match in re.finditer(pattern, text, re.IGNORECASE):
                pos = match.start()
                matched_text = match.group()
                
                context_start = max(0, pos - context_length // 2)
                context_end = min(len(text), pos + len(matched_text) + context_length // 2)
                
                context = text[context_start:context_end]
                if context_start > 0:
                    context = "..." + context
                if context_end < len(text):
                    context = context + "..."
                
                paper_matches.append({
                    'keyword': pattern,
                    'position': pos,
                    'context': context,
                    'match_text': matched_text
                })
            
            if paper_matches:
                score = len(paper_matches) * 10
                match = ContentMatch(
                    paper=paper,
                    score=score,
                    matches=paper_matches[:5],
                    pdf_path=pdf_path
                )
                matches.append(match)
        
        matches.sort(key=lambda x: x.score, reverse=True)
        return matches
    
    def get_statistics(self, matches: List[ContentMatch]) -> Dict:
        """
        Get statistics about search results.
        
        Args:
            matches: List of ContentMatch objects
            
        Returns:
            Dictionary with statistics
        """
        if not matches:
            return {
                'total_papers': 0,
                'total_matches': 0,
                'avg_score': 0,
                'top_keywords': []
            }
        
        total_matches = sum(len(m.matches) for m in matches)
        avg_score = sum(m.score for m in matches) / len(matches)
        
        # Count keyword frequencies
        keyword_counts = defaultdict(int)
        for match in matches:
            for m in match.matches:
                keyword_counts[m['keyword']] += 1
        
        top_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'total_papers': len(matches),
            'total_matches': total_matches,
            'avg_score': avg_score,
            'top_keywords': top_keywords,
            'score_range': (min(m.score for m in matches), max(m.score for m in matches))
        }

