#!/usr/bin/env python3
"""
Example script showing how to use the content search functionality.
"""

from scrapers import PubMedScraper
from content_searcher import ContentSearcher
from storage import PaperStorage


def example_1_basic_content_search():
    """Example 1: Basic content search - Search for specific keywords in papers."""
    print("=" * 80)
    print("Example 1: Basic Content Search")
    print("=" * 80)
    
    # First, get some papers
    print("\n1. Fetching papers about CRISPR...")
    scraper = PubMedScraper()
    papers = scraper.search("CRISPR gene editing", max_results=5)
    print(f"   Found {len(papers)} papers")
    
    # Search for specific content in those papers
    print("\n2. Searching PDF content for keywords...")
    searcher = ContentSearcher()
    keywords = ["cas9", "guide RNA", "DNA cleavage"]
    
    matches = searcher.search_papers(
        papers=papers,
        keywords=keywords,
        context_length=200,
        download_pdfs=True
    )
    
    print(f"\n3. Results:")
    if matches:
        print(f"   Found matches in {len(matches)} papers\n")
        
        for i, match in enumerate(matches[:3], 1):
            print(f"   [{i}] {match.paper.title[:70]}...")
            print(f"       Score: {match.score:.1f} | Matches: {len(match.matches)}")
            
            if match.matches:
                first_match = match.matches[0]
                context = first_match['context'][:150] + "..."
                print(f"       Context: {context}")
            print()
    else:
        print("   No matches found (PDFs may not be available)")


def example_2_search_existing_papers():
    """Example 2: Search through previously downloaded papers."""
    print("\n" + "=" * 80)
    print("Example 2: Search Existing Papers")
    print("=" * 80)
    
    # Load papers from a previous search
    print("\n1. Loading papers from previous search...")
    
    # First create some papers to search
    scraper = PubMedScraper()
    papers = scraper.search("cancer immunotherapy", max_results=5)
    
    # Save them
    storage = PaperStorage()
    json_file = storage.save_as_json(papers, "temp_papers.json")
    print(f"   Saved {len(papers)} papers")
    
    # Load them back
    loaded_papers = storage.load_from_json(json_file)
    print(f"   Loaded {len(loaded_papers)} papers")
    
    # Search content
    print("\n2. Searching for immune checkpoint inhibitors...")
    searcher = ContentSearcher()
    keywords = ["PD-1", "CTLA-4", "checkpoint inhibitor"]
    
    matches = searcher.search_papers(
        papers=loaded_papers,
        keywords=keywords,
        download_pdfs=True
    )
    
    print(f"\n3. Found matches in {len(matches)} papers")
    
    # Get statistics
    stats = searcher.get_statistics(matches)
    print(f"\n4. Statistics:")
    print(f"   Total matches: {stats['total_matches']}")
    print(f"   Average score: {stats['avg_score']:.2f}")
    if stats['top_keywords']:
        print(f"   Most common keyword: {stats['top_keywords'][0][0]}")


def example_3_phrase_search():
    """Example 3: Search for exact phrases."""
    print("\n" + "=" * 80)
    print("Example 3: Exact Phrase Search")
    print("=" * 80)
    
    print("\n1. Fetching papers about machine learning in medicine...")
    scraper = PubMedScraper()
    papers = scraper.search("machine learning medical diagnosis", max_results=5)
    
    print("\n2. Searching for exact phrase 'deep learning model'...")
    searcher = ContentSearcher()
    
    matches = searcher.search_by_phrase(
        papers=papers,
        phrase="deep learning model",
        context_length=250
    )
    
    if matches:
        print(f"\n3. Found {len(matches)} papers with the exact phrase\n")
        
        for match in matches[:2]:
            print(f"   Paper: {match.paper.title[:60]}...")
            print(f"   Matches: {len(match.matches)}")
            if match.matches:
                print(f"   Example: ...{match.matches[0]['context'][:100]}...")
            print()
    else:
        print("\n3. No exact matches found")


def example_4_advanced_filtering():
    """Example 4: Search with results filtering."""
    print("\n" + "=" * 80)
    print("Example 4: Advanced Filtering")
    print("=" * 80)
    
    print("\n1. Searching for COVID-19 papers...")
    scraper = PubMedScraper()
    papers = scraper.search("COVID-19 treatment", max_results=10)
    
    print("\n2. Looking for papers mentioning specific treatments...")
    searcher = ContentSearcher()
    keywords = ["remdesivir", "dexamethasone", "monoclonal antibody"]
    
    matches = searcher.search_papers(
        papers=papers,
        keywords=keywords,
        max_matches_per_paper=3,
        download_pdfs=True
    )
    
    if matches:
        print(f"\n3. Found {len(matches)} relevant papers")
        
        # Filter for high-scoring matches
        high_score_matches = [m for m in matches if m.score > 20]
        print(f"   High relevance papers: {len(high_score_matches)}")
        
        # Group by keyword
        print("\n4. Papers by treatment mentioned:")
        for keyword in keywords:
            papers_with_keyword = [
                m for m in matches 
                if any(keyword.lower() in match['keyword'].lower() for match in m.matches)
            ]
            print(f"   {keyword}: {len(papers_with_keyword)} papers")


def example_5_extract_specific_info():
    """Example 5: Extract specific information from papers."""
    print("\n" + "=" * 80)
    print("Example 5: Extract Specific Information")
    print("=" * 80)
    
    print("\n1. Fetching papers about clinical trials...")
    scraper = PubMedScraper()
    papers = scraper.search("randomized controlled trial diabetes", max_results=5)
    
    print("\n2. Looking for patient numbers and outcomes...")
    searcher = ContentSearcher()
    
    # Search for patterns related to study results
    keywords = [
        "n =", "patients", "participants",
        "efficacy", "p <", "significant"
    ]
    
    matches = searcher.search_papers(
        papers=papers,
        keywords=keywords,
        context_length=300,
        download_pdfs=True
    )
    
    print(f"\n3. Found quantitative data in {len(matches)} papers\n")
    
    for match in matches[:2]:
        print(f"   Paper: {match.paper.title[:60]}...")
        
        # Show matches with numbers
        for m in match.matches[:2]:
            if any(char.isdigit() for char in m['context']):
                print(f"   Data point: ...{m['context'][:120]}...")
        print()


def main():
    """Run all examples."""
    print("\n" + "🔬" * 40)
    print("Medical Paper Finder - Content Search Examples")
    print("🔬" * 40)
    print("\nThese examples show how to search INSIDE PDF content")
    print("for specific keywords and information.")
    print()
    
    try:
        example_1_basic_content_search()
        example_2_search_existing_papers()
        example_3_phrase_search()
        example_4_advanced_filtering()
        example_5_extract_specific_info()
        
        print("\n" + "=" * 80)
        print("✓ All content search examples completed!")
        print("=" * 80)
        print("\nNext steps:")
        print("  - Use search_content.py for command-line content search")
        print("  - Adapt these examples for your own research needs")
        print("  - Combine with main.py to build a complete research pipeline")
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")
    except Exception as e:
        print(f"\n✗ Error running examples: {e}")
        print("\nNote: Some examples may fail if PDFs are not available.")
        print("Make sure papers have accessible PDF URLs.")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

