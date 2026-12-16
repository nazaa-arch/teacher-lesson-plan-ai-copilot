"""Unit tests for teacher-in-the-loop controls, locking, validation, and CLI."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from teacher_copilot import (
    CopilotGenerator,
    LockViolationError,
    ReviewStatus,
    TeacherControlEngine,
    export_markdown,
)
from teacher_copilot.cli import main as cli_main


class TestTeacherControlAndCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.generator = CopilotGenerator()
        self.control = TeacherControlEngine()
        self.plan = self.generator.draft_lesson_plan(
            subject="Informatika",
            fase="Fase E",
            grade=10,
            topic="Etika Kecerdasan Artifisial",
            duration_minutes=90,
            teacher_name="Pak Andi",
            school_name="SMAN 1 Sidoarjo",
        )

    def test_teacher_edit_and_lock_blocks_ai_regeneration(self) -> None:
        self.control.edit_section(
            self.plan,
            "pemahaman_bermakna",
            "AI membantu guru menyusun draf, namun pertimbangan pedagogis tetap berada di tangan guru.",
            teacher_name="Pak Andi",
            note="Penekanan peran guru.",
        )
        self.assertEqual(
            self.plan.section_statuses["pemahaman_bermakna"],
            ReviewStatus.EDITED_BY_TEACHER,
        )

        self.control.approve_section(
            self.plan, "pemahaman_bermakna", teacher_name="Pak Andi", lock=True
        )
        self.assertTrue(self.plan.section_locks["pemahaman_bermakna"])

        with self.assertRaises(LockViolationError):
            self.control.ai_regenerate_section(self.plan, "pemahaman_bermakna")

        self.control.unlock_section(
            self.plan, "pemahaman_bermakna", teacher_name="Pak Andi", reason="Revisi semester"
        )
        self.assertFalse(self.plan.section_locks["pemahaman_bermakna"])
        self.control.ai_regenerate_section(
            self.plan, "pemahaman_bermakna", instruction="Tambahkan studi kasus lokal"
        )
        self.assertEqual(
            self.plan.section_statuses["pemahaman_bermakna"],
            ReviewStatus.DRAFT_AI,
        )

    def test_edit_individual_assessment_question(self) -> None:
        updated = self.control.edit_assessment_question(
            self.plan,
            "Q2-FORM",
            prompt="Berikan contoh penggunaan AI yang tetap menjaga privasi siswa.",
            max_score=25,
            teacher_notes="Cocok untuk diskusi kelompok.",
        )
        self.assertEqual(updated.max_score, 25)
        self.assertEqual(updated.status, ReviewStatus.EDITED_BY_TEACHER)
        self.assertEqual(
            self.plan.section_statuses["assessments"],
            ReviewStatus.EDITED_BY_TEACHER,
        )

        with self.assertRaises(KeyError):
            self.control.edit_assessment_question(self.plan, "Q999", prompt="Tidak ada")

    def test_validation_readiness_requires_human_signoff(self) -> None:
        initial_report = self.control.validate_readiness(self.plan)
        self.assertTrue(initial_report.pedagogical_valid)
        self.assertFalse(initial_report.human_signoff_complete)
        self.assertFalse(initial_report.export_ready)
        self.assertEqual(initial_report.human_review_percent, 0.0)

        self.control.approve_all_sections(self.plan, teacher_name="Pak Andi", lock=True)
        final_report = self.control.validate_readiness(self.plan)
        self.assertTrue(final_report.pedagogical_valid)
        self.assertTrue(final_report.human_signoff_complete)
        self.assertTrue(final_report.export_ready)
        self.assertEqual(final_report.human_review_percent, 100.0)

    def test_markdown_export_contains_kurikulum_merdeka_sections(self) -> None:
        self.control.approve_section(self.plan, "capaian_pembelajaran", lock=True)
        md = export_markdown(self.plan)
        self.assertIn("# Modul Ajar Informatika: Etika Kecerdasan Artifisial", md)
        self.assertIn("## 2. Komponen Inti", md)
        self.assertIn("locked", md)
        self.assertIn("## 6. Kendali Penuh Guru & Jejak Revisi", md)

    def test_cli_workflow_draft_edit_approve_validate_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            plan_path = tmp / "modul.json"
            md_path = tmp / "modul.md"

            rc = cli_main(
                [
                    "draft",
                    "--subject",
                    "Bahasa Indonesia",
                    "--fase",
                    "Fase D",
                    "--grade",
                    "7",
                    "--topic",
                    "Teks Deskripsi",
                    "--output",
                    str(plan_path),
                ]
            )
            self.assertEqual(rc, 0)
            self.assertTrue(plan_path.exists())

            # Strict validation fails with exit code 2 before teacher review
            rc_strict_before = cli_main(["validate", str(plan_path), "--strict"])
            self.assertEqual(rc_strict_before, 2)

            # Edit & approve all sections
            self.assertEqual(
                cli_main(
                    [
                        "edit",
                        str(plan_path),
                        "--section",
                        "pemahaman_bermakna",
                        "--value",
                        "Teks deskripsi membantu pembaca membayangkan objek wisata daerah secara akurat.",
                    ]
                ),
                0,
            )
            self.assertEqual(
                cli_main(["approve", str(plan_path), "--section", "all", "--lock"]),
                0,
            )

            rc_strict_after = cli_main(["validate", str(plan_path), "--strict"])
            self.assertEqual(rc_strict_after, 0)

            self.assertEqual(
                cli_main(
                    ["export", str(plan_path), "--format", "md", "--output", str(md_path)]
                ),
                0,
            )
            self.assertIn("Teks Deskripsi", md_path.read_text(encoding="utf-8"))

            saved = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["section_statuses"]["pemahaman_bermakna"], "locked")

    def test_cli_demo_command(self) -> None:
        self.assertEqual(cli_main(["demo"]), 0)


if __name__ == "__main__":
    unittest.main()
