"""Literature review and synthesis tools."""
from typing import List, Dict
from models import Paper
from collections import defaultdict


class LiteratureReviewAssistant:
    """Tools for analyzing and synthesizing literature."""
    
    @staticmethod
    def extract_key_themes(papers: List[Paper]) -> Dict[str, int]:
        """Extract common themes from paper keywords and MeSH terms."""
        themes = defaultdict(int)
        
        for paper in papers:
            # Count keywords
            if paper.keywords:
                for keyword in paper.keywords:
                    themes[keyword.lower()] += 1
            
            # Count MeSH terms
            if paper.mesh_terms:
                for term in paper.mesh_terms:
                    themes[term.lower()] += 1
        
        # Sort by frequency
        sorted_themes = dict(sorted(themes.items(), key=lambda x: x[1], reverse=True))
        return sorted_themes
    
    @staticmethod
    def group_by_year(papers: List[Paper]) -> Dict[str, List[Paper]]:
        """Group papers by publication year."""
        grouped = defaultdict(list)
        
        for paper in papers:
            if paper.publication_date:
                year = paper.publication_date.split('-')[0]
                grouped[year].append(paper)
        
        return dict(sorted(grouped.items()))
    
    @staticmethod
    def group_by_journal(papers: List[Paper]) -> Dict[str, List[Paper]]:
        """Group papers by journal."""
        grouped = defaultdict(list)
        
        for paper in papers:
            journal = paper.journal or "Unknown"
            grouped[journal].append(paper)
        
        return dict(sorted(grouped.items(), key=lambda x: len(x[1]), reverse=True))
    
    @staticmethod
    def identify_seminal_papers(papers: List[Paper], threshold: int = 5) -> List[Paper]:
        """Identify potentially seminal papers (highly cited, older papers)."""
        # This is a simplified version - in reality you'd need citation data
        # For now, we'll identify older papers with lots of keywords/MeSH terms
        seminal = []
        
        for paper in papers:
            keyword_count = len(paper.keywords or []) + len(paper.mesh_terms or [])
            if keyword_count >= threshold:
                seminal.append(paper)
        
        return seminal
    
    @staticmethod
    def generate_outline(papers: List[Paper], research_question: str = "") -> str:
        """Generate a literature review outline."""
        outline = []
        
        # Introduction
        outline.append("I. INTRODUCTION")
        if research_question:
            outline.append(f"   Research Question: {research_question}")
        outline.append(f"   Overview: Based on {len(papers)} papers")
        outline.append("")
        
        # Thematic sections
        themes = LiteratureReviewAssistant.extract_key_themes(papers)
        top_themes = list(themes.keys())[:5]
        
        outline.append("II. THEMATIC REVIEW")
        for i, theme in enumerate(top_themes, 1):
            outline.append(f"   {chr(64+i)}. {theme.title()}")
            outline.append(f"      - Appears in {themes[theme]} papers")
        outline.append("")
        
        # Chronological overview
        by_year = LiteratureReviewAssistant.group_by_year(papers)
        outline.append("III. CHRONOLOGICAL DEVELOPMENT")
        for year in sorted(by_year.keys(), reverse=True)[:5]:
            outline.append(f"   {year}: {len(by_year[year])} papers")
        outline.append("")
        
        # Methodology
        outline.append("IV. METHODOLOGICAL APPROACHES")
        outline.append("   A. Experimental studies")
        outline.append("   B. Review articles")
        outline.append("   C. Clinical trials")
        outline.append("")
        
        # Key findings
        outline.append("V. KEY FINDINGS AND GAPS")
        outline.append("   A. Consensus findings")
        outline.append("   B. Contradictory results")
        outline.append("   C. Research gaps")
        outline.append("")
        
        # Conclusion
        outline.append("VI. CONCLUSION AND FUTURE DIRECTIONS")
        outline.append("")
        
        return "\n".join(outline)
    
    @staticmethod
    def compare_papers(paper1: Paper, paper2: Paper) -> Dict:
        """Compare two papers side by side."""
        comparison = {
            'titles': {
                'paper1': paper1.title,
                'paper2': paper2.title
            },
            'authors': {
                'paper1': paper1.authors[:3] if paper1.authors else [],
                'paper2': paper2.authors[:3] if paper2.authors else []
            },
            'years': {
                'paper1': paper1.publication_date.split('-')[0] if paper1.publication_date else "Unknown",
                'paper2': paper2.publication_date.split('-')[0] if paper2.publication_date else "Unknown"
            },
            'journals': {
                'paper1': paper1.journal,
                'paper2': paper2.journal
            },
            'keywords': {
                'paper1': paper1.keywords[:5] if paper1.keywords else [],
                'paper2': paper2.keywords[:5] if paper2.keywords else []
            },
            'common_themes': []
        }
        
        # Find common themes
        keywords1 = set((paper1.keywords or []) + (paper1.mesh_terms or []))
        keywords2 = set((paper2.keywords or []) + (paper2.mesh_terms or []))
        comparison['common_themes'] = list(keywords1.intersection(keywords2))
        
        return comparison
    
    @staticmethod
    def generate_summary(papers: List[Paper]) -> str:
        """Generate a brief summary of the literature."""
        if not papers:
            return "No papers to summarize."
        
        summary_parts = []
        
        # Overview
        summary_parts.append(f"LITERATURE SUMMARY")
        summary_parts.append(f"Total Papers: {len(papers)}")
        summary_parts.append("")
        
        # Time span
        years = []
        for paper in papers:
            if paper.publication_date:
                years.append(int(paper.publication_date.split('-')[0]))
        if years:
            summary_parts.append(f"Time Span: {min(years)} - {max(years)}")
        
        # Journals
        journals = set(paper.journal for paper in papers if paper.journal)
        summary_parts.append(f"Number of Journals: {len(journals)}")
        
        # Top themes
        themes = LiteratureReviewAssistant.extract_key_themes(papers)
        top_themes = list(themes.keys())[:10]
        summary_parts.append("")
        summary_parts.append("Top Themes:")
        for theme in top_themes:
            summary_parts.append(f"  - {theme.title()} ({themes[theme]} papers)")
        
        return "\n".join(summary_parts)

