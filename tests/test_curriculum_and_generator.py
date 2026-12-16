"""Unit tests for Kurikulum Merdeka curriculum rules and AI draft generation."""

from __future__ import annotations

import unittest

from teacher_copilot import (
    CopilotGenerator,
    FaseKurikulum,
    LessonPlan,
    ReviewStatus,
    list_supported_subjects,
)
from teacher_copilot.curriculum import infer_fase_from_grade


class TestCurriculumAndGenerator(unittest.TestCase):
    def setUp(self) -> None:
        self.generator = CopilotGenerator()

    def test_fase_parsing_and_grade_inference(self) -> None:
        self.assertEqual(FaseKurikulum.parse("d"), FaseKurikulum.FASE_D)
        self.assertEqual(FaseKurikulum.parse("Fase E"), FaseKurikulum.FASE_E)
        self.assertEqual(infer_fase_from_grade(1), FaseKurikulum.FASE_A)
        self.assertEqual(infer_fase_from_grade(8), FaseKurikulum.FASE_D)
        self.assertEqual(infer_fase_from_grade(12), FaseKurikulum.FASE_F)

        with self.assertRaises(ValueError):
            FaseKurikulum.parse("Fase Z")
        with self.assertRaises(ValueError):
            infer_fase_from_grade(13)

    def test_draft_lesson_plan_structure_and_defaults(self) -> None:
        plan = self.generator.draft_lesson_plan(
            subject="Matematika",
            fase="Fase D",
            grade=8,
            topic="Teorema Pythagoras",
            duration_minutes=80,
            meetings=2,
            teacher_name="Bu Rina",
            school_name="SMPN 1 Sidoarjo",
        )

        self.assertTrue(plan.plan_id.startswith("MA-D-"))
        self.assertEqual(plan.fase, FaseKurikulum.FASE_D)
        self.assertEqual(sum(step.duration_minutes for step in plan.activities), 80)
        self.assertEqual([s.phase for s in plan.activities], ["Pendahuluan", "Inti", "Penutup"])
        self.assertGreaterEqual(len(plan.tujuan_pembelajaran), 3)
        self.assertTrue(any(q.bloom_level.is_hots for q in plan.assessments))
        self.assertTrue(
            all(status == ReviewStatus.DRAFT_AI for status in plan.section_statuses.values())
        )
        self.assertEqual(len(plan.revisions), 1)
        self.assertEqual(plan.revisions[0].actor, "ai-copilot")

    def test_grade_fase_mismatch_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.generator.draft_lesson_plan(
                subject="IPA",
                fase="Fase A",
                grade=9,
                topic="Ekosistem",
            )

    def test_empty_inputs_and_short_duration_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.generator.draft_lesson_plan(
                subject=" ",
                fase="Fase D",
                grade=7,
                topic="Aljabar",
            )
        with self.assertRaises(ValueError):
            self.generator.draft_lesson_plan(
                subject="IPA",
                fase="Fase D",
                grade=7,
                topic="Kalor",
                duration_minutes=15,
            )

    def test_unknown_subject_uses_generic_template_and_roundtrips_json(self) -> None:
        self.assertIn("Informatika", list_supported_subjects())
        plan = self.generator.draft_lesson_plan(
            subject="Seni Budaya",
            fase="E",
            grade=10,
            topic="Batik Kontemporer",
            include_hots=False,
        )
        self.assertFalse(any(q.bloom_level.is_hots for q in plan.assessments))

        rehydrated = LessonPlan.from_dict(plan.to_dict())
        self.assertEqual(rehydrated.plan_id, plan.plan_id)
        self.assertEqual(rehydrated.topic, "Batik Kontemporer")
        self.assertEqual(len(rehydrated.assessments), len(plan.assessments))


if __name__ == "__main__":
    unittest.main()
