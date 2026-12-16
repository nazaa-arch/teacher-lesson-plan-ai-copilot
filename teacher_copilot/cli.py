"""Command-line interface for Teacher & Lesson-Plan AI Copilot."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .control import LockViolationError, TeacherControlEngine
from .exporter import export_json, export_markdown
from .generator import CopilotGenerator
from .models import CORE_SECTIONS, LessonPlan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="teacher_copilot",
        description=(
            "Indonesian EdTech AI Copilot for Kurikulum Merdeka lesson plans and assessments "
            "with full human teacher control."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # draft
    draft_cmd = sub.add_parser("draft", help="Generate a new Modul Ajar draft.")
    draft_cmd.add_argument("--subject", required=True, help="Subject name (e.g. Matematika, IPA).")
    draft_cmd.add_argument("--fase", required=True, help="Kurikulum Merdeka phase (A-F or Fase D).")
    draft_cmd.add_argument("--grade", type=int, required=True, help="Grade level (1-12).")
    draft_cmd.add_argument("--topic", required=True, help="Lesson topic.")
    draft_cmd.add_argument("--duration", type=int, default=80, help="Total minutes (default: 80).")
    draft_cmd.add_argument("--meetings", type=int, default=1, help="Number of meetings.")
    draft_cmd.add_argument("--teacher", default="Ibu Sari Wulandari", help="Teacher name.")
    draft_cmd.add_argument("--school", default="SMPN 1 Sidoarjo", help="School name.")
    draft_cmd.add_argument("--focus", default="", help="Optional classroom learning focus.")
    draft_cmd.add_argument("--no-hots", action="store_true", help="Exclude HOTS C4-C5 items.")
    draft_cmd.add_argument("--format", choices=("json", "md"), default="json")
    draft_cmd.add_argument("--output", help="Optional output file path.")

    # approve
    approve_cmd = sub.add_parser("approve", help="Approve or lock section(s) of a saved plan.")
    approve_cmd.add_argument("plan_file", help="Path to saved lesson plan JSON.")
    approve_cmd.add_argument(
        "--section",
        default="all",
        choices=("all", *CORE_SECTIONS),
        help="Section to approve (default: all).",
    )
    approve_cmd.add_argument("--teacher", help="Teacher name for the revision log.")
    approve_cmd.add_argument("--lock", action="store_true", help="Lock section against AI edits.")
    approve_cmd.add_argument("--note", default="", help="Optional review note.")

    # edit
    edit_cmd = sub.add_parser("edit", help="Apply a teacher edit to a text section.")
    edit_cmd.add_argument("plan_file", help="Path to saved lesson plan JSON.")
    edit_cmd.add_argument(
        "--section",
        required=True,
        choices=("capaian_pembelajaran", "pemahaman_bermakna"),
        help="Text section to update.",
    )
    edit_cmd.add_argument("--value", required=True, help="Updated text authored by teacher.")
    edit_cmd.add_argument("--teacher", help="Teacher name.")
    edit_cmd.add_argument("--note", default="", help="Optional revision note.")

    # validate
    validate_cmd = sub.add_parser(
        "validate", help="Audit Kurikulum Merdeka completeness and teacher sign-off."
    )
    validate_cmd.add_argument("plan_file", help="Path to saved lesson plan JSON.")
    validate_cmd.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 2 if export_ready is False (e.g., unreviewed AI drafts remain).",
    )

    # export
    export_cmd = sub.add_parser("export", help="Export a saved plan to Markdown or JSON.")
    export_cmd.add_argument("plan_file", help="Path to saved lesson plan JSON.")
    export_cmd.add_argument("--format", choices=("md", "json"), default="md")
    export_cmd.add_argument("--output", help="Optional output file path.")

    # demo
    sub.add_parser(
        "demo",
        help="Run an end-to-end demonstration of AI draft -> teacher edit/lock -> validation.",
    )
    return parser


def _load_plan(path: str | Path) -> LessonPlan:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return LessonPlan.from_dict(raw)


def _save_plan(plan: LessonPlan, path: str | Path) -> None:
    Path(path).write_text(export_json(plan), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    generator = CopilotGenerator()
    control = TeacherControlEngine()

    if args.command == "draft":
        plan = generator.draft_lesson_plan(
            subject=args.subject,
            fase=args.fase,
            grade=args.grade,
            topic=args.topic,
            duration_minutes=args.duration,
            meetings=args.meetings,
            teacher_name=args.teacher,
            school_name=args.school,
            include_hots=not args.no_hots,
            learning_focus=args.focus,
        )
        rendered = export_markdown(plan) if args.format == "md" else export_json(plan)
        if args.output:
            Path(args.output).write_text(rendered, encoding="utf-8")
            print(f"Saved {args.format.upper()} draft to {args.output}")
        else:
            print(rendered)
        return 0

    if args.command == "approve":
        plan = _load_plan(args.plan_file)
        if args.section == "all":
            control.approve_all_sections(plan, teacher_name=args.teacher, lock=args.lock)
        else:
            control.approve_section(
                plan,
                args.section,
                teacher_name=args.teacher,
                lock=args.lock,
                note=args.note,
            )
        _save_plan(plan, args.plan_file)
        print(f"Updated approval status for '{args.section}' in {args.plan_file}.")
        return 0

    if args.command == "edit":
        plan = _load_plan(args.plan_file)
        control.edit_section(
            plan,
            args.section,
            args.value,
            teacher_name=args.teacher,
            note=args.note,
        )
        _save_plan(plan, args.plan_file)
        print(f"Saved teacher edit to '{args.section}' in {args.plan_file}.")
        return 0

    if args.command == "validate":
        plan = _load_plan(args.plan_file)
        report = control.validate_readiness(plan)
        print(
            json.dumps(
                {
                    "plan_id": report.plan_id,
                    "pedagogical_valid": report.pedagogical_valid,
                    "human_signoff_complete": report.human_signoff_complete,
                    "export_ready": report.export_ready,
                    "human_review_percent": report.human_review_percent,
                    "hots_ratio": report.hots_ratio,
                    "issues": [
                        {
                            "code": i.code,
                            "severity": i.severity,
                            "section": i.section,
                            "message": i.message,
                        }
                        for i in report.issues
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        if args.strict and not report.export_ready:
            return 2
        return 0

    if args.command == "export":
        plan = _load_plan(args.plan_file)
        rendered = export_markdown(plan) if args.format == "md" else export_json(plan)
        if args.output:
            Path(args.output).write_text(rendered, encoding="utf-8")
            print(f"Exported {args.format.upper()} to {args.output}")
        else:
            print(rendered)
        return 0

    if args.command == "demo":
        plan = generator.draft_lesson_plan(
            subject="Matematika",
            fase="Fase D",
            grade=8,
            topic="Teorema Pythagoras",
            duration_minutes=80,
            teacher_name="Bu Rina Kusuma",
            school_name="SMPN 2 Sidoarjo",
        )
        control.edit_section(
            plan,
            "pemahaman_bermakna",
            "Teorema Pythagoras membantu siswa mengukur jarak dan kemiringan konstruksi nyata di sekitar sekolah.",
            teacher_name="Bu Rina Kusuma",
            note="Disesuaikan dengan proyek pengukuran halaman sekolah.",
        )
        control.approve_section(
            plan, "pemahaman_bermakna", teacher_name="Bu Rina Kusuma", lock=True
        )
        blocked = False
        try:
            control.ai_regenerate_section(plan, "pemahaman_bermakna")
        except LockViolationError:
            blocked = True

        control.approve_all_sections(plan, teacher_name="Bu Rina Kusuma", lock=True)
        report = control.validate_readiness(plan)
        print(
            f"Demo Plan: {plan.plan_id} | Lock Guard Active: {blocked} | "
            f"Review: {report.human_review_percent}% | Export Ready: {report.export_ready}"
        )
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
