# Teacher & Lesson-Plan AI Copilot (EdTech Indonesia)

[![CI](https://github.com/nazaa-arch/teacher-lesson-plan-ai-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/teacher-lesson-plan-ai-copilot/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

An Indonesian EdTech AI copilot helping teachers author **Kurikulum Merdeka** lesson plans (*Modul Ajar*) and assessments (*Asesmen Diagnostik, Formatif, & Sumatif*) with **full human-in-the-loop teacher control**.

Built around the principle that AI assists teachers with structured drafts, differentiated instruction ideas, and HOTS rubrics—while **every pedagogical decision, edit, lock, and final sign-off stays under the teacher's authority**.

---

## Key Features

- **Kurikulum Merdeka Phase & Subject Engine (`Fase A`–`Fase F`)**:
  - Validates phase-to-grade alignment (`SD` Fase A–C, `SMP` Fase D, `SMA/SMK` Fase E–F).
  - Generates structured *Capaian Pembelajaran (CP)*, *Tujuan Pembelajaran (TP)*, *Pemahaman Bermakna*, *Pertanyaan Pemantik*, *Profil Pelajar Pancasila*, and *Pembelajaran Berdiferensiasi* (Konten, Proses, Produk).
- **Multi-Stage Assessment & HOTS Rubric Builder**:
  - Produces aligned diagnostic, formative, and summative items across Bloom's taxonomy (`C1`–`C6`), complete with scoring rubrics and answer keys.
- **Strict Human-in-the-Loop Control**:
  - Every section carries an explicit review state: `draft_ai`, `edited_by_teacher`, `approved`, or `locked`.
  - **Lock Guard (`LockViolationError`)**: Once a teacher locks a section, AI regeneration is strictly blocked until the teacher explicitly unlocks it.
  - **Immutable Revision Trail**: Tracks every AI draft, teacher edit, approval, lock, and unlock action with timestamps and actor attribution.
  - **Teacher Sign-Off Readiness Gate**: `validate --strict` checks both pedagogical completeness and whether unreviewed `draft_ai` sections remain before export.
- **Dual Stack Architecture**:
  - **Python Standard-Library Core (`teacher_copilot`)**: Zero external dependencies, runnable CLI (`python -m teacher_copilot`), and full `unittest` suite.
  - **TypeScript / Next.js Interactive Workspace (`src/`)**: Accessible App Router dashboard mirroring the Kurikulum Merdeka draft, section lock/approval controls, HOTS metrics, and Markdown preview.

---

## Architecture

```text
teacher-lesson-plan-ai-copilot/
├── teacher_copilot/             # Zero-dependency Python core package
│   ├── __init__.py              # Public API exports
│   ├── __main__.py              # `python -m teacher_copilot` entrypoint
│   ├── models.py                # LessonPlan, AssessmentQuestion, ReviewStatus, RevisionRecord
│   ├── curriculum.py            # Fase A-F metadata, Profil Pelajar Pancasila, Bloom verbs
│   ├── generator.py             # CopilotGenerator for Modul Ajar & assessment drafts
│   ├── control.py               # TeacherControlEngine (edit, approve, lock, validate)
│   ├── exporter.py              # Markdown & JSON Modul Ajar exporters
│   └── cli.py                   # CLI commands: draft, edit, approve, validate, export, demo
├── src/                         # TypeScript / Next.js starter workspace
│   ├── app/                     # Next.js App Router layout, global styles, and home page
│   ├── components/              # Interactive CopilotWorkspace UI with teacher controls
│   └── lib/                     # TypeScript types & mirrored Kurikulum Merdeka engine
├── tests/                       # Comprehensive Python unittest suite
├── package.json
├── tsconfig.json
├── pyproject.toml
├── LICENSE
└── README.md
```

---

## Installation & Quick Start

### Python Core & CLI (Zero Pip Dependencies)

Requires Python 3.10+.

```bash
# Run the built-in end-to-end demo
python -m teacher_copilot demo

# Generate a Kurikulum Merdeka Modul Ajar draft (JSON)
python -m teacher_copilot draft \
  --subject "Matematika" \
  --fase "Fase D" \
  --grade 8 \
  --topic "Teorema Pythagoras" \
  --duration 80 \
  --teacher "Bu Rina Kusuma" \
  --school "SMPN 2 Sidoarjo" \
  --output modul_pythagoras.json

# Edit a section as the teacher
python -m teacher_copilot edit modul_pythagoras.json \
  --section pemahaman_bermakna \
  --value "Teorema Pythagoras membantu siswa mengukur jarak dan kemiringan konstruksi nyata."

# Approve and lock all sections under teacher authority
python -m teacher_copilot approve modul_pythagoras.json --section all --lock

# Validate pedagogical completeness and teacher sign-off
python -m teacher_copilot validate modul_pythagoras.json --strict

# Export to teacher-ready Markdown
python -m teacher_copilot export modul_pythagoras.json --format md --output modul_pythagoras.md
```

### Python Programmatic Usage

```python
from teacher_copilot import CopilotGenerator, TeacherControlEngine, export_markdown

generator = CopilotGenerator()
control = TeacherControlEngine()

plan = generator.draft_lesson_plan(
    subject="Informatika",
    fase="Fase E",
    grade=10,
    topic="Etika Kecerdasan Artifisial",
    duration_minutes=90,
    teacher_name="Pak Andi",
)

control.edit_section(
    plan,
    "pemahaman_bermakna",
    "AI membantu menyusun draf, namun keputusan pedagogis sepenuhnya milik guru.",
)
control.approve_section(plan, "pemahaman_bermakna", lock=True)

# Attempting AI regeneration on a locked section raises LockViolationError
# control.ai_regenerate_section(plan, "pemahaman_bermakna")

report = control.validate_readiness(plan)
print(f"Review progress: {report.human_review_percent}% | Ready: {report.export_ready}")
print(export_markdown(plan))
```

### Next.js / TypeScript Frontend

Requires Node.js 18+.

```bash
npm install
npm run dev
```

Open `http://localhost:3000` to use the interactive Teacher Copilot workspace.

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

---

## License

MIT License — Copyright (c) 2026 Muhammad Naza Firmansyah. See [LICENSE](LICENSE).
