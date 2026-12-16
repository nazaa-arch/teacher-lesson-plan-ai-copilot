"""Teacher & Lesson-Plan AI Copilot (EdTech Indonesia).

Kurikulum Merdeka Modul Ajar & assessment authoring engine with strict
human-in-the-loop teacher control.
"""

from .control import LockViolationError, TeacherControlEngine, ValidationIssue, ValidationReport
from .curriculum import FASE_METADATA, PROFIL_PELAJAR_PANCASILA, list_supported_subjects
from .exporter import export_json, export_markdown
from .generator import CopilotGenerator
from .models import (
    AssessmentQuestion,
    BloomLevel,
    DifferentiationProfile,
    FaseKurikulum,
    LearningActivityStep,
    LessonPlan,
    ReviewStatus,
    RevisionRecord,
)

__all__ = [
    "AssessmentQuestion",
    "BloomLevel",
    "CopilotGenerator",
    "DifferentiationProfile",
    "FASE_METADATA",
    "FaseKurikulum",
    "LearningActivityStep",
    "LessonPlan",
    "LockViolationError",
    "PROFIL_PELAJAR_PANCASILA",
    "ReviewStatus",
    "RevisionRecord",
    "TeacherControlEngine",
    "ValidationIssue",
    "ValidationReport",
    "export_json",
    "export_markdown",
    "list_supported_subjects",
]

__version__ = "0.1.0"
