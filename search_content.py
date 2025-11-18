#!/usr/bin/env python3
"""
Content Search Tool - Search through PDF content for keywords

This tool allows you to search INSIDE the actual PDF content of papers,
not just their metadata. Perfect for finding specific information in research papers.
"""

import argparse
import sys
import json
from pathlib import Path

from scrapers import PubMedScraper, BioRxivScraper, MedRxivScraper
from storage import PaperStorage
from content_searcher import ContentSearcher
import config


def load_papers_from_file(filepath: str):
    """Load papers from a saved JSON file."""
    storage = PaperStorage()
    return storage.load_from_json(Path(filepath))


def display_matches(matches, max_display=10, show_context=True):
    """Display search matches in a readable format."""
    if not matches:
        print("\n❌ No matches found.")
        print("\nTips:")
        print("  - Try different keywords")
        print("  - Make sure PDFs are available for the papers")
        print("  - Use broader search terms")
        return
    
    print(f"\n{'='*80}")
    print(f"Found {len(matches)} papers with matching content")
    print(f"{'='*80}")
    
    for i, match in enumerate(matches[:max_display], 1):
        paper = match.paper
        
        print(f"\n[{i}] Score: {match.score:.1f} | Matches: {len(match.matches)}")
        print(f"{'─'*80}")
        print(f"Title: {paper.title}")
        
        if paper.authors:
            authors_str = ', '.join(paper.authors[:3])
            if len(paper.authors) > 3:
                authors_str += f" et al."
            print(f"Authors: {authors_str}")
        
        if paper.journal:
            print(f"Journal: {paper.journal}")
        
        if paper.publication_date:
            print(f"Date: {paper.publication_date}")
        
        if paper.doi:
            print(f"DOI: {paper.doi}")
        
        if paper.pubmed_id:
            print(f"PMID: {paper.pubmed_id}")
        
        if match.pdf_path:
            print(f"PDF: {match.pdf_path}")
        
        if show_context and match.matches:
            print(f"\n📍 Key Matches:")
            for j, m in enumerate(match.matches[:3], 1):
                print(f"\n  [{j}] Keyword: '{m['keyword']}'")
                # Highlight the keyword in context
                context = m['context']
                keyword = m['keyword']
                # Simple highlighting
                context_highlighted = context.replace(
                    m['match_text'],
                    f"**{m['match_text']}**"
                )
                print(f"  Context: {context_highlighted}")
            
            if len(match.matches) > 3:
                print(f"\n  ... and {len(match.matches) - 3} more matches")
    
    if len(matches) > max_display:
        print(f"\n... and {len(matches) - max_display} more papers")
    
    print(f"\n{'='*80}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Search PDF Content - Find specific information inside research papers',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  
  # Search for keywords in papers from a previous search
  python search_content.py --input data/papers_*.json --keywords "CRISPR" "gene editing"
  
  # Search PubMed papers and look for specific content
  python search_content.py --query "diabetes treatment" --source pubmed --max-results 20 \\
      --keywords "insulin" "glucose" "hemoglobin A1c"
  
  # Search for a specific phrase
  python search_content.py --input data/papers_*.json --keywords "machine learning algorithm"
  
  # Search and save results
  python search_content.py --input data/papers_*.json --keywords "COVID-19" "vaccine efficacy" \\
      --output covid_vaccine_results.json
  
  # Search with more context
  python search_content.py --input data/papers_*.json --keywords "side effects" \\
      --context 300 --max-matches 10

Tips:
  - PDFs must be available (will auto-download if possible)
  - Use specific keywords for better results
  - Multiple keywords find papers mentioning ANY of them
  - Results are ranked by relevance
        """
    )
    
    # Input source
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        '--input', '-i',
        type=str,
        help='Load papers from JSON file (e.g., data/papers_*.json)'
    )
    input_group.add_argument(
        '--query', '-q',
        type=str,
        help='Search query to fetch new papers'
    )
    
    # Search papers options (if using --query)
    parser.add_argument(
        '--source', '-s',
        type=str,
        choices=['pubmed', 'biorxiv', 'medrxiv', 'all'],
        default='pubmed',
        help='Data source (only used with --query)'
    )
    
    parser.add_argument(
        '--max-results', '-n',
        type=int,
        default=50,
        help='Maximum papers to fetch (only used with --query)'
    )
    
    # Content search options
    parser.add_argument(
        '--keywords', '-k',
        nargs='+',
        required=True,
        help='Keywords to search for in PDF content'
    )
    
    parser.add_argument(
        '--context',
        type=int,
        default=200,
        help='Characters of context around each match (default: 200)'
    )
    
    parser.add_argument(
        '--max-matches',
        type=int,
        default=5,
        help='Maximum matches to show per paper (default: 5)'
    )
    
    parser.add_argument(
        '--no-download',
        action='store_true',
        help='Do not download PDFs (only search existing ones)'
    )
    
    # Output options
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Save matching papers to JSON file'
    )
    
    parser.add_argument(
        '--display-limit',
        type=int,
        default=10,
        help='Number of results to display (default: 10)'
    )
    
    parser.add_argument(
        '--no-context',
        action='store_true',
        help='Do not show context snippets (just list papers)'
    )
    
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show search statistics'
    )
    
    args = parser.parse_args()
    
    try:
        # Load or fetch papers
        if args.input:
            print(f"Loading papers from: {args.input}")
            papers = load_papers_from_file(args.input)
            print(f"Loaded {len(papers)} papers")
        else:
            print(f"Fetching papers from {args.source}...")
            print(f"Query: {args.query}")
            
            if args.source == 'pubmed':
                scraper = PubMedScraper()
                papers = scraper.search(args.query, args.max_results)
            elif args.source == 'biorxiv':
                scraper = BioRxivScraper()
                papers = scraper.search(args.query, args.max_results)
            elif args.source == 'medrxiv':
                scraper = MedRxivScraper()
                papers = scraper.search(args.query, args.max_results)
            else:  # all
                print("Note: Searching 'all' sources. This may take a while...")
                all_papers = []
                for source, scraper_class in [
                    ('PubMed', PubMedScraper),
                    ('bioRxiv', BioRxivScraper),
                    ('medRxiv', MedRxivScraper)
                ]:
                    print(f"\nSearching {source}...")
                    scraper = scraper_class()
                    source_papers = scraper.search(args.query, args.max_results)
                    all_papers.extend(source_papers)
                papers = all_papers
            
            print(f"Fetched {len(papers)} papers")
        
        if not papers:
            print("\n❌ No papers found.")
            return 1
        
        # Search content
        searcher = ContentSearcher()
        matches = searcher.search_papers(
            papers=papers,
            keywords=args.keywords,
            context_length=args.context,
            max_matches_per_paper=args.max_matches,
            download_pdfs=not args.no_download
        )
        
        # Display results
        display_matches(
            matches,
            max_display=args.display_limit,
            show_context=not args.no_context
        )
        
        # Show statistics
        if args.stats:
            stats = searcher.get_statistics(matches)
            print(f"\n📊 Search Statistics:")
            print(f"  Total papers with matches: {stats['total_papers']}")
            print(f"  Total keyword matches: {stats['total_matches']}")
            print(f"  Average relevance score: {stats['avg_score']:.2f}")
            if stats['top_keywords']:
                print(f"  Most common keywords:")
                for keyword, count in stats['top_keywords'][:5]:
                    print(f"    - '{keyword}': {count} matches")
        
        # Save results
        if args.output:
            matching_papers = [m.paper for m in matches]
            storage = PaperStorage()
            storage.save_as_json(matching_papers, args.output)
            print(f"\n💾 Saved {len(matching_papers)} matching papers to {args.output}")
        
        print(f"\n✓ Content search completed!")
        return 0
        
    except KeyboardInterrupt:
        print("\n\nSearch interrupted by user.")
        return 0
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

