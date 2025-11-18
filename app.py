"""
Medical Paper Finder - GUI Application
A user-friendly interface for searching and analyzing medical research papers.
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import json
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import base64

from scrapers import PubMedScraper, BioRxivScraper, MedRxivScraper
from content_searcher import ContentSearcher
from storage import PaperStorage
from models import Paper
from research_manager import ResearchManager, ResearchProject
from citation_manager import CitationManager
from literature_review import LiteratureReviewAssistant
import config

# Load background image
def get_base64_image(image_path):
    """Convert image to base64 for CSS background."""
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except:
        return None

bg_image = get_base64_image("theme.jpg")

# Page configuration
st.set_page_config(
    page_title="Medical Paper Finder",
    page_icon="M",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Frutiger Aero Aesthetic (2000s Glass/Chrome Style)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Segoe+UI:wght@400;600;700&display=swap');
    
    /* Main background - Custom theme.jpg image */
    .stApp {
        background: """ + (f"""
            linear-gradient(135deg, 
                rgba(255, 255, 255, 0.1) 0%,
                rgba(240, 250, 255, 0.05) 50%,
                rgba(255, 255, 255, 0.1) 100%
            ),
            url('data:image/jpeg;base64,{bg_image}')""" if bg_image else """
            linear-gradient(135deg, #a8d8ea 0%, #d5e8f0 50%, #ffffff 100%)""") + """;
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        background-repeat: no-repeat;
        font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
    }
    
    .stApp::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.75) 0%,
            rgba(245, 250, 255, 0.7) 50%,
            rgba(255, 255, 255, 0.75) 100%
        );
        pointer-events: none;
        z-index: 0;
    }
    
    /* Sidebar - Glossy translucent glass effect */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, 
            rgba(250, 252, 255, 0.98) 0%, 
            rgba(245, 250, 255, 0.97) 50%,
            rgba(240, 248, 255, 0.98) 100%);
        border-right: 2px solid rgba(200, 220, 240, 0.8);
        box-shadow: 
            4px 0 30px rgba(100, 150, 200, 0.3),
            inset -1px 0 0 rgba(255, 255, 255, 1);
        backdrop-filter: blur(25px) saturate(180%);
        -webkit-backdrop-filter: blur(25px) saturate(180%);
    }
    
    [data-testid="stSidebar"] * {
        color: #1a3050 !important;
        text-shadow: none;
        font-weight: 600;
    }
    
    /* Main header - Chrome/metallic effect */
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(180deg, #2c5f7f 0%, #1a4060 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 1rem;
        filter: drop-shadow(0 2px 4px rgba(255, 255, 255, 0.9));
        font-family: 'Segoe UI', sans-serif;
    }
    
    .sub-header {
        font-size: 1rem;
        color: #2c5f7f;
        margin-bottom: 2rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 700;
        text-shadow: 0 1px 2px rgba(255, 255, 255, 1);
    }
    
    /* Buttons - Glossy glass effect */
    .stButton button {
        background: linear-gradient(180deg, 
            rgba(255, 255, 255, 0.95) 0%, 
            rgba(235, 245, 255, 0.9) 50%,
            rgba(220, 235, 250, 0.95) 100%);
        color: #1a4060;
        border: 1px solid rgba(255, 255, 255, 0.9);
        border-radius: 8px;
        font-family: 'Segoe UI', sans-serif;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        box-shadow: 
            0 4px 15px rgba(100, 150, 200, 0.35),
            inset 0 1px 0 rgba(255, 255, 255, 1),
            inset 0 -1px 0 rgba(150, 180, 210, 0.3);
        text-shadow: 0 1px 2px rgba(255, 255, 255, 1);
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        transition: all 0.3s;
    }
    
    .stButton button:hover {
        background: linear-gradient(180deg, 
            rgba(255, 255, 255, 0.95) 0%, 
            rgba(230, 242, 255, 0.85) 50%,
            rgba(200, 225, 245, 0.95) 100%);
        box-shadow: 
            0 6px 20px rgba(100, 150, 200, 0.4),
            inset 0 1px 0 rgba(255, 255, 255, 1),
            inset 0 -1px 0 rgba(150, 180, 210, 0.3);
        transform: translateY(-1px);
    }
    
    /* Input fields - Inset glass effect */
    .stTextInput input, .stSelectbox select, .stNumberInput input, .stTextArea textarea {
        background: rgba(255, 255, 255, 0.98);
        color: #0d2840;
        border: 1px solid rgba(180, 200, 220, 0.7);
        border-radius: 6px;
        font-family: 'Segoe UI', sans-serif;
        font-weight: 600;
        box-shadow: 
            inset 0 2px 4px rgba(0, 0, 0, 0.08),
            0 1px 2px rgba(255, 255, 255, 1);
    }
    
    .stTextInput input:focus, .stSelectbox select:focus {
        border-color: rgba(100, 150, 200, 0.8);
        box-shadow: 
            inset 0 2px 4px rgba(0, 0, 0, 0.1),
            0 0 0 3px rgba(120, 170, 220, 0.2);
    }
    
    /* Paper cards - Glossy elevated panels */
    .paper-card {
        padding: 1.5rem;
        border: 1px solid rgba(200, 220, 240, 0.8);
        border-radius: 12px;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.98) 0%, 
            rgba(252, 254, 255, 0.97) 100%);
        box-shadow: 
            0 8px 32px rgba(100, 150, 200, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 1),
            inset 0 -1px 0 rgba(200, 220, 240, 0.4);
        backdrop-filter: blur(25px) saturate(150%);
        -webkit-backdrop-filter: blur(25px) saturate(150%);
    }
    
    .paper-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #0d2840;
        margin-bottom: 0.5rem;
        text-shadow: none;
    }
    
    .paper-meta {
        font-size: 0.85rem;
        color: #2c5070;
        margin-bottom: 0.5rem;
        font-weight: 500;
    }
    
    .match-highlight {
        background: linear-gradient(180deg, 
            rgba(120, 180, 230, 0.3) 0%,
            rgba(80, 150, 210, 0.5) 100%);
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-weight: 600;
        color: #1a4060;
        border: 1px solid rgba(100, 160, 220, 0.4);
    }
    
    /* Tabs - Glossy rounded tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: transparent;
        border-bottom: none;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(180deg,
            rgba(230, 240, 250, 0.6) 0%,
            rgba(200, 225, 245, 0.7) 100%);
        color: #5a8fb5;
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 8px 8px 0 0;
        font-family: 'Segoe UI', sans-serif;
        font-weight: 600;
        text-transform: uppercase;
        box-shadow: 0 2px 8px rgba(100, 150, 200, 0.15);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(180deg,
            rgba(255, 255, 255, 0.85) 0%,
            rgba(240, 248, 255, 0.8) 100%);
        color: #2c5f7f;
        border-color: rgba(255, 255, 255, 0.8);
        box-shadow: 
            0 -2px 10px rgba(100, 150, 200, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(15px) saturate(150%);
        -webkit-backdrop-filter: blur(15px) saturate(150%);
    }
    
    /* Metrics - Chrome/metallic numbers */
    [data-testid="stMetricValue"] {
        background: linear-gradient(180deg, #ffffff 0%, #a8c8e8 50%, #6099cc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-family: 'Segoe UI', sans-serif;
        font-weight: 700;
        font-size: 2rem;
        filter: drop-shadow(0 2px 3px rgba(100, 150, 200, 0.4));
    }
    
    [data-testid="stMetricLabel"] {
        color: #5a8fb5;
        font-family: 'Segoe UI', sans-serif;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
        text-shadow: 0 1px 1px rgba(255, 255, 255, 0.8);
    }
    
    /* Dividers - Subtle glass line */
    hr {
        border-color: rgba(150, 180, 210, 0.3);
        box-shadow: 0 1px 0 rgba(255, 255, 255, 0.5);
    }
    
    /* Headers - Metallic/chrome effect */
    h1, h2, h3 {
        color: #1a4060;
        font-family: 'Segoe UI', sans-serif;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: 0 2px 4px rgba(255, 255, 255, 0.9);
        font-weight: 700;
    }
    
    /* Text */
    p, span, div, label {
        color: #1a4060;
        font-weight: 500;
    }
    
    /* Make all text darker and more readable */
    .stMarkdown, .stText {
        color: #1a4060;
    }
    
    /* Code blocks - Light inset */
    code {
        background: linear-gradient(180deg,
            rgba(230, 240, 250, 0.5) 0%,
            rgba(255, 255, 255, 0.8) 100%);
        color: #2c5f7f;
        border: 1px solid rgba(150, 180, 210, 0.3);
        border-radius: 4px;
        padding: 0.2rem 0.4rem;
        font-family: 'Consolas', 'Courier New', monospace;
        box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.05);
    }
    
    /* Expanders - Glossy collapsible */
    .streamlit-expanderHeader {
        background: linear-gradient(180deg,
            rgba(255, 255, 255, 0.8) 0%,
            rgba(220, 235, 250, 0.7) 100%);
        color: #2c5f7f;
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 8px;
        font-family: 'Segoe UI', sans-serif;
        font-weight: 600;
        box-shadow: 0 2px 8px rgba(100, 150, 200, 0.15);
    }
    
    /* Success/Info/Warning boxes - Glass panels */
    .stAlert {
        background: linear-gradient(135deg,
            rgba(255, 255, 255, 0.93) 0%,
            rgba(248, 252, 255, 0.9) 100%);
        border-left: 4px solid rgba(120, 180, 230, 0.8);
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.8);
        color: #2c5f7f;
        font-weight: 600;
        box-shadow: 
            0 4px 20px rgba(100, 150, 200, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 1);
        backdrop-filter: blur(20px) saturate(150%);
        -webkit-backdrop-filter: blur(20px) saturate(150%);
    }
    
    /* Scrollbar - Glossy blue */
    ::-webkit-scrollbar {
        width: 12px;
        height: 12px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(200, 220, 240, 0.3);
        border-radius: 6px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg,
            rgba(180, 210, 240, 0.8) 0%,
            rgba(120, 170, 220, 0.9) 100%);
        border-radius: 6px;
        border: 2px solid rgba(255, 255, 255, 0.5);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg,
            rgba(200, 225, 245, 0.9) 0%,
            rgba(140, 185, 230, 1) 100%);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'papers' not in st.session_state:
    st.session_state.papers = []
if 'search_results' not in st.session_state:
    st.session_state.search_results = []
if 'content_matches' not in st.session_state:
    st.session_state.content_matches = []
if 'search_history' not in st.session_state:
    st.session_state.search_history = []
if 'research_manager' not in st.session_state:
    st.session_state.research_manager = ResearchManager()
if 'current_project' not in st.session_state:
    st.session_state.current_project = None


def main():
    """Main application."""
    
    # Header
    st.markdown('<p class="main-header">MEDICAL PAPER FINDER</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">ADVANCED RESEARCH ANALYSIS SYSTEM</p>', unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("---")
        st.markdown("### NAVIGATION MENU")
        st.markdown("---")
        
        page = st.radio(
            "Navigation",
            ["Metadata Search", "Content Search", "Results & Analysis", 
             "Research Projects", "My Research", "Bibliography", "Literature Review",
             "SYSTEM SETTINGS"],
            label_visibility="collapsed"
        )
        
        st.divider()
        
        # Quick stats
        st.markdown("### SYSTEM STATUS")
        if st.session_state.papers:
            st.metric("Papers Found", len(st.session_state.papers))
        if st.session_state.content_matches:
            st.metric("Content Matches", len(st.session_state.content_matches))
        
        st.divider()
        
        # Data directory info
        st.caption(f"DATA: {config.OUTPUT_DIR}")
        st.caption(f"EMAIL: {config.NCBI_EMAIL}")
    
    # Route to selected page
    if page == "Metadata Search":
        metadata_search_page()
    elif page == "Content Search":
        content_search_page()
    elif page == "Results & Analysis":
        results_page()
    elif page == "Research Projects":
        research_projects_page()
    elif page == "My Research":
        my_research_page()
    elif page == "Bibliography":
        bibliography_page()
    elif page == "Literature Review":
        literature_review_page()
    elif page == "SYSTEM SETTINGS":
        settings_page()


def metadata_search_page():
    """Metadata search interface."""
    st.header("SEARCH MEDICAL LITERATURE")
    
    tab1, tab2 = st.tabs(["New Search", "Load Previous"])
    
    with tab1:
        # Search form
        col1, col2 = st.columns([3, 1])
        
        with col1:
            query = st.text_input(
                "Search Query",
                placeholder="e.g., 'diabetes treatment', 'CRISPR gene editing', 'COVID-19 vaccine'",
                help="Enter keywords or use PubMed advanced syntax"
            )
        
        with col2:
            source = st.selectbox(
                "Source",
                ["All Sources", "PubMed", "bioRxiv", "medRxiv"],
                help="Choose which database to search"
            )
        
        col3, col4, col5 = st.columns(3)
        
        with col3:
            max_results = st.number_input(
                "Max Results",
                min_value=1,
                max_value=500,
                value=50,
                step=10
            )
        
        with col4:
            export_format = st.selectbox(
                "Export Format",
                ["JSON", "CSV", "BibTeX", "All"]
            )
        
        with col5:
            st.write("")  # Spacing
            st.write("")  # Spacing
            search_button = st.button("SEARCH", type="primary", use_container_width=True)
        
        # Advanced options
        with st.expander("Advanced Options"):
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input(
                    "Start Date",
                    value=None,
                    help="For bioRxiv/medRxiv only"
                )
            with col2:
                end_date = st.date_input(
                    "End Date",
                    value=None,
                    help="For bioRxiv/medRxiv only"
                )
        
        # Perform search
        if search_button and query:
            with st.spinner(f"SEARCHING {source.upper()}..."):
                try:
                    papers = perform_metadata_search(
                        query, 
                        source.lower().replace(" ", ""), 
                        max_results,
                        start_date,
                        end_date
                    )
                    
                    st.session_state.papers = papers
                    st.session_state.search_history.append({
                        'timestamp': datetime.now().isoformat(),
                        'query': query,
                        'source': source,
                        'results': len(papers)
                    })
                    
                    st.success(f"FOUND {len(papers)} PAPERS")
                    
                    # Display results list
                    st.markdown("### RESULTS FOUND:")
                    for i, paper in enumerate(papers[:20], 1):  # Show first 20
                        st.markdown(f"**{i}.** {paper.title}")
                        if paper.authors:
                            st.caption(f"    Authors: {', '.join(paper.authors[:3])}")
                    
                    if len(papers) > 20:
                        st.info(f"+ {len(papers) - 20} more papers (view in Results tab)")
                    
                    # Auto-save notification
                    storage = PaperStorage()
                    filename = f"papers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    filepath = storage.save_as_json(papers, filename)
                    st.caption(f"Auto-saved: {filepath}")
                    
                except Exception as e:
                    st.error(f"ERROR: {str(e)}")
    
    with tab2:
        # Load previous searches
        st.subheader("Load Previous Search")
        
        data_dir = Path(config.OUTPUT_DIR)
        json_files = sorted(data_dir.glob("papers_*.json"), reverse=True)
        
        if json_files:
            selected_file = st.selectbox(
                "Select a previous search",
                json_files,
                format_func=lambda x: f"{x.name} ({x.stat().st_size // 1024} KB)"
            )
            
            if st.button("LOAD PAPERS", use_container_width=True):
                storage = PaperStorage()
                papers = storage.load_from_json(selected_file)
                st.session_state.papers = papers
                st.success(f"LOADED {len(papers)} PAPERS FROM {selected_file.name}")
        else:
            st.info("No previous searches found. Run a new search first!")


def content_search_page():
    """Content search interface."""
    st.header("SEARCH INSIDE PDFs")
    
    if not st.session_state.papers:
        st.warning("NO PAPERS LOADED. Please run a metadata search first or load previous results.")
        return
    
    st.info(f"SEARCHING THROUGH {len(st.session_state.papers)} PAPERS")
    
    # Search form
    col1, col2 = st.columns([3, 1])
    
    with col1:
        keywords_input = st.text_input(
            "Keywords to Search",
            placeholder="e.g., 'insulin', 'p < 0.05', 'western blot'",
            help="Enter keywords separated by commas or spaces"
        )
    
    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        search_button = st.button("SEARCH CONTENT", type="primary", use_container_width=True)
    
    # Options
    col3, col4, col5 = st.columns(3)
    
    with col3:
        context_length = st.slider(
            "Context Length",
            min_value=100,
            max_value=500,
            value=200,
            step=50,
            help="Characters of context around matches"
        )
    
    with col4:
        max_matches = st.slider(
            "Max Matches per Paper",
            min_value=1,
            max_value=20,
            value=5,
            help="Maximum matches to find in each paper"
        )
    
    with col5:
        download_pdfs = st.checkbox(
            "Download PDFs",
            value=True,
            help="Automatically download PDFs if not available"
        )
    
    # Perform content search
    if search_button and keywords_input:
        keywords = [k.strip() for k in keywords_input.replace(',', ' ').split() if k.strip()]
        
        with st.spinner("SEARCHING PDF CONTENT... THIS MAY TAKE A FEW MINUTES."):
            try:
                searcher = ContentSearcher()
                matches = searcher.search_papers(
                    papers=st.session_state.papers,
                    keywords=keywords,
                    context_length=context_length,
                    max_matches_per_paper=max_matches,
                    download_pdfs=download_pdfs
                )
                
                st.session_state.content_matches = matches
                
                if matches:
                    st.success(f"FOUND MATCHES IN {len(matches)} PAPERS")
                    
                    # Display matching papers list
                    st.markdown("### MATCHING PAPERS:")
                    for i, match in enumerate(matches[:15], 1):
                        st.markdown(f"**{i}.** {match.paper.title}")
                        st.caption(f"    Score: {match.score:.1f} | Matches: {len(match.matches)}")
                    
                    if len(matches) > 15:
                        st.info(f"+ {len(matches) - 15} more papers (view in Results tab)")
                    
                    # Statistics
                    stats = searcher.get_statistics(matches)
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Papers with Matches", stats['total_papers'])
                    with col2:
                        st.metric("Total Matches", stats['total_matches'])
                    with col3:
                        st.metric("Avg Score", f"{stats['avg_score']:.1f}")
                    with col4:
                        if stats['top_keywords']:
                            st.metric("Top Keyword", stats['top_keywords'][0][0])
                else:
                    st.warning("NO MATCHES FOUND. Try different keywords or broader terms.")
                    
            except Exception as e:
                st.error(f"ERROR: {str(e)}")


def results_page():
    """Results and analysis page."""
    st.header("RESULTS & ANALYSIS")
    
    tab1, tab2, tab3 = st.tabs(["Papers Overview", "Content Matches", "Analytics"])
    
    with tab1:
        show_papers_overview()
    
    with tab2:
        show_content_matches()
    
    with tab3:
        show_analytics()


def show_papers_overview():
    """Show papers overview."""
    if not st.session_state.papers:
        st.info("No papers loaded. Run a search first!")
        return
    
    papers = st.session_state.papers
    
    # Summary stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Papers", len(papers))
    with col2:
        sources = set(p.source for p in papers if p.source)
        st.metric("Sources", len(sources))
    with col3:
        with_pdf = sum(1 for p in papers if p.pdf_url)
        st.metric("With PDF", with_pdf)
    with col4:
        with_abstract = sum(1 for p in papers if p.abstract)
        st.metric("With Abstract", with_abstract)
    
    st.divider()
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        source_filter = st.multiselect(
            "Filter by Source",
            options=list(sources) if sources else [],
            default=list(sources) if sources else []
        )
    with col2:
        search_filter = st.text_input("Search in titles", "")
    with col3:
        show_abstract = st.checkbox("Show abstracts", value=False)
    
    # Display papers
    filtered_papers = [
        p for p in papers 
        if (not source_filter or p.source in source_filter) and
           (not search_filter or search_filter.lower() in p.title.lower())
    ]
    
    st.write(f"Showing {len(filtered_papers)} of {len(papers)} papers")
    
    for i, paper in enumerate(filtered_papers[:50], 1):  # Show first 50
        with st.container():
            st.markdown(f"### [{i}] {paper.title}")
            
            # Metadata
            meta_parts = []
            if paper.authors:
                authors_str = ', '.join(paper.authors[:3])
                if len(paper.authors) > 3:
                    authors_str += f" et al. ({len(paper.authors)} total)"
                meta_parts.append(f"{authors_str}")
            if paper.journal:
                meta_parts.append(f"{paper.journal}")
            if paper.publication_date:
                meta_parts.append(f"{paper.publication_date}")
            if paper.source:
                meta_parts.append(f"{paper.source}")
            
            st.caption(" | ".join(meta_parts))
            
            # IDs and links
            col1, col2, col3 = st.columns(3)
            with col1:
                if paper.doi:
                    st.code(f"DOI: {paper.doi}", language=None)
            with col2:
                if paper.pubmed_id:
                    st.code(f"PMID: {paper.pubmed_id}", language=None)
            with col3:
                if paper.url:
                    st.link_button("View Paper", paper.url)
            
            # Abstract
            if show_abstract and paper.abstract:
                with st.expander("Abstract"):
                    st.write(paper.abstract)
            
            # Keywords/MeSH
            if paper.keywords or paper.mesh_terms:
                tags = []
                if paper.keywords:
                    tags.extend(paper.keywords[:5])
                if paper.mesh_terms:
                    tags.extend(paper.mesh_terms[:5])
                if tags:
                    st.caption("" + " · ".join(tags[:10]))
            
            st.divider()
    
    if len(filtered_papers) > 50:
        st.info(f"Showing first 50 papers. {len(filtered_papers) - 50} more available.")
    
    # Export options
    st.subheader("Export Results")
    col1, col2, col3, col4 = st.columns(4)
    
    storage = PaperStorage()
    
    with col1:
        if st.button("Export JSON", use_container_width=True):
            filepath = storage.save_as_json(filtered_papers)
            st.success(f"Saved to {filepath.name}")
    
    with col2:
        if st.button("Export CSV", use_container_width=True):
            filepath = storage.save_as_csv(filtered_papers)
            st.success(f"Saved to {filepath.name}")
    
    with col3:
        if st.button("Export BibTeX", use_container_width=True):
            filepath = storage.save_as_bibtex(filtered_papers)
            st.success(f"Saved to {filepath.name}")
    
    with col4:
        # Create dataframe for download
        df = papers_to_dataframe(filtered_papers)
        csv = df.to_csv(index=False)
        st.download_button(
            "Download CSV",
            csv,
            "papers.csv",
            "text/csv",
            use_container_width=True
        )


def show_content_matches():
    """Show content search matches."""
    if not st.session_state.content_matches:
        st.info("No content matches. Run a content search first!")
        return
    
    matches = st.session_state.content_matches
    
    st.write(f"Found matches in {len(matches)} papers")
    
    # Sort options
    sort_by = st.selectbox(
        "Sort by",
        ["Relevance (Score)", "Number of Matches", "Paper Title"]
    )
    
    if sort_by == "Number of Matches":
        matches = sorted(matches, key=lambda x: len(x.matches), reverse=True)
    elif sort_by == "Paper Title":
        matches = sorted(matches, key=lambda x: x.paper.title)
    # Default is already sorted by score
    
    # Display matches
    for i, match in enumerate(matches[:30], 1):  # Show first 30
        paper = match.paper
        
        with st.container():
            col1, col2 = st.columns([4, 1])
            
            with col1:
                st.markdown(f"### [{i}] {paper.title}")
            with col2:
                st.metric("Score", f"{match.score:.1f}")
                st.metric("Matches", len(match.matches))
            
            # Paper metadata
            meta_parts = []
            if paper.authors:
                authors_str = ', '.join(paper.authors[:2])
                if len(paper.authors) > 2:
                    authors_str += " et al."
                meta_parts.append(f"{authors_str}")
            if paper.journal:
                meta_parts.append(f"{paper.journal}")
            if paper.publication_date:
                meta_parts.append(f"{paper.publication_date}")
            
            st.caption(" | ".join(meta_parts))
            
            # Show matches
            st.markdown("**📍 Keyword Matches:**")
            for j, m in enumerate(match.matches[:5], 1):
                keyword = m['keyword']
                context = m['context']
                match_text = m['match_text']
                
                # Highlight the match
                highlighted = context.replace(
                    match_text,
                    f"**:yellow[{match_text}]**"
                )
                
                st.markdown(f"**{j}.** Keyword: `{keyword}`")
                st.markdown(f"> {highlighted}")
                st.write("")
            
            if len(match.matches) > 5:
                st.caption(f"... and {len(match.matches) - 5} more matches")
            
            # PDF link
            if match.pdf_path:
                st.caption(f"PDF: {match.pdf_path}")
            
            st.divider()
    
    if len(matches) > 30:
        st.info(f"Showing first 30 papers. {len(matches) - 30} more available.")


def show_analytics():
    """Show analytics and visualizations."""
    papers = st.session_state.papers
    matches = st.session_state.content_matches
    
    if not papers:
        st.info("No data to analyze. Run a search first!")
        return
    
    # Papers by source
    st.subheader("Papers by Source")
    sources = [p.source for p in papers if p.source]
    if sources:
        source_counts = pd.Series(sources).value_counts()
        fig = px.pie(
            values=source_counts.values,
            names=source_counts.index,
            title="Distribution by Source"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Publication timeline
    st.subheader("Publication Timeline")
    dates = [p.publication_date for p in papers if p.publication_date]
    if dates:
        df_dates = pd.DataFrame({'date': pd.to_datetime(dates, errors='coerce')})
        df_dates = df_dates.dropna()
        df_dates['year'] = df_dates['date'].dt.year
        year_counts = df_dates['year'].value_counts().sort_index()
        
        fig = px.bar(
            x=year_counts.index,
            y=year_counts.values,
            labels={'x': 'Year', 'y': 'Number of Papers'},
            title="Papers by Publication Year"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Content search analytics
    if matches:
        st.subheader("Content Search Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Score distribution
            scores = [m.score for m in matches]
            fig = px.histogram(
                x=scores,
                nbins=20,
                labels={'x': 'Relevance Score', 'y': 'Number of Papers'},
                title="Relevance Score Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Matches per paper
            match_counts = [len(m.matches) for m in matches]
            fig = px.histogram(
                x=match_counts,
                nbins=15,
                labels={'x': 'Number of Matches', 'y': 'Number of Papers'},
                title="Matches per Paper Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Search history
    if st.session_state.search_history:
        st.subheader("Search History")
        history_df = pd.DataFrame(st.session_state.search_history)
        st.dataframe(history_df, use_container_width=True)


def research_projects_page():
    """Research projects management page."""
    st.header("RESEARCH PROJECTS")
    
    manager = st.session_state.research_manager
    
    tab1, tab2 = st.tabs(["My Projects", "Create New"])
    
    with tab1:
        projects = manager.get_active_projects()
        
        if not projects:
            st.info("No active projects. Create one to get started!")
        else:
            st.subheader(f"Active Projects ({len(projects)})")
            
            for project in projects:
                with st.expander(f"{project.name}", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Description:** {project.description or 'No description'}")
                        if project.research_question:
                            st.write(f"**Research Question:** {project.research_question}")
                        
                        stats = manager.get_project_statistics(project.project_id)
                        st.write(f"Papers: {stats['total_papers']} | Notes: {stats['total_notes']}")
                        st.caption(f"Created: {project.created_at[:10]}")
                    
                    with col2:
                        if st.button("Open", key=f"open_{project.project_id}"):
                            st.session_state.current_project = project.project_id
                            st.success(f"Opened: {project.name}")
                            st.rerun()
                        
                        if st.button("Delete", key=f"del_{project.project_id}"):
                            manager.delete_project(project.project_id)
                            st.success("Project deleted")
                            st.rerun()
    
    with tab2:
        st.subheader("Create New Project")
        
        with st.form("new_project"):
            name = st.text_input("Project Name", placeholder="e.g., 'Diabetes Treatment Review'")
            description = st.text_area("Description", placeholder="Brief description of your research")
            research_question = st.text_area("Research Question", 
                                            placeholder="What question are you trying to answer?")
            
            if st.form_submit_button("CREATE PROJECT"):
                if name:
                    project = manager.create_project(name, description, research_question)
                    st.success(f"Created project: {name}")
                    st.session_state.current_project = project.project_id
                    st.rerun()
                else:
                    st.error("Please enter a project name")


def my_research_page():
    """My research workspace page."""
    st.header("MY RESEARCH")
    
    manager = st.session_state.research_manager
    
    # Select active project
    projects = manager.get_active_projects()
    
    if not projects:
        st.warning("No active projects. Create one in Research Projects page.")
        return
    
    # Project selector
    project_names = {p.project_id: p.name for p in projects}
    
    if st.session_state.current_project not in project_names:
        st.session_state.current_project = projects[0].project_id
    
    selected = st.selectbox(
        "Current Project",
        options=list(project_names.keys()),
        format_func=lambda x: project_names[x],
        index=list(project_names.keys()).index(st.session_state.current_project) if st.session_state.current_project in project_names else 0
    )
    
    st.session_state.current_project = selected
    project = manager.get_project(selected)
    
    if not project:
        return
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["Papers", "Notes", "Project Info"])
    
    with tab1:
        st.subheader("Papers in Project")
        
        # Add papers from current search
        if st.session_state.papers:
            if st.button("Add Current Search Results to Project"):
                for paper in st.session_state.papers:
                    paper_id = paper.pubmed_id or paper.doi or paper.title[:50]
                    manager.add_paper_to_project(project.project_id, paper_id)
                st.success(f"Added {len(st.session_state.papers)} papers")
                st.rerun()
        
        st.write(f"**Total Papers:** {len(project.papers)}")
        
        # Show papers
        for i, paper_id in enumerate(project.papers[:20], 1):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"{i}. {paper_id}")
            with col2:
                if st.button("Remove", key=f"rem_{paper_id}"):
                    manager.remove_paper_from_project(project.project_id, paper_id)
                    st.rerun()
    
    with tab2:
        st.subheader("Research Notes")
        
        # Add new note
        with st.form("add_note"):
            paper_id = st.text_input("Paper ID/Reference")
            note_content = st.text_area("Note Content", height=150)
            tags = st.text_input("Tags (comma-separated)")
            
            if st.form_submit_button("ADD NOTE"):
                if paper_id and note_content:
                    tag_list = [t.strip() for t in tags.split(',') if t.strip()]
                    manager.add_note(project.project_id, paper_id, note_content, tag_list)
                    st.success("Note added!")
                    st.rerun()
        
        st.divider()
        
        # Show notes
        st.write(f"**Total Notes:** {len(project.notes)}")
        
        for note in project.notes:
            with st.expander(f"Note: {note.paper_id}", expanded=False):
                st.write(note.content)
                if note.tags:
                    st.caption(f"Tags: {', '.join(note.tags)}")
                st.caption(f"Created: {note.created_at[:10]}")
                
                if st.button("Delete Note", key=f"delnote_{note.note_id}"):
                    manager.delete_note(project.project_id, note.note_id)
                    st.rerun()
    
    with tab3:
        st.subheader("Project Information")
        
        st.write(f"**Name:** {project.name}")
        st.write(f"**Description:** {project.description}")
        st.write(f"**Research Question:** {project.research_question}")
        
        st.divider()
        
        # Update project
        with st.form("update_project"):
            st.write("**Update Project**")
            new_desc = st.text_area("Description", value=project.description)
            new_question = st.text_area("Research Question", value=project.research_question)
            new_hypothesis = st.text_area("Hypothesis", value=project.hypothesis)
            
            if st.form_submit_button("UPDATE"):
                manager.update_project(
                    project.project_id,
                    description=new_desc,
                    research_question=new_question,
                    hypothesis=new_hypothesis
                )
                st.success("Project updated!")
                st.rerun()


def bibliography_page():
    """Bibliography and citation generator page."""
    st.header("BIBLIOGRAPHY GENERATOR")
    
    if not st.session_state.papers:
        st.warning("No papers loaded. Run a search first or load previous results.")
        return
    
    tab1, tab2 = st.tabs(["Generate Bibliography", "In-Text Citations"])
    
    with tab1:
        st.subheader("Generate Bibliography")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            style = st.selectbox(
                "Citation Style",
                ["APA", "MLA", "Chicago", "Vancouver"]
            )
        
        with col2:
            num_papers = st.number_input(
                "Number of Papers",
                min_value=1,
                max_value=len(st.session_state.papers),
                value=min(10, len(st.session_state.papers))
            )
        
        if st.button("GENERATE BIBLIOGRAPHY"):
            papers_to_cite = st.session_state.papers[:num_papers]
            bibliography = CitationManager.generate_bibliography(papers_to_cite, style)
            
            st.subheader(f"{style} Bibliography")
            st.text_area("Bibliography", bibliography, height=400)
            
            # Download button
            st.download_button(
                "Download Bibliography",
                bibliography,
                f"bibliography_{style.lower()}.txt",
                "text/plain"
            )
    
    with tab2:
        st.subheader("In-Text Citations")
        
        style = st.selectbox(
            "Citation Style",
            ["APA", "MLA", "Chicago"],
            key="intext_style"
        )
        
        st.write("**Generate in-text citations for individual papers:**")
        
        for i, paper in enumerate(st.session_state.papers[:10], 1):
            with st.expander(f"{i}. {paper.title[:80]}..."):
                citation = CitationManager.generate_in_text_citation(paper, style)
                st.code(citation, language=None)
                st.caption(f"Copy this citation into your text")


def literature_review_page():
    """Literature review analysis page."""
    st.header("LITERATURE REVIEW ASSISTANT")
    
    if not st.session_state.papers:
        st.warning("No papers loaded. Run a search first.")
        return
    
    tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Themes", "Outline Generator", "Comparisons"])
    
    with tab1:
        st.subheader("Literature Overview")
        
        summary = LiteratureReviewAssistant.generate_summary(st.session_state.papers)
        st.text(summary)
        
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Papers by Year")
            by_year = LiteratureReviewAssistant.group_by_year(st.session_state.papers)
            year_data = pd.DataFrame({
                'Year': list(by_year.keys()),
                'Count': [len(papers) for papers in by_year.values()]
            })
            if not year_data.empty:
                fig = px.bar(year_data, x='Year', y='Count', title="Publications by Year")
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Papers by Journal")
            by_journal = LiteratureReviewAssistant.group_by_journal(st.session_state.papers)
            top_journals = dict(list(by_journal.items())[:10])
            journal_data = pd.DataFrame({
                'Journal': list(top_journals.keys()),
                'Count': [len(papers) for papers in top_journals.values()]
            })
            if not journal_data.empty:
                fig = px.bar(journal_data, x='Count', y='Journal', orientation='h',
                           title="Top 10 Journals")
                st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.subheader("Key Themes Analysis")
        
        themes = LiteratureReviewAssistant.extract_key_themes(st.session_state.papers)
        
        if themes:
            st.write(f"**Found {len(themes)} unique themes/keywords**")
            
            # Show top themes
            top_themes = dict(list(themes.items())[:20])
            theme_df = pd.DataFrame({
                'Theme': list(top_themes.keys()),
                'Frequency': list(top_themes.values())
            })
            
            fig = px.bar(theme_df, x='Frequency', y='Theme', orientation='h',
                        title="Top 20 Themes")
            st.plotly_chart(fig, use_container_width=True)
            
            # Download themes
            themes_text = "\n".join([f"{theme}: {count}" for theme, count in themes.items()])
            st.download_button(
                "Download All Themes",
                themes_text,
                "themes.txt",
                "text/plain"
            )
    
    with tab3:
        st.subheader("Generate Literature Review Outline")
        
        research_question = st.text_area(
            "Your Research Question (optional)",
            placeholder="What is your main research question?"
        )
        
        if st.button("GENERATE OUTLINE"):
            outline = LiteratureReviewAssistant.generate_outline(
                st.session_state.papers,
                research_question
            )
            
            st.text_area("Literature Review Outline", outline, height=500)
            
            st.download_button(
                "Download Outline",
                outline,
                "literature_review_outline.txt",
                "text/plain"
            )
    
    with tab4:
        st.subheader("Compare Papers")
        
        if len(st.session_state.papers) >= 2:
            col1, col2 = st.columns(2)
            
            with col1:
                paper1_idx = st.selectbox(
                    "Select First Paper",
                    range(len(st.session_state.papers)),
                    format_func=lambda x: f"{x+1}. {st.session_state.papers[x].title[:50]}..."
                )
            
            with col2:
                paper2_idx = st.selectbox(
                    "Select Second Paper",
                    range(len(st.session_state.papers)),
                    format_func=lambda x: f"{x+1}. {st.session_state.papers[x].title[:50]}...",
                    index=1 if len(st.session_state.papers) > 1 else 0
                )
            
            if st.button("COMPARE"):
                comparison = LiteratureReviewAssistant.compare_papers(
                    st.session_state.papers[paper1_idx],
                    st.session_state.papers[paper2_idx]
                )
                
                st.subheader("Comparison Results")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Paper 1**")
                    st.write(f"Title: {comparison['titles']['paper1']}")
                    st.write(f"Year: {comparison['years']['paper1']}")
                    st.write(f"Journal: {comparison['journals']['paper1']}")
                
                with col2:
                    st.write("**Paper 2**")
                    st.write(f"Title: {comparison['titles']['paper2']}")
                    st.write(f"Year: {comparison['years']['paper2']}")
                    st.write(f"Journal: {comparison['journals']['paper2']}")
                
                if comparison['common_themes']:
                    st.subheader("Common Themes")
                    st.write(", ".join(comparison['common_themes']))


def settings_page():
    """Settings page."""
    st.header("SYSTEM SETTINGS")
    
    tab1, tab2, tab3 = st.tabs(["Configuration", "Data Management", "About"])
    
    with tab1:
        st.subheader("NCBI/PubMed Settings")
        
        email = st.text_input("Email (Required)", value=config.NCBI_EMAIL)
        api_key = st.text_input("API Key (Optional)", value=config.NCBI_API_KEY, type="password")
        
        if st.button("Save Settings"):
            # Note: This won't persist across sessions without modifying .env
            config.NCBI_EMAIL = email
            config.NCBI_API_KEY = api_key
            st.success("SETTINGS SAVED FOR THIS SESSION")
        
        st.info("Get an NCBI API key at: https://www.ncbi.nlm.nih.gov/account/settings/")
        
        st.divider()
        
        st.subheader("Search Defaults")
        
        col1, col2 = st.columns(2)
        with col1:
            st.number_input("Default Max Results", value=config.DEFAULT_RESULTS_LIMIT, min_value=1, max_value=1000)
        with col2:
            st.number_input("Request Timeout (seconds)", value=config.REQUEST_TIMEOUT, min_value=5, max_value=120)
    
    with tab2:
        st.subheader("Data Management")
        
        data_dir = Path(config.OUTPUT_DIR)
        
        # Show data directory contents
        st.write(f"**Data Directory:** `{data_dir}`")
        
        json_files = list(data_dir.glob("papers_*.json"))
        pdf_files = list((data_dir / "pdfs").glob("*.pdf")) if (data_dir / "pdfs").exists() else []
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("JSON Files", len(json_files))
        with col2:
            st.metric("PDF Files", len(pdf_files))
        with col3:
            total_size = sum(f.stat().st_size for f in json_files + pdf_files)
            st.metric("Total Size", f"{total_size / (1024*1024):.1f} MB")
        
        st.divider()
        
        # Clear data options
        st.subheader("Clear Data")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Clear Session Data", type="secondary"):
                st.session_state.papers = []
                st.session_state.content_matches = []
                st.session_state.search_history = []
                st.success("SESSION DATA CLEARED")
        
        with col2:
            if st.button("Open Data Folder", type="secondary"):
                st.code(f"open {data_dir}", language="bash")
    
    with tab3:
        st.subheader("About Medical Paper Finder")
        
        st.markdown("""
        **Version:** 2.0.0
        
        **Features:**
        - Search PubMed, bioRxiv, and medRxiv
        - Search inside PDF content
        - Export to JSON, CSV, BibTeX
        - Relevance scoring and ranking
        - Analytics and visualizations
        
        **Tech Stack:**
        - Python 3.x
        - Streamlit
        - BioPython
        - PyPDF2 / pdfplumber
        - Plotly
        
        **License:** MIT
        
        **Author:** Medical Paper Finder Team
        
        **Email:** cid@lavoit.com
        """)
        
        st.divider()
        
        st.subheader("System Info")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Python:** {st.__version__}")
            st.write(f"**Streamlit:** {st.__version__}")
        with col2:
            st.write(f"**Data Dir:** {config.OUTPUT_DIR}")
            st.write(f"**NCBI Rate Limit:** {config.NCBI_RATE_LIMIT}/sec")


# Helper functions

def perform_metadata_search(query, source, max_results, start_date=None, end_date=None):
    """Perform metadata search."""
    papers = []
    
    if source == "allsources":
        # Search all sources
        for scraper_class in [PubMedScraper, BioRxivScraper, MedRxivScraper]:
            scraper = scraper_class()
            if scraper_class in [BioRxivScraper, MedRxivScraper] and start_date and end_date:
                source_papers = scraper.search(
                    query, max_results,
                    start_date=start_date.isoformat(),
                    end_date=end_date.isoformat()
                )
            else:
                source_papers = scraper.search(query, max_results)
            papers.extend(source_papers)
    else:
        # Search specific source
        scraper_map = {
            "pubmed": PubMedScraper,
            "biorxiv": BioRxivScraper,
            "medrxiv": MedRxivScraper
        }
        
        scraper_class = scraper_map[source]
        scraper = scraper_class()
        
        if scraper_class in [BioRxivScraper, MedRxivScraper] and start_date and end_date:
            papers = scraper.search(
                query, max_results,
                start_date=start_date.isoformat(),
                end_date=end_date.isoformat()
            )
        else:
            papers = scraper.search(query, max_results)
    
    return papers


def papers_to_dataframe(papers):
    """Convert papers to pandas DataFrame."""
    data = []
    for paper in papers:
        data.append({
            'Title': paper.title,
            'Authors': '; '.join(paper.authors) if paper.authors else '',
            'Journal': paper.journal,
            'Date': paper.publication_date,
            'DOI': paper.doi,
            'PMID': paper.pubmed_id,
            'Source': paper.source,
            'URL': paper.url,
            'Abstract': paper.abstract[:200] + '...' if paper.abstract else ''
        })
    return pd.DataFrame(data)


if __name__ == "__main__":
    main()

