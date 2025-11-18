# Medical Paper Finder

> Complete research assistant platform for medical literature discovery, analysis, and organization

A comprehensive tool for finding medical research papers, searching PDF content, managing research projects, taking notes, generating citations, and creating literature reviews.

![Version](https://img.shields.io/badge/version-3.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

### Paper Discovery
- **PubMed** - Search 35M+ biomedical papers
- **bioRxiv** - Biology preprints
- **medRxiv** - Medical preprints
- Advanced query syntax
- Date range filtering
- Multi-source search

### Content Search
- Download PDFs automatically
- Extract full text from PDFs
- Search inside PDF content
- Relevance ranking
- Context snippets around matches
- Regex pattern matching

### Research Management
- Create and manage research projects
- Organize papers by project
- Take notes on papers
- Tag and categorize
- Track research questions and hypotheses
- Persistent storage

### Literature Analysis
- Extract common themes
- Generate review outlines
- Compare papers side-by-side
- Publication timeline analysis
- Journal distribution charts
- Identify research gaps

### Citation Tools
- APA citations
- MLA citations
- Chicago citations
- Vancouver citations
- In-text citations
- Full bibliography generation
- Download formatted citations

### Export Options
- JSON (full data)
- CSV (spreadsheets)
- BibTeX (LaTeX)
- Plain text
- Downloadable files

## Installation

### Requirements
- Python 3.8+
- pip

### Setup

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/medical_paper_finder.git
cd medical_paper_finder
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure your email (required for PubMed):
```bash
# Edit .env file
NCBI_EMAIL=your_email@example.com
```

4. (Optional) Add NCBI API key for faster searches:
```bash
# Get API key from: https://www.ncbi.nlm.nih.gov/account/settings/
NCBI_API_KEY=your_api_key_here
```

## Quick Start

### Launch GUI

```bash
./run_gui.sh
```

Opens at: http://localhost:8501

### Command Line Tools

**Search papers:**
```bash
python main.py --query "diabetes treatment" --max-results 50 --format csv
```

**Search PDF content:**
```bash
python search_content.py --input data/papers_*.json --keywords "insulin" "metformin"
```

## GUI Overview

The web-based interface provides 8 pages:

1. **Metadata Search** - Search databases for papers
2. **Content Search** - Search inside PDF files
3. **Results & Analysis** - View, filter, and export papers
4. **Research Projects** - Create and manage research projects
5. **My Research** - Organize papers and take notes
6. **Bibliography** - Generate citations in multiple formats
7. **Literature Review** - Analyze themes and generate outlines
8. **System Settings** - Configure application

## Usage Examples

### Create a Research Project

```python
from research_manager import ResearchManager

manager = ResearchManager()
project = manager.create_project(
    name="CRISPR Safety Study",
    description="Analysis of CRISPR safety concerns",
    research_question="What are the main safety concerns with CRISPR?"
)
```

### Search and Analyze

```python
from scrapers import PubMedScraper
from literature_review import LiteratureReviewAssistant

# Search for papers
scraper = PubMedScraper()
papers = scraper.search("CRISPR gene editing", max_results=50)

# Extract themes
themes = LiteratureReviewAssistant.extract_key_themes(papers)

# Generate outline
outline = LiteratureReviewAssistant.generate_outline(papers, 
    research_question="What are CRISPR safety concerns?")
```

### Generate Citations

```python
from citation_manager import CitationManager
from storage import PaperStorage

# Load papers
storage = PaperStorage()
papers = storage.load_from_json("data/papers_123.json")

# Generate APA bibliography
bibliography = CitationManager.generate_bibliography(papers, style="APA")
print(bibliography)

# Get in-text citation
citation = CitationManager.generate_in_text_citation(papers[0], style="APA")
# Output: (Smith et al., 2024)
```

### Search PDF Content

```python
from content_searcher import ContentSearcher

searcher = ContentSearcher()
matches = searcher.search_papers(
    papers=papers,
    keywords=["cas9", "guide RNA", "off-target"],
    context_length=250
)

for match in matches[:5]:
    print(f"Title: {match.paper.title}")
    print(f"Score: {match.score}")
    print(f"Matches: {len(match.matches)}")
```

## Complete Research Workflow

1. **Plan** - Create project, define research question
2. **Discover** - Search databases for relevant papers
3. **Filter** - Use content search for specific information
4. **Organize** - Add papers to project, take notes
5. **Analyze** - Extract themes, generate outlines
6. **Cite** - Generate formatted bibliography
7. **Write** - Use outline, notes, and citations

## Project Structure

```
medical_paper_finder/
├── app.py                      # Main GUI application
├── main.py                     # CLI for metadata search
├── search_content.py           # CLI for content search
├── config.py                   # Configuration
├── models.py                   # Data models
├── storage.py                  # Export/import
├── research_manager.py         # Project management
├── citation_manager.py         # Citation formatting
├── literature_review.py        # Analysis tools
├── pdf_downloader.py          # PDF download
├── pdf_extractor.py           # Text extraction
├── content_searcher.py        # Content search engine
├── scrapers/
│   ├── pubmed_scraper.py      # PubMed scraper
│   ├── biorxiv_scraper.py     # bioRxiv/medRxiv scrapers
│   └── base_scraper.py        # Base scraper class
├── data/                       # Output directory
│   ├── papers_*.json          # Search results
│   ├── pdfs/                  # Downloaded PDFs
│   └── research/              # Research projects
├── requirements.txt           # Python dependencies
└── .env                       # Configuration file
```

## Configuration

Edit `.env` file:

```bash
# Required for PubMed
NCBI_EMAIL=your_email@example.com

# Optional - for higher rate limits (3/sec → 10/sec)
NCBI_API_KEY=your_api_key_here

# Output directory
OUTPUT_DIR=./data
```

## Citation Styles

**APA:**
```
Smith, J., & Jones, K. (2024). Title of paper. Journal Name. https://doi.org/10.1234/example
```

**MLA:**
```
Smith, J., et al. "Title of paper." Journal Name, 2024-01-15. doi:10.1234/example
```

**Chicago:**
```
Smith, J., et al. "Title of paper." Journal Name (2024-01-15). https://doi.org/10.1234/example.
```

**Vancouver:**
```
1. Smith J, Jones K. Title of paper. Journal Name. 2024. PMID: 12345678.
```

## API Rate Limits

- **PubMed without API key:** 3 requests/second
- **PubMed with API key:** 10 requests/second
- **bioRxiv/medRxiv:** 1 request/second

## Development

### Run Tests

```bash
python test_installation.py
```

### Run Examples

```bash
python example.py
python content_search_example.py
```

## Data Sources

| Source | Description | Papers |
|--------|-------------|--------|
| **PubMed** | NCBI biomedical literature database | 35M+ |
| **bioRxiv** | Biology preprint server | 200K+ |
| **medRxiv** | Medical preprint server | 50K+ |

## Use Cases

- **Systematic Reviews** - Comprehensive literature gathering
- **Literature Reviews** - Theme analysis and synthesis
- **Meta-Analyses** - Data extraction and organization
- **Research Papers** - Source finding and citation
- **Thesis/Dissertation** - Multi-project organization
- **Grant Proposals** - Background research

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues or questions, please open an issue on GitHub.

## Acknowledgments

- **NCBI** - E-utilities API for PubMed access
- **bioRxiv/medRxiv** - Open API for preprints
- **BioPython** - XML parsing utilities

## Changelog

### Version 3.0.0 (Current)
- Added research project management
- Note-taking system
- Citation generator (4 styles)
- Literature review tools
- Outline generation
- Theme analysis
- Improved GUI readability

### Version 2.0.0
- PDF content search
- Text extraction
- Relevance ranking
- GUI with Frutiger Aero aesthetic

### Version 1.0.0
- Initial release
- PubMed, bioRxiv, medRxiv scrapers
- Export to JSON, CSV, BibTeX
- Basic CLI interface

---

**Built with Python • Streamlit • BioPython**

**Made for researchers, by researchers**

