"""Extract text from PDF files."""
from pathlib import Path
from typing import Optional, Dict
import re

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False


class PDFExtractor:
    """Extract text from PDF files using multiple methods."""
    
    def __init__(self):
        """Initialize PDF extractor."""
        if not PDFPLUMBER_AVAILABLE and not PYPDF2_AVAILABLE:
            raise ImportError(
                "No PDF library available. Install pdfplumber or PyPDF2:\n"
                "pip install pdfplumber PyPDF2"
            )
    
    def extract_text(self, pdf_path: Path, method: str = 'auto') -> Optional[str]:
        """
        Extract text from a PDF file.
        
        Args:
            pdf_path: Path to PDF file
            method: Extraction method ('auto', 'pdfplumber', 'pypdf2')
            
        Returns:
            Extracted text or None if failed
        """
        if not pdf_path.exists():
            print(f"PDF not found: {pdf_path}")
            return None
        
        # Try pdfplumber first (usually better quality)
        if method in ('auto', 'pdfplumber') and PDFPLUMBER_AVAILABLE:
            text = self._extract_with_pdfplumber(pdf_path)
            if text and len(text.strip()) > 100:  # Minimum meaningful content
                return text
        
        # Fall back to PyPDF2
        if method in ('auto', 'pypdf2') and PYPDF2_AVAILABLE:
            text = self._extract_with_pypdf2(pdf_path)
            if text:
                return text
        
        return None
    
    def _extract_with_pdfplumber(self, pdf_path: Path) -> Optional[str]:
        """Extract text using pdfplumber (better quality)."""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text_parts = []
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
                
                return '\n\n'.join(text_parts)
        except Exception as e:
            print(f"  pdfplumber extraction failed: {e}")
            return None
    
    def _extract_with_pypdf2(self, pdf_path: Path) -> Optional[str]:
        """Extract text using PyPDF2 (fallback method)."""
        try:
            with open(pdf_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                text_parts = []
                
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
                
                return '\n\n'.join(text_parts)
        except Exception as e:
            print(f"  PyPDF2 extraction failed: {e}")
            return None
    
    def extract_sections(self, pdf_path: Path) -> Dict[str, str]:
        """
        Extract text and attempt to identify sections (abstract, methods, etc).
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary with section names as keys and text as values
        """
        text = self.extract_text(pdf_path)
        if not text:
            return {}
        
        sections = {'full_text': text}
        
        # Common section headers in academic papers
        section_patterns = {
            'abstract': r'(?i)\n\s*abstract\s*\n',
            'introduction': r'(?i)\n\s*(?:1\.?\s*)?introduction\s*\n',
            'methods': r'(?i)\n\s*(?:\d+\.?\s*)?(?:materials?\s+and\s+)?methods?\s*\n',
            'results': r'(?i)\n\s*(?:\d+\.?\s*)?results?\s*\n',
            'discussion': r'(?i)\n\s*(?:\d+\.?\s*)?discussion\s*\n',
            'conclusion': r'(?i)\n\s*(?:\d+\.?\s*)?conclusions?\s*\n',
            'references': r'(?i)\n\s*(?:\d+\.?\s*)?references?\s*\n',
        }
        
        # Try to find sections
        for section_name, pattern in section_patterns.items():
            match = re.search(pattern, text)
            if match:
                start = match.end()
                
                # Find the next section
                remaining_text = text[start:]
                next_section = None
                min_pos = len(remaining_text)
                
                for other_pattern in section_patterns.values():
                    other_match = re.search(other_pattern, remaining_text)
                    if other_match and other_match.start() < min_pos:
                        min_pos = other_match.start()
                        next_section = other_match.start()
                
                if next_section:
                    section_text = remaining_text[:next_section]
                else:
                    section_text = remaining_text
                
                sections[section_name] = section_text.strip()
        
        return sections
    
    def clean_text(self, text: str) -> str:
        """
        Clean extracted text by removing artifacts.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page numbers (common patterns)
        text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
        
        # Remove common PDF artifacts
        text = re.sub(r'[^\x00-\x7F]+', ' ', text)  # Remove non-ASCII
        
        # Normalize line breaks
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove multiple consecutive newlines
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        
        return text.strip()
    
    def get_text_preview(self, text: str, max_length: int = 500) -> str:
        """
        Get a preview of the text.
        
        Args:
            text: Full text
            max_length: Maximum length of preview
            
        Returns:
            Preview text
        """
        if not text:
            return ""
        
        text = self.clean_text(text)
        
        if len(text) <= max_length:
            return text
        
        return text[:max_length] + "..."

