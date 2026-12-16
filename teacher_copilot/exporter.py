"""Exporters for Kurikulum Merdeka Modul Ajar (Markdown & JSON)."""

from __future__ import annotations

import json

from .curriculum import FASE_METADATA
from .models import CORE_SECTIONS, LessonPlan


def export_json(plan: LessonPlan, *, indent: int = 2) -> str:
    """Serialize a LessonPlan to formatted UTF-8 JSON."""
    return json.dumps(plan.to_dict(), ensure_ascii=False, indent=indent)


def export_markdown(plan: LessonPlan) -> str:
    """Render a teacher-ready Indonesian Modul Ajar Markdown document."""
    fase_info = FASE_METADATA[plan.fase]
    lines: list[str] = [
        f"# {plan.title}",
        "",
        f"> ID Modul: `{plan.plan_id}` | Status Kontrol Guru: **Teacher-in-the-Loop**",
        "",
        "## 1. Informasi Umum",
        "",
        "| Komponen | Detail |",
        "| :--- | :--- |",
        f"| Penyusun (Guru) | {plan.teacher_name} |",
        f"| Satuan Pendidikan | {plan.school_name or '-'} |",
        f"| Mata Pelajaran | {plan.subject} |",
        f"| Fase / Kelas | {plan.fase.value} ({fase_info.jenjang}) / Kelas {plan.grade} |",
        f"| Topik / Materi | {plan.topic} |",
        f"| Alokasi Waktu | {plan.duration_minutes} menit ({plan.meetings} pertemuan) |",
        "",
        "### Profil Pelajar Pancasila",
    ]
    for item in plan.profil_pelajar_pancasila:
        lines.append(f"- {item}")

    lines.extend(
        [
            "",
            "## 2. Komponen Inti",
            "",
            f"### Capaian Pembelajaran (CP) `{_status_badge(plan, 'capaian_pembelajaran')}`",
            plan.capaian_pembelajaran,
            "",
            f"### Tujuan Pembelajaran (TP) `{_status_badge(plan, 'tujuan_pembelajaran')}`",
        ]
    )
    for idx, tp in enumerate(plan.tujuan_pembelajaran, start=1):
        lines.append(f"{idx}. {tp}")

    lines.extend(
        [
            "",
            f"### Pemahaman Bermakna `{_status_badge(plan, 'pemahaman_bermakna')}`",
            plan.pemahaman_bermakna,
            "",
            f"### Pertanyaan Pemantik `{_status_badge(plan, 'pertanyaan_pemantik')}`",
        ]
    )
    for question in plan.pertanyaan_pemantik:
        lines.append(f"- {question}")

    lines.extend(
        [
            "",
            f"## 3. Rangkaian Kegiatan Pembelajaran `{_status_badge(plan, 'activities')}`",
            "",
        ]
    )
    for step in plan.activities:
        lines.extend(
            [
                f"### {step.phase} ({step.duration_minutes} menit)",
                f"- **Peran Guru:** {step.teacher_action}",
                f"- **Aktivitas Siswa:** {step.student_action}",
                f"- **Catatan Diferensiasi:** {step.differentiation_note or '-'}",
                "",
            ]
        )

    lines.extend(
        [
            f"## 4. Pembelajaran Berdiferensiasi `{_status_badge(plan, 'differentiation')}`",
            f"- **Diferensiasi Konten:** {plan.differentiation.konten}",
            f"- **Diferensiasi Proses:** {plan.differentiation.proses}",
            f"- **Diferensiasi Produk:** {plan.differentiation.produk}",
            "",
            f"## 5. Asesmen & Rubrik Penilaian `{_status_badge(plan, 'assessments')}`",
            "",
        ]
    )

    for q in plan.assessments:
        hots_tag = " [HOTS]" if q.bloom_level.is_hots else ""
        lines.extend(
            [
                f"### {q.question_id} — {q.assessment_type.title()} ({q.bloom_level.value}{hots_tag}, Skor Maks: {q.max_score})",
                f"**Pertanyaan:** {q.prompt}",
            ]
        )
        if q.options:
            for opt in q.options:
                lines.append(f"- {opt}")
        lines.append(f"- **Kunci / Ekspektasi Jawaban:** {q.answer_key}")
        lines.append("- **Rubrik Penilaian:**")
        for criterion in q.rubric_criteria:
            lines.append(f"  - {criterion}")
        if q.teacher_notes:
            lines.append(f"- **Catatan Guru:** {q.teacher_notes}")
        lines.append("")

    lines.extend(
        [
            "## 6. Kendali Penuh Guru & Jejak Revisi",
            "",
            "| Bagian | Status | Terkunci |",
            "| :--- | :--- | :--- |",
        ]
    )
    for sec in CORE_SECTIONS:
        status = plan.section_statuses[sec].value
        locked = "Ya" if plan.section_locks.get(sec, False) else "Tidak"
        lines.append(f"| {sec} | {status} | {locked} |")

    if plan.revisions:
        lines.extend(["", "### Log Revisi Terbaru"])
        for rev in plan.revisions[-8:]:
            lines.append(
                f"- `{rev.timestamp}` **{rev.actor}** [{rev.action}] `{rev.section}`: {rev.summary}"
            )

    lines.append("")
    return "\n".join(lines)


def _status_badge(plan: LessonPlan, section: str) -> str:
    status = plan.section_statuses[section].value
    lock_tag = " | locked" if plan.section_locks.get(section, False) else ""
    return f"{status}{lock_tag}"
