"""Domain models for Kurikulum Merdeka lesson plans and teacher control."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp with second precision."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class FaseKurikulum(str, Enum):
    """Kurikulum Merdeka developmental phases (Fase A through Fase F)."""

    FASE_A = "Fase A"
    FASE_B = "Fase B"
    FASE_C = "Fase C"
    FASE_D = "Fase D"
    FASE_E = "Fase E"
    FASE_F = "Fase F"

    @classmethod
    def parse(cls, raw: str) -> "FaseKurikulum":
        """Parse flexible phase inputs such as 'D', 'fase d', or 'Fase D'."""
        normalized = raw.strip().upper().replace("_", " ")
        if not normalized.startswith("FASE "):
            normalized = f"FASE {normalized}"
        for member in cls:
            if member.value.upper() == normalized:
                return member
        valid = ", ".join(m.value for m in cls)
        raise ValueError(f"Unsupported Fase '{raw}'. Expected one of: {valid}")


class BloomLevel(str, Enum):
    """Revised Bloom's taxonomy levels used in Indonesian assessments."""

    C1 = "C1"  # Mengingat
    C2 = "C2"  # Memahami
    C3 = "C3"  # Mengaplikasikan
    C4 = "C4"  # Menganalisis (HOTS)
    C5 = "C5"  # Mengevaluasi (HOTS)
    C6 = "C6"  # Mencipta (HOTS)

    @property
    def is_hots(self) -> bool:
        """Return True for Higher-Order Thinking Skills (C4-C6)."""
        return self in {BloomLevel.C4, BloomLevel.C5, BloomLevel.C6}


class ReviewStatus(str, Enum):
    """Human-in-the-loop review state for every AI-assisted section."""

    DRAFT_AI = "draft_ai"
    EDITED_BY_TEACHER = "edited_by_teacher"
    APPROVED = "approved"
    LOCKED = "locked"


CORE_SECTIONS: tuple[str, ...] = (
    "capaian_pembelajaran",
    "tujuan_pembelajaran",
    "pemahaman_bermakna",
    "pertanyaan_pemantik",
    "activities",
    "differentiation",
    "assessments",
)


@dataclass
class DifferentiationProfile:
    """Kurikulum Merdeka differentiated instruction strategies."""

    konten: str
    proses: str
    produk: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DifferentiationProfile":
        return cls(
            konten=str(data.get("konten", "")),
            proses=str(data.get("proses", "")),
            produk=str(data.get("produk", "")),
        )


@dataclass
class LearningActivityStep:
    """Single instructional phase within a lesson plan."""

    phase: str  # Pendahuluan | Inti | Penutup
    duration_minutes: int
    teacher_action: str
    student_action: str
    differentiation_note: str = ""
    status: ReviewStatus = ReviewStatus.DRAFT_AI
    locked: bool = False

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["status"] = self.status.value
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LearningActivityStep":
        return cls(
            phase=str(data["phase"]),
            duration_minutes=int(data["duration_minutes"]),
            teacher_action=str(data["teacher_action"]),
            student_action=str(data["student_action"]),
            differentiation_note=str(data.get("differentiation_note", "")),
            status=ReviewStatus(data.get("status", ReviewStatus.DRAFT_AI.value)),
            locked=bool(data.get("locked", False)),
        )


@dataclass
class AssessmentQuestion:
    """Diagnostic, formative, or summative assessment item with rubric."""

    question_id: str
    assessment_type: str  # diagnostik | formatif | sumatif
    question_format: str  # pilihan_ganda | uraian | proyek | observasi
    bloom_level: BloomLevel
    prompt: str
    answer_key: str
    rubric_criteria: list[str]
    max_score: int = 10
    options: list[str] = field(default_factory=list)
    status: ReviewStatus = ReviewStatus.DRAFT_AI
    teacher_notes: str = ""
    locked: bool = False

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["bloom_level"] = self.bloom_level.value
        payload["status"] = self.status.value
        return payload

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AssessmentQuestion":
        return cls(
            question_id=str(data["question_id"]),
            assessment_type=str(data["assessment_type"]),
            question_format=str(data["question_format"]),
            bloom_level=BloomLevel(data["bloom_level"]),
            prompt=str(data["prompt"]),
            answer_key=str(data["answer_key"]),
            rubric_criteria=[str(c) for c in data.get("rubric_criteria", [])],
            max_score=int(data.get("max_score", 10)),
            options=[str(o) for o in data.get("options", [])],
            status=ReviewStatus(data.get("status", ReviewStatus.DRAFT_AI.value)),
            teacher_notes=str(data.get("teacher_notes", "")),
            locked=bool(data.get("locked", False)),
        )


@dataclass
class RevisionRecord:
    """Immutable audit log entry tracking AI drafts and teacher edits."""

    timestamp: str
    actor: str
    section: str
    action: str
    summary: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RevisionRecord":
        return cls(
            timestamp=str(data["timestamp"]),
            actor=str(data["actor"]),
            section=str(data["section"]),
            action=str(data["action"]),
            summary=str(data["summary"]),
        )


@dataclass
class LessonPlan:
    """Complete Kurikulum Merdeka Modul Ajar with teacher control metadata."""

    plan_id: str
    title: str
    subject: str
    fase: FaseKurikulum
    grade: int
    topic: str
    duration_minutes: int
    meetings: int
    teacher_name: str
    school_name: str
    capaian_pembelajaran: str
    tujuan_pembelajaran: list[str]
    pemahaman_bermakna: str
    pertanyaan_pemantik: list[str]
    profil_pelajar_pancasila: list[str]
    activities: list[LearningActivityStep]
    differentiation: DifferentiationProfile
    assessments: list[AssessmentQuestion]
    section_statuses: dict[str, ReviewStatus] = field(default_factory=dict)
    section_locks: dict[str, bool] = field(default_factory=dict)
    revisions: list[RevisionRecord] = field(default_factory=list)
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    def __post_init__(self) -> None:
        for section in CORE_SECTIONS:
            self.section_statuses.setdefault(section, ReviewStatus.DRAFT_AI)
            self.section_locks.setdefault(section, False)

    def add_revision(self, actor: str, section: str, action: str, summary: str) -> None:
        """Append an audit trail entry and update modified timestamp."""
        now = utc_now_iso()
        self.updated_at = now
        self.revisions.append(
            RevisionRecord(
                timestamp=now,
                actor=actor,
                section=section,
                action=action,
                summary=summary,
            )
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "title": self.title,
            "subject": self.subject,
            "fase": self.fase.value,
            "grade": self.grade,
            "topic": self.topic,
            "duration_minutes": self.duration_minutes,
            "meetings": self.meetings,
            "teacher_name": self.teacher_name,
            "school_name": self.school_name,
            "capaian_pembelajaran": self.capaian_pembelajaran,
            "tujuan_pembelajaran": list(self.tujuan_pembelajaran),
            "pemahaman_bermakna": self.pemahaman_bermakna,
            "pertanyaan_pemantik": list(self.pertanyaan_pemantik),
            "profil_pelajar_pancasila": list(self.profil_pelajar_pancasila),
            "activities": [step.to_dict() for step in self.activities],
            "differentiation": self.differentiation.to_dict(),
            "assessments": [item.to_dict() for item in self.assessments],
            "section_statuses": {k: v.value for k, v in self.section_statuses.items()},
            "section_locks": dict(self.section_locks),
            "revisions": [rev.to_dict() for rev in self.revisions],
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LessonPlan":
        statuses = {
            str(k): ReviewStatus(v) for k, v in data.get("section_statuses", {}).items()
        }
        locks = {str(k): bool(v) for k, v in data.get("section_locks", {}).items()}
        return cls(
            plan_id=str(data["plan_id"]),
            title=str(data["title"]),
            subject=str(data["subject"]),
            fase=FaseKurikulum.parse(str(data["fase"])),
            grade=int(data["grade"]),
            topic=str(data["topic"]),
            duration_minutes=int(data["duration_minutes"]),
            meetings=int(data.get("meetings", 1)),
            teacher_name=str(data["teacher_name"]),
            school_name=str(data.get("school_name", "")),
            capaian_pembelajaran=str(data["capaian_pembelajaran"]),
            tujuan_pembelajaran=[str(x) for x in data.get("tujuan_pembelajaran", [])],
            pemahaman_bermakna=str(data["pemahaman_bermakna"]),
            pertanyaan_pemantik=[str(x) for x in data.get("pertanyaan_pemantik", [])],
            profil_pelajar_pancasila=[
                str(x) for x in data.get("profil_pelajar_pancasila", [])
            ],
            activities=[
                LearningActivityStep.from_dict(item) for item in data.get("activities", [])
            ],
            differentiation=DifferentiationProfile.from_dict(
                data.get("differentiation", {})
            ),
            assessments=[
                AssessmentQuestion.from_dict(item) for item in data.get("assessments", [])
            ],
            section_statuses=statuses,
            section_locks=locks,
            revisions=[
                RevisionRecord.from_dict(item) for item in data.get("revisions", [])
            ],
            created_at=str(data.get("created_at", utc_now_iso())),
            updated_at=str(data.get("updated_at", utc_now_iso())),
        )
