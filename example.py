#!/usr/bin/env python3
"""
Example script showing how to use the Medical Paper Finder programmatically.
"""

from scrapers import PubMedScraper, BioRxivScraper, MedRxivScraper
from storage import PaperStorage


def example_pubmed_search():
    """Example: Search PubMed for papers about cancer immunotherapy."""
    print("=" * 80)
    print("Example 1: Searching PubMed for cancer immunotherapy papers")
    print("=" * 80)
    
    scraper = PubMedScraper()
    papers = scraper.search("cancer immunotherapy", max_results=10)
    
    print(f"\nFound {len(papers)} papers")
    
    if papers:
        paper = papers[0]
        print(f"\nFirst paper:")
        print(f"  Title: {paper.title}")
        print(f"  Authors: {', '.join(paper.authors[:3])}")
        print(f"  Journal: {paper.journal}")
        print(f"  PMID: {paper.pubmed_id}")
        print(f"  URL: {paper.url}")
    
    return papers


def example_biorxiv_search():
    """Example: Search bioRxiv for recent CRISPR papers."""
    print("\n" + "=" * 80)
    print("Example 2: Searching bioRxiv for recent CRISPR papers")
    print("=" * 80)
    
    scraper = BioRxivScraper()
    papers = scraper.search(
        query="CRISPR",
        max_results=10,
        start_date="2024-01-01",
        end_date="2024-12-31"
    )
    
    print(f"\nFound {len(papers)} papers")
    
    if papers:
        paper = papers[0]
        print(f"\nFirst paper:")
        print(f"  Title: {paper.title}")
        print(f"  Authors: {', '.join(paper.authors[:3])}")
        print(f"  DOI: {paper.doi}")
        print(f"  URL: {paper.url}")
    
    return papers


def example_get_by_id():
    """Example: Get a specific paper by its PubMed ID."""
    print("\n" + "=" * 80)
    print("Example 3: Getting a specific paper by PMID")
    print("=" * 80)
    
    scraper = PubMedScraper()
    
    # Example PMID - replace with any valid PMID
    pmid = "38000001"  # This might not exist - use a real PMID
    
    try:
        paper = scraper.get_paper_by_id(pmid)
        print(f"\nRetrieved paper:")
        print(f"  Title: {paper.title}")
        print(f"  Authors: {', '.join(paper.authors[:3])}")
        print(f"  Journal: {paper.journal}")
        print(f"  PMID: {paper.pubmed_id}")
    except Exception as e:
        print(f"Error retrieving paper: {e}")
        print("(This PMID might not exist - try with a valid one)")


def example_save_papers():
    """Example: Save papers in different formats."""
    print("\n" + "=" * 80)
    print("Example 4: Saving papers in different formats")
    print("=" * 80)
    
    # Search for some papers
    scraper = PubMedScraper()
    papers = scraper.search("artificial intelligence medicine", max_results=5)
    
    if not papers:
        print("No papers found to save.")
        return
    
    # Initialize storage
    storage = PaperStorage()
    
    # Save as JSON
    json_path = storage.save_as_json(papers, "example_papers.json")
    print(f"Saved as JSON: {json_path}")
    
    # Save as CSV
    csv_path = storage.save_as_csv(papers, "example_papers.csv")
    print(f"Saved as CSV: {csv_path}")
    
    # Save as BibTeX
    bib_path = storage.save_as_bibtex(papers, "example_papers.bib")
    print(f"Saved as BibTeX: {bib_path}")
    
    # Load from JSON
    print(f"\nLoading papers from JSON...")
    loaded_papers = storage.load_from_json(json_path)
    print(f"Loaded {len(loaded_papers)} papers")


def example_multiple_sources():
    """Example: Search multiple sources and combine results."""
    print("\n" + "=" * 80)
    print("Example 5: Searching multiple sources")
    print("=" * 80)
    
    query = "COVID-19 vaccine"
    max_results = 5
    
    all_papers = []
    
    # Search PubMed
    print("\nSearching PubMed...")
    pubmed = PubMedScraper()
    pubmed_papers = pubmed.search(query, max_results)
    all_papers.extend(pubmed_papers)
    print(f"Found {len(pubmed_papers)} papers from PubMed")
    
    # Search bioRxiv
    print("\nSearching bioRxiv...")
    biorxiv = BioRxivScraper()
    biorxiv_papers = biorxiv.search(
        query, 
        max_results,
        start_date="2024-01-01"
    )
    all_papers.extend(biorxiv_papers)
    print(f"Found {len(biorxiv_papers)} papers from bioRxiv")
    
    # Search medRxiv
    print("\nSearching medRxiv...")
    medrxiv = MedRxivScraper()
    medrxiv_papers = medrxiv.search(
        query,
        max_results,
        start_date="2024-01-01"
    )
    all_papers.extend(medrxiv_papers)
    print(f"Found {len(medrxiv_papers)} papers from medRxiv")
    
    print(f"\nTotal papers collected: {len(all_papers)}")
    
    # Count by source
    sources = {}
    for paper in all_papers:
        sources[paper.source] = sources.get(paper.source, 0) + 1
    
    print("\nPapers by source:")
    for source, count in sources.items():
        print(f"  {source}: {count}")
    
    return all_papers


def main():
    """Run all examples."""
    print("\n" + "🔬" * 40)
    print("Medical Paper Finder - Example Usage")
    print("🔬" * 40)
    
    try:
        # Run examples
        example_pubmed_search()
        example_biorxiv_search()
        example_get_by_id()
        example_save_papers()
        example_multiple_sources()
        
        print("\n" + "=" * 80)
        print("✓ All examples completed!")
        print("=" * 80)
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")
    except Exception as e:
        print(f"\n✗ Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

