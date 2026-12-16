"""Human-in-the-loop teacher control, locking, revision, and readiness checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .curriculum import FASE_METADATA
from .models import (
    CORE_SECTIONS,
    AssessmentQuestion,
    DifferentiationProfile,
    LearningActivityStep,
    LessonPlan,
    ReviewStatus,
)


class LockViolationError(RuntimeError):
    """Raised when an AI operation attempts to overwrite a teacher-locked section."""


@dataclass(frozen=True)
class ValidationIssue:
    """Single pedagogical or teacher-control finding on a Modul Ajar."""

    code: str
    severity: str  # error | warning
    section: str
    message: str


@dataclass
class ValidationReport:
    """Comprehensive readiness audit for a Kurikulum Merdeka Modul Ajar."""

    plan_id: str
    pedagogical_valid: bool
    human_signoff_complete: bool
    export_ready: bool
    reviewed_sections: int
    total_sections: int
    approved_questions: int
    total_questions: int
    hots_ratio: float
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def human_review_percent(self) -> float:
        if self.total_sections == 0:
            return 100.0
        return round((self.reviewed_sections / self.total_sections) * 100.0, 1)


class TeacherControlEngine:
    """Enforces full teacher authority over AI-drafted lesson plans and assessments."""

    def edit_section(
        self,
        plan: LessonPlan,
        section: str,
        value: Any,
        *,
        teacher_name: str | None = None,
        note: str = "",
    ) -> LessonPlan:
        """Apply a direct teacher edit to a core section and record the revision."""
        self._assert_valid_section(section)
        actor = f"teacher:{teacher_name or plan.teacher_name}"

        if section == "capaian_pembelajaran":
            if not isinstance(value, str) or not value.strip():
                raise ValueError("capaian_pembelajaran must be a non-empty string.")
            plan.capaian_pembelajaran = value.strip()
        elif section == "tujuan_pembelajaran":
            items = [str(v).strip() for v in value if str(v).strip()]
            if not items:
                raise ValueError("tujuan_pembelajaran must contain at least one item.")
            plan.tujuan_pembelajaran = items
        elif section == "pemahaman_bermakna":
            if not isinstance(value, str) or not value.strip():
                raise ValueError("pemahaman_bermakna must be a non-empty string.")
            plan.pemahaman_bermakna = value.strip()
        elif section == "pertanyaan_pemantik":
            items = [str(v).strip() for v in value if str(v).strip()]
            if not items:
                raise ValueError("pertanyaan_pemantik must contain at least one question.")
            plan.pertanyaan_pemantik = items
        elif section == "differentiation":
            if isinstance(value, DifferentiationProfile):
                plan.differentiation = value
            elif isinstance(value, dict):
                plan.differentiation = DifferentiationProfile.from_dict(value)
            else:
                raise ValueError("differentiation must be a dict or DifferentiationProfile.")
        elif section == "activities":
            steps = [
                v if isinstance(v, LearningActivityStep) else LearningActivityStep.from_dict(v)
                for v in value
            ]
            if not steps:
                raise ValueError("activities must contain at least one step.")
            for step in steps:
                step.status = ReviewStatus.EDITED_BY_TEACHER
            plan.activities = steps
        elif section == "assessments":
            questions = [
                v if isinstance(v, AssessmentQuestion) else AssessmentQuestion.from_dict(v)
                for v in value
            ]
            if not questions:
                raise ValueError("assessments must contain at least one question.")
            for q in questions:
                q.status = ReviewStatus.EDITED_BY_TEACHER
            plan.assessments = questions

        # Editing unlocks only if teacher explicitly modified it; keep lock if already locked,
        # otherwise mark EDITED_BY_TEACHER.
        if not plan.section_locks.get(section, False):
            plan.section_statuses[section] = ReviewStatus.EDITED_BY_TEACHER

        plan.add_revision(
            actor=actor,
            section=section,
            action="teacher_edited",
            summary=note.strip() or f"Teacher updated section '{section}'.",
        )
        return plan

    def approve_section(
        self,
        plan: LessonPlan,
        section: str,
        *,
        teacher_name: str | None = None,
        lock: bool = False,
        note: str = "",
    ) -> LessonPlan:
        """Mark a section as approved by the teacher and optionally lock it against AI edits."""
        self._assert_valid_section(section)
        actor = f"teacher:{teacher_name or plan.teacher_name}"
        status = ReviewStatus.LOCKED if lock else ReviewStatus.APPROVED
        plan.section_statuses[section] = status
        plan.section_locks[section] = lock

        if section == "activities":
            for step in plan.activities:
                step.status = status
                step.locked = lock
        elif section == "assessments":
            for question in plan.assessments:
                question.status = status
                question.locked = lock

        plan.add_revision(
            actor=actor,
            section=section,
            action="teacher_locked" if lock else "teacher_approved",
            summary=note.strip()
            or f"Teacher {'approved and locked' if lock else 'approved'} '{section}'.",
        )
        return plan

    def unlock_section(
        self,
        plan: LessonPlan,
        section: str,
        *,
        teacher_name: str | None = None,
        reason: str = "",
    ) -> LessonPlan:
        """Unlock a previously locked section so it can be regenerated or revised."""
        self._assert_valid_section(section)
        actor = f"teacher:{teacher_name or plan.teacher_name}"
        plan.section_locks[section] = False
        if plan.section_statuses.get(section) == ReviewStatus.LOCKED:
            plan.section_statuses[section] = ReviewStatus.APPROVED

        if section == "activities":
            for step in plan.activities:
                step.locked = False
                if step.status == ReviewStatus.LOCKED:
                    step.status = ReviewStatus.APPROVED
        elif section == "assessments":
            for question in plan.assessments:
                question.locked = False
                if question.status == ReviewStatus.LOCKED:
                    question.status = ReviewStatus.APPROVED

        plan.add_revision(
            actor=actor,
            section=section,
            action="teacher_unlocked",
            summary=reason.strip() or f"Teacher unlocked '{section}'.",
        )
        return plan

    def approve_all_sections(
        self,
        plan: LessonPlan,
        *,
        teacher_name: str | None = None,
        lock: bool = True,
    ) -> LessonPlan:
        """Approve (and optionally lock) every core section in one teacher sign-off."""
        for section in CORE_SECTIONS:
            self.approve_section(plan, section, teacher_name=teacher_name, lock=lock)
        return plan

    def ai_regenerate_section(
        self,
        plan: LessonPlan,
        section: str,
        *,
        instruction: str = "",
    ) -> LessonPlan:
        """Ask the AI copilot to refine a section, strictly blocked if teacher-locked."""
        self._assert_valid_section(section)
        if plan.section_locks.get(section, False) or (
            plan.section_statuses.get(section) == ReviewStatus.LOCKED
        ):
            raise LockViolationError(
                f"Section '{section}' is locked by the teacher and cannot be overwritten by AI."
            )

        directive = instruction.strip() or "Diperjelas agar lebih kontekstual untuk siswa."
        if section == "capaian_pembelajaran":
            plan.capaian_pembelajaran = (
                f"{plan.capaian_pembelajaran.rstrip('.')} (Penyempurnaan kopilot: {directive})."
            )
        elif section == "pemahaman_bermakna":
            plan.pemahaman_bermakna = (
                f"{plan.pemahaman_bermakna.rstrip('.')} — {directive}."
            )
        elif section == "tujuan_pembelajaran":
            plan.tujuan_pembelajaran.append(
                f"Peserta didik mampu merefleksikan penerapan {plan.topic} sesuai arahan: {directive}."
            )
        elif section == "pertanyaan_pemantik":
            plan.pertanyaan_pemantik.append(
                f"Bagaimana kita mengaitkan {plan.topic} dengan {directive}?"
            )
        elif section == "differentiation":
            plan.differentiation = DifferentiationProfile(
                konten=f"{plan.differentiation.konten} [Penyesuaian: {directive}]",
                proses=plan.differentiation.proses,
                produk=plan.differentiation.produk,
            )
        elif section == "activities":
            if any(step.locked for step in plan.activities):
                raise LockViolationError(
                    "One or more activity steps are locked by the teacher."
                )
            for step in plan.activities:
                if step.phase == "Inti":
                    step.differentiation_note = f"{step.differentiation_note} ({directive})".strip()
                    step.status = ReviewStatus.DRAFT_AI
        elif section == "assessments":
            if any(q.locked for q in plan.assessments):
                raise LockViolationError(
                    "One or more assessment questions are locked by the teacher."
                )
            for q in plan.assessments:
                q.teacher_notes = f"Usulan AI: {directive}"
                q.status = ReviewStatus.DRAFT_AI

        plan.section_statuses[section] = ReviewStatus.DRAFT_AI
        plan.add_revision(
            actor="ai-copilot",
            section=section,
            action="ai_regenerated",
            summary=f"AI regenerated '{section}' with teacher instruction: {directive}",
        )
        return plan

    def edit_assessment_question(
        self,
        plan: LessonPlan,
        question_id: str,
        *,
        prompt: str | None = None,
        answer_key: str | None = None,
        rubric_criteria: list[str] | None = None,
        max_score: int | None = None,
        teacher_notes: str | None = None,
        teacher_name: str | None = None,
    ) -> AssessmentQuestion:
        """Edit an individual assessment question under teacher control."""
        target = self._find_question(plan, question_id)
        if prompt is not None:
            if not prompt.strip():
                raise ValueError("prompt cannot be empty.")
            target.prompt = prompt.strip()
        if answer_key is not None:
            if not answer_key.strip():
                raise ValueError("answer_key cannot be empty.")
            target.answer_key = answer_key.strip()
        if rubric_criteria is not None:
            cleaned = [c.strip() for c in rubric_criteria if c.strip()]
            if not cleaned:
                raise ValueError("rubric_criteria must not be empty.")
            target.rubric_criteria = cleaned
        if max_score is not None:
            if max_score <= 0:
                raise ValueError("max_score must be positive.")
            target.max_score = max_score
        if teacher_notes is not None:
            target.teacher_notes = teacher_notes.strip()

        target.status = ReviewStatus.EDITED_BY_TEACHER
        plan.section_statuses["assessments"] = ReviewStatus.EDITED_BY_TEACHER
        plan.add_revision(
            actor=f"teacher:{teacher_name or plan.teacher_name}",
            section=f"assessments:{question_id}",
            action="question_edited",
            summary=f"Teacher updated assessment question {question_id}.",
        )
        return target

    def validate_readiness(self, plan: LessonPlan) -> ValidationReport:
        """Validate Kurikulum Merdeka completeness and teacher human-control sign-off."""
        issues: list[ValidationIssue] = []

        fase_info = FASE_METADATA[plan.fase]
        if plan.grade not in fase_info.grades:
            issues.append(
                ValidationIssue(
                    code="FASE_GRADE_MISMATCH",
                    severity="error",
                    section="metadata",
                    message=f"Kelas {plan.grade} tidak sesuai dengan {plan.fase.value} ({fase_info.jenjang}).",
                )
            )

        if not plan.capaian_pembelajaran.strip():
            issues.append(
                ValidationIssue(
                    code="MISSING_CP",
                    severity="error",
                    section="capaian_pembelajaran",
                    message="Capaian Pembelajaran (CP) tidak boleh kosong.",
                )
            )

        if len(plan.tujuan_pembelajaran) < 2:
            issues.append(
                ValidationIssue(
                    code="FEW_TP",
                    severity="warning",
                    section="tujuan_pembelajaran",
                    message="Minimal disarankan 2 Tujuan Pembelajaran (TP) agar alur belajar terukur.",
                )
            )

        if not plan.pertanyaan_pemantik:
            issues.append(
                ValidationIssue(
                    code="MISSING_PEMANTIK",
                    severity="error",
                    section="pertanyaan_pemantik",
                    message="Pertanyaan pemantik diperlukan untuk memicu rasa ingin tahu siswa.",
                )
            )

        phases = {step.phase for step in plan.activities}
        for required_phase in ("Pendahuluan", "Inti", "Penutup"):
            if required_phase not in phases:
                issues.append(
                    ValidationIssue(
                        code="MISSING_ACTIVITY_PHASE",
                        severity="error",
                        section="activities",
                        message=f"Tahap kegiatan '{required_phase}' belum tersedia.",
                    )
                )

        total_activity_minutes = sum(step.duration_minutes for step in plan.activities)
        if total_activity_minutes != plan.duration_minutes:
            issues.append(
                ValidationIssue(
                    code="DURATION_MISMATCH",
                    severity="warning",
                    section="activities",
                    message=(
                        f"Total durasi aktivitas ({total_activity_minutes} menit) berbeda "
                        f"dengan alokasi modul ({plan.duration_minutes} menit)."
                    ),
                )
            )

        if not (
            plan.differentiation.konten.strip()
            and plan.differentiation.proses.strip()
            and plan.differentiation.produk.strip()
        ):
            issues.append(
                ValidationIssue(
                    code="INCOMPLETE_DIFFERENTIATION",
                    severity="error",
                    section="differentiation",
                    message="Diferensiasi konten, proses, dan produk harus terisi lengkap.",
                )
            )

        assessment_types = {q.assessment_type for q in plan.assessments}
        if "formatif" not in assessment_types or "sumatif" not in assessment_types:
            issues.append(
                ValidationIssue(
                    code="INCOMPLETE_ASSESSMENT_TYPES",
                    severity="warning",
                    section="assessments",
                    message="Asesmen sebaiknya mencakup minimal komponen formatif dan sumatif.",
                )
            )

        missing_rubrics = [q.question_id for q in plan.assessments if not q.rubric_criteria]
        if missing_rubrics:
            issues.append(
                ValidationIssue(
                    code="MISSING_RUBRIC",
                    severity="error",
                    section="assessments",
                    message=f"Soal tanpa rubrik penilaian: {', '.join(missing_rubrics)}.",
                )
            )

        hots_count = sum(1 for q in plan.assessments if q.bloom_level.is_hots)
        hots_ratio = round(hots_count / len(plan.assessments), 2) if plan.assessments else 0.0
        if plan.assessments and hots_ratio < 0.25:
            issues.append(
                ValidationIssue(
                    code="LOW_HOTS_RATIO",
                    severity="warning",
                    section="assessments",
                    message="Proporsi soal HOTS (C4-C6) kurang dari 25%.",
                )
            )

        reviewed_sections = sum(
            1
            for sec in CORE_SECTIONS
            if plan.section_statuses.get(sec) != ReviewStatus.DRAFT_AI
        )
        approved_questions = sum(
            1
            for q in plan.assessments
            if q.status in {ReviewStatus.APPROVED, ReviewStatus.LOCKED, ReviewStatus.EDITED_BY_TEACHER}
        )

        unreviewed = [
            sec
            for sec in CORE_SECTIONS
            if plan.section_statuses.get(sec) == ReviewStatus.DRAFT_AI
        ]
        if unreviewed:
            issues.append(
                ValidationIssue(
                    code="UNREVIEWED_AI_DRAFTS",
                    severity="warning",
                    section="human_control",
                    message=(
                        "Bagian berikut masih berstatus Draft AI dan menunggu tinjauan guru: "
                        + ", ".join(unreviewed)
                    ),
                )
            )

        has_errors = any(issue.severity == "error" for issue in issues)
        human_signoff_complete = len(unreviewed) == 0
        pedagogical_valid = not has_errors
        export_ready = pedagogical_valid and human_signoff_complete

        return ValidationReport(
            plan_id=plan.plan_id,
            pedagogical_valid=pedagogical_valid,
            human_signoff_complete=human_signoff_complete,
            export_ready=export_ready,
            reviewed_sections=reviewed_sections,
            total_sections=len(CORE_SECTIONS),
            approved_questions=approved_questions,
            total_questions=len(plan.assessments),
            hots_ratio=hots_ratio,
            issues=issues,
        )

    @staticmethod
    def _assert_valid_section(section: str) -> None:
        if section not in CORE_SECTIONS:
            raise ValueError(
                f"Unknown section '{section}'. Valid sections: {', '.join(CORE_SECTIONS)}"
            )

    @staticmethod
    def _find_question(plan: LessonPlan, question_id: str) -> AssessmentQuestion:
        for question in plan.assessments:
            if question.question_id == question_id:
                return question
        raise KeyError(f"Assessment question '{question_id}' not found.")
