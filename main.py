#!/usr/bin/env python3
"""
Medical Paper Finder - Main CLI Interface

A comprehensive tool for scraping medical papers from multiple sources.
"""

import argparse
import sys
from typing import List

from scrapers import PubMedScraper, BioRxivScraper, MedRxivScraper
from models import Paper
from storage import PaperStorage
import config


def search_pubmed(query: str, max_results: int) -> List[Paper]:
    """Search PubMed for papers."""
    scraper = PubMedScraper()
    return scraper.search(query, max_results)


def search_biorxiv(query: str, max_results: int, start_date: str = None, 
                   end_date: str = None) -> List[Paper]:
    """Search bioRxiv for papers."""
    scraper = BioRxivScraper()
    return scraper.search(query, max_results, start_date, end_date)


def search_medrxiv(query: str, max_results: int, start_date: str = None,
                   end_date: str = None) -> List[Paper]:
    """Search medRxiv for papers."""
    scraper = MedRxivScraper()
    return scraper.search(query, max_results, start_date, end_date)


def search_all_sources(query: str, max_results: int, start_date: str = None,
                       end_date: str = None) -> List[Paper]:
    """Search all available sources."""
    print("=" * 80)
    print("Searching all sources...")
    print("=" * 80)
    
    all_papers = []
    
    # PubMed
    print("\n[1/3] Searching PubMed...")
    try:
        pubmed_papers = search_pubmed(query, max_results)
        all_papers.extend(pubmed_papers)
        print(f"✓ Found {len(pubmed_papers)} papers from PubMed")
    except Exception as e:
        print(f"✗ Error searching PubMed: {e}")
    
    # bioRxiv
    print("\n[2/3] Searching bioRxiv...")
    try:
        biorxiv_papers = search_biorxiv(query, max_results, start_date, end_date)
        all_papers.extend(biorxiv_papers)
        print(f"✓ Found {len(biorxiv_papers)} papers from bioRxiv")
    except Exception as e:
        print(f"✗ Error searching bioRxiv: {e}")
    
    # medRxiv
    print("\n[3/3] Searching medRxiv...")
    try:
        medrxiv_papers = search_medrxiv(query, max_results, start_date, end_date)
        all_papers.extend(medrxiv_papers)
        print(f"✓ Found {len(medrxiv_papers)} papers from medRxiv")
    except Exception as e:
        print(f"✗ Error searching medRxiv: {e}")
    
    print("\n" + "=" * 80)
    print(f"Total papers found: {len(all_papers)}")
    print("=" * 80)
    
    return all_papers


def display_papers(papers: List[Paper], limit: int = 10):
    """Display papers in a readable format."""
    if not papers:
        print("\nNo papers to display.")
        return
    
    print(f"\nDisplaying {min(limit, len(papers))} of {len(papers)} papers:\n")
    
    for i, paper in enumerate(papers[:limit], 1):
        print(f"\n{'─' * 80}")
        print(f"[{i}] {paper.title}")
        print(f"{'─' * 80}")
        
        if paper.authors:
            authors_str = ', '.join(paper.authors[:3])
            if len(paper.authors) > 3:
                authors_str += f" et al. ({len(paper.authors)} total)"
            print(f"Authors: {authors_str}")
        
        if paper.journal:
            print(f"Journal: {paper.journal}")
        
        if paper.publication_date:
            print(f"Date: {paper.publication_date}")
        
        if paper.source:
            print(f"Source: {paper.source}")
        
        if paper.doi:
            print(f"DOI: {paper.doi}")
        
        if paper.pubmed_id:
            print(f"PMID: {paper.pubmed_id}")
        
        if paper.url:
            print(f"URL: {paper.url}")
        
        if paper.abstract:
            abstract_preview = paper.abstract[:300]
            if len(paper.abstract) > 300:
                abstract_preview += "..."
            print(f"\nAbstract: {abstract_preview}")
    
    if len(papers) > limit:
        print(f"\n... and {len(papers) - limit} more papers")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Medical Paper Finder - Scrape medical papers from multiple sources',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Search PubMed for COVID-19 papers
  python main.py --source pubmed --query "COVID-19 vaccine" --max-results 50

  # Search all sources for cancer research
  python main.py --source all --query "cancer immunotherapy" --max-results 100

  # Search bioRxiv for recent neuroscience papers
  python main.py --source biorxiv --query "neuroscience" --start-date 2024-01-01

  # Export results as CSV
  python main.py --source pubmed --query "diabetes" --format csv

For more information, see README.md
        """
    )
    
    # Required arguments
    parser.add_argument(
        '--query', '-q',
        type=str,
        required=True,
        help='Search query (supports source-specific syntax)'
    )
    
    # Source selection
    parser.add_argument(
        '--source', '-s',
        type=str,
        choices=['pubmed', 'biorxiv', 'medrxiv', 'all'],
        default='all',
        help='Data source to search (default: all)'
    )
    
    # Optional arguments
    parser.add_argument(
        '--max-results', '-n',
        type=int,
        default=config.DEFAULT_RESULTS_LIMIT,
        help=f'Maximum number of results per source (default: {config.DEFAULT_RESULTS_LIMIT})'
    )
    
    parser.add_argument(
        '--start-date',
        type=str,
        help='Start date for date range (YYYY-MM-DD, for bioRxiv/medRxiv)'
    )
    
    parser.add_argument(
        '--end-date',
        type=str,
        help='End date for date range (YYYY-MM-DD, for bioRxiv/medRxiv)'
    )
    
    # Output options
    parser.add_argument(
        '--format', '-f',
        type=str,
        choices=['json', 'csv', 'bibtex', 'all'],
        default='json',
        help='Output format (default: json)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output filename (default: auto-generated with timestamp)'
    )
    
    parser.add_argument(
        '--no-save',
        action='store_true',
        help='Do not save results to file (only display)'
    )
    
    parser.add_argument(
        '--display-limit',
        type=int,
        default=10,
        help='Number of papers to display in console (default: 10)'
    )
    
    args = parser.parse_args()
    
    # Validate date arguments
    if args.start_date or args.end_date:
        if args.source == 'pubmed':
            print("Warning: Date range filtering is not available for PubMed source.")
            print("Use PubMed query syntax instead (e.g., 'query[MeSH] AND 2024[pdat]')")
    
    # Perform search
    print(f"\nQuery: {args.query}")
    print(f"Source: {args.source}")
    print(f"Max results per source: {args.max_results}\n")
    
    try:
        if args.source == 'pubmed':
            papers = search_pubmed(args.query, args.max_results)
        elif args.source == 'biorxiv':
            papers = search_biorxiv(args.query, args.max_results, 
                                   args.start_date, args.end_date)
        elif args.source == 'medrxiv':
            papers = search_medrxiv(args.query, args.max_results,
                                   args.start_date, args.end_date)
        else:  # all
            papers = search_all_sources(args.query, args.max_results,
                                       args.start_date, args.end_date)
        
        # Display results
        display_papers(papers, args.display_limit)
        
        # Save results
        if not args.no_save and papers:
            storage = PaperStorage()
            
            print("\nSaving results...")
            
            if args.format == 'json' or args.format == 'all':
                storage.save_as_json(papers, args.output)
            
            if args.format == 'csv' or args.format == 'all':
                csv_filename = args.output.replace('.json', '.csv') if args.output else None
                storage.save_as_csv(papers, csv_filename)
            
            if args.format == 'bibtex' or args.format == 'all':
                bib_filename = args.output.replace('.json', '.bib') if args.output else None
                storage.save_as_bibtex(papers, bib_filename)
        
        print("\n✓ Search completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\nSearch interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

