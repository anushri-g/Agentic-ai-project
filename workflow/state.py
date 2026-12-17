
from typing import TypedDict, List, Dict, Any


class StudyState(TypedDict, total=False):

    # User input
    pdf_path: str
    topic: str

    # RAG evidence
    retrieved_passages: List[Dict[str, Any]]
    evidence_found: bool

    # CrewAI agent outputs
    study_notes: str
    quiz: str
    review_report: str

    # Conflict resolution
    review_status: str
    revision_feedback: str
    revision_count: int
    max_revisions: int
    conflict_detected: bool

    # A2A specialist
    specialist_feedback: str
    specialist_status: str

    # Human-in-the-loop
    human_approved: bool
    human_feedback: str

    # Final output
    final_output: str
    workflow_status: str
    error: str
