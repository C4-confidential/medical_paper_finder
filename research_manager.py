"""Research project management system."""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict, field
import config


@dataclass
class ResearchNote:
    """A note attached to a paper."""
    note_id: str
    paper_id: str  # Could be PMID, DOI, or title hash
    content: str
    tags: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self):
        return asdict(self)


@dataclass
class ResearchProject:
    """A research project containing papers, notes, and organization."""
    project_id: str
    name: str
    description: str = ""
    research_question: str = ""
    hypothesis: str = ""
    papers: List[str] = field(default_factory=list)  # List of paper IDs
    notes: List[ResearchNote] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    status: str = "active"  # active, completed, archived
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self):
        data = asdict(self)
        # Convert notes to dicts
        data['notes'] = [note if isinstance(note, dict) else note.to_dict() for note in self.notes]
        return data
    
    @classmethod
    def from_dict(cls, data: dict):
        # Convert note dicts back to ResearchNote objects
        if 'notes' in data:
            data['notes'] = [
                ResearchNote(**note) if isinstance(note, dict) else note 
                for note in data['notes']
            ]
        return cls(**data)


class ResearchManager:
    """Manage research projects, notes, and organization."""
    
    def __init__(self, data_dir: Path = None):
        """Initialize research manager."""
        self.data_dir = data_dir or config.OUTPUT_DIR / "research"
        self.data_dir.mkdir(exist_ok=True, parents=True)
        self.projects_file = self.data_dir / "projects.json"
        self.projects = self._load_projects()
    
    def _load_projects(self) -> List[ResearchProject]:
        """Load all research projects."""
        if not self.projects_file.exists():
            return []
        
        try:
            with open(self.projects_file, 'r') as f:
                data = json.load(f)
                return [ResearchProject.from_dict(p) for p in data]
        except:
            return []
    
    def _save_projects(self):
        """Save all research projects."""
        data = [p.to_dict() for p in self.projects]
        with open(self.projects_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def create_project(self, name: str, description: str = "", 
                      research_question: str = "") -> ResearchProject:
        """Create a new research project."""
        project_id = f"proj_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        project = ResearchProject(
            project_id=project_id,
            name=name,
            description=description,
            research_question=research_question
        )
        self.projects.append(project)
        self._save_projects()
        return project
    
    def get_project(self, project_id: str) -> Optional[ResearchProject]:
        """Get a project by ID."""
        for project in self.projects:
            if project.project_id == project_id:
                return project
        return None
    
    def update_project(self, project_id: str, **kwargs):
        """Update a project."""
        project = self.get_project(project_id)
        if project:
            for key, value in kwargs.items():
                if hasattr(project, key):
                    setattr(project, key, value)
            project.updated_at = datetime.now().isoformat()
            self._save_projects()
    
    def delete_project(self, project_id: str):
        """Delete a project."""
        self.projects = [p for p in self.projects if p.project_id != project_id]
        self._save_projects()
    
    def add_paper_to_project(self, project_id: str, paper_id: str):
        """Add a paper to a project."""
        project = self.get_project(project_id)
        if project and paper_id not in project.papers:
            project.papers.append(paper_id)
            project.updated_at = datetime.now().isoformat()
            self._save_projects()
    
    def remove_paper_from_project(self, project_id: str, paper_id: str):
        """Remove a paper from a project."""
        project = self.get_project(project_id)
        if project and paper_id in project.papers:
            project.papers.remove(paper_id)
            project.updated_at = datetime.now().isoformat()
            self._save_projects()
    
    def add_note(self, project_id: str, paper_id: str, content: str, 
                 tags: List[str] = None) -> ResearchNote:
        """Add a note to a paper in a project."""
        project = self.get_project(project_id)
        if not project:
            return None
        
        note_id = f"note_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        note = ResearchNote(
            note_id=note_id,
            paper_id=paper_id,
            content=content,
            tags=tags or []
        )
        project.notes.append(note)
        project.updated_at = datetime.now().isoformat()
        self._save_projects()
        return note
    
    def get_notes_for_paper(self, project_id: str, paper_id: str) -> List[ResearchNote]:
        """Get all notes for a specific paper."""
        project = self.get_project(project_id)
        if not project:
            return []
        return [note for note in project.notes if note.paper_id == paper_id]
    
    def update_note(self, project_id: str, note_id: str, content: str, tags: List[str] = None):
        """Update a note."""
        project = self.get_project(project_id)
        if not project:
            return
        
        for note in project.notes:
            if note.note_id == note_id:
                note.content = content
                if tags is not None:
                    note.tags = tags
                note.updated_at = datetime.now().isoformat()
                break
        
        project.updated_at = datetime.now().isoformat()
        self._save_projects()
    
    def delete_note(self, project_id: str, note_id: str):
        """Delete a note."""
        project = self.get_project(project_id)
        if not project:
            return
        
        project.notes = [n for n in project.notes if n.note_id != note_id]
        project.updated_at = datetime.now().isoformat()
        self._save_projects()
    
    def get_active_projects(self) -> List[ResearchProject]:
        """Get all active projects."""
        return [p for p in self.projects if p.status == "active"]
    
    def get_project_statistics(self, project_id: str) -> Dict:
        """Get statistics for a project."""
        project = self.get_project(project_id)
        if not project:
            return {}
        
        return {
            'total_papers': len(project.papers),
            'total_notes': len(project.notes),
            'tags': list(set(project.tags)),
            'created': project.created_at,
            'last_updated': project.updated_at
        }

