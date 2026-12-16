"""AI Copilot generator producing editable Kurikulum Merdeka drafts."""

from __future__ import annotations

import uuid

from .curriculum import (
    BLOOM_OPERATIONAL_VERBS,
    FASE_METADATA,
    resolve_subject_template,
    validate_grade_for_fase,
)
from .models import (
    AssessmentQuestion,
    BloomLevel,
    DifferentiationProfile,
    FaseKurikulum,
    LearningActivityStep,
    LessonPlan,
    ReviewStatus,
)


class CopilotGenerator:
    """Generates structured Modul Ajar and assessment drafts for teacher review."""

    def draft_lesson_plan(
        self,
        *,
        subject: str,
        fase: FaseKurikulum | str,
        grade: int,
        topic: str,
        duration_minutes: int = 80,
        meetings: int = 1,
        teacher_name: str = "Ibu/Bapak Guru",
        school_name: str = "Sekolah Mitra Merdeka",
        include_hots: bool = True,
        learning_focus: str = "",
    ) -> LessonPlan:
        """Create an initial AI-assisted Modul Ajar draft with every section editable."""
        if not subject.strip():
            raise ValueError("subject must not be empty.")
        if not topic.strip():
            raise ValueError("topic must not be empty.")
        if duration_minutes < 30:
            raise ValueError("duration_minutes must be at least 30 minutes.")
        if meetings < 1:
            raise ValueError("meetings must be at least 1.")

        parsed_fase = (
            fase if isinstance(fase, FaseKurikulum) else FaseKurikulum.parse(str(fase))
        )
        validate_grade_for_fase(parsed_fase, grade)

        fase_info = FASE_METADATA[parsed_fase]
        template = resolve_subject_template(subject)
        clean_subject = subject.strip()
        clean_topic = topic.strip()

        cp_text = template.cp_template.format(
            fase=parsed_fase.value,
            jenjang=fase_info.jenjang,
            topic=clean_topic,
        )
        if learning_focus.strip():
            cp_text = f"{cp_text} Penekanan khusus kelas: {learning_focus.strip()}."

        tp_list = self._build_tujuan_pembelajaran(
            topic=clean_topic,
            subject=clean_subject,
            parsed_fase=parsed_fase,
            include_hots=include_hots,
        )
        pemahaman = template.meaningful_understanding.format(topic=clean_topic)
        pemantik = [
            f"Mengapa pemahaman tentang {clean_topic} penting dalam keseharian kita?",
            f"Masalah nyata apa di lingkungan sekitar yang dapat diselesaikan dengan konsep {clean_topic}?",
            f"Bagaimana cara kita membuktikan bahwa solusi terkait {clean_topic} sudah tepat dan adil?",
        ]
        activities = self._build_activities(
            topic=clean_topic,
            duration_minutes=duration_minutes,
            core_method=template.core_method,
            pedagogical_focus=fase_info.pedagogical_focus,
        )
        differentiation = DifferentiationProfile(
            konten=(
                f"Sediakan bahan ajar {clean_topic} dalam 3 format: ringkasan visual/infografis, "
                "teks langkah-demi-langkah, dan studi kasus pengayaan."
            ),
            proses=(
                "Kelompok kesiapan awal mendapat kartu pemantik terstruktur; kelompok mahir "
                "melakukan eksplorasi masalah terbuka dengan bimbingan minimal."
            ),
            produk=(
                f"Peserta didik memilih format unjuk kerja {clean_topic}: poster analisis, "
                "presentasi singkat, atau uraian tertulis terstruktur."
            ),
        )
        assessments = self.draft_assessment_pack(
            subject=clean_subject,
            topic=clean_topic,
            fase=parsed_fase,
            include_hots=include_hots,
        )

        plan_id = f"MA-{parsed_fase.name.replace('FASE_', '')}-{uuid.uuid4().hex[:6].upper()}"
        plan = LessonPlan(
            plan_id=plan_id,
            title=f"Modul Ajar {clean_subject}: {clean_topic}",
            subject=clean_subject,
            fase=parsed_fase,
            grade=grade,
            topic=clean_topic,
            duration_minutes=duration_minutes,
            meetings=meetings,
            teacher_name=teacher_name.strip() or "Ibu/Bapak Guru",
            school_name=school_name.strip(),
            capaian_pembelajaran=cp_text,
            tujuan_pembelajaran=tp_list,
            pemahaman_bermakna=pemahaman,
            pertanyaan_pemantik=pemantik,
            profil_pelajar_pancasila=list(template.default_profil),
            activities=activities,
            differentiation=differentiation,
            assessments=assessments,
        )
        plan.add_revision(
            actor="ai-copilot",
            section="all",
            action="draft_generated",
            summary=(
                f"Generated initial Kurikulum Merdeka draft for {clean_subject} "
                f"({parsed_fase.value}, Kelas {grade}) on '{clean_topic}'."
            ),
        )
        return plan

    def draft_assessment_pack(
        self,
        *,
        subject: str,
        topic: str,
        fase: FaseKurikulum,
        include_hots: bool = True,
    ) -> list[AssessmentQuestion]:
        """Generate diagnostic, formative, and summative items aligned to Bloom levels."""
        c2_verb = BLOOM_OPERATIONAL_VERBS[BloomLevel.C2][0]
        c3_verb = BLOOM_OPERATIONAL_VERBS[BloomLevel.C3][0]
        c4_verb = BLOOM_OPERATIONAL_VERBS[BloomLevel.C4][0]
        c5_verb = BLOOM_OPERATIONAL_VERBS[BloomLevel.C5][0]

        questions = [
            AssessmentQuestion(
                question_id="Q1-DIAG",
                assessment_type="diagnostik",
                question_format="pilihan_ganda",
                bloom_level=BloomLevel.C2,
                prompt=(
                    f"[Diagnostik Awal - {subject}] Manakah pernyataan yang paling tepat untuk "
                    f"{c2_verb} konsep dasar '{topic}' sebelum mempelajari kasus lanjutan?"
                ),
                options=[
                    f"A. Menghubungkan {topic} dengan prinsip dasar yang tepat dan bukti relevan",
                    f"B. Menghafal istilah {topic} tanpa memahami konteks penggunaannya",
                    f"C. Mengabaikan hubungan antara {topic} dan permasalahan nyata",
                    f"D. Menggunakan asumsi pribadi tanpa memeriksa fakta {topic}",
                ],
                answer_key="A",
                rubric_criteria=[
                    "Skor 10: Memilih A dan mampu memberi alasan singkat yang relevan.",
                    "Skor 0: Memilih opsi lain (indikasi perlu penguatan konsep prasyarat).",
                ],
                max_score=10,
                status=ReviewStatus.DRAFT_AI,
            ),
            AssessmentQuestion(
                question_id="Q2-FORM",
                assessment_type="formatif",
                question_format="uraian",
                bloom_level=BloomLevel.C3,
                prompt=(
                    f"[Formatif - {fase.value}] Sajikan satu contoh penerapan '{topic}' pada konteks "
                    f"keseharian siswa untuk {c3_verb} konsep yang baru dipelajari."
                ),
                answer_key=(
                    f"Jawaban memuat definisi operasional {topic}, langkah penerapan runtut, "
                    "dan contoh konkret yang logis."
                ),
                rubric_criteria=[
                    "4 (Sangat Baik): Contoh tepat, langkah runtut, dan disertai penjelasan sebab-akibat.",
                    "3 (Baik): Contoh tepat dan langkah cukup jelas.",
                    "2 (Cukup): Contoh kurang spesifik atau terdapat kekeliruan minor.",
                    "1 (Perlu Bimbingan): Belum menunjukkan pemahaman konsep inti.",
                ],
                max_score=20,
                status=ReviewStatus.DRAFT_AI,
            ),
        ]

        if include_hots:
            questions.extend(
                [
                    AssessmentQuestion(
                        question_id="Q3-SUM-HOTS",
                        assessment_type="sumatif",
                        question_format="uraian",
                        bloom_level=BloomLevel.C4,
                        prompt=(
                            f"[Sumatif HOTS C4] Diberikan dua skenario berbeda mengenai '{topic}'. "
                            f"Silakan {c4_verb} faktor penyebab perbedaan hasil pada kedua skenario tersebut "
                            "dan tunjukkan bukti pendukungnya."
                        ),
                        answer_key=(
                            f"Peserta didik membandingkan variabel kunci pada {topic}, mengidentifikasi "
                            "faktor pembeda utama, dan menarik kesimpulan berbasis data/teks."
                        ),
                        rubric_criteria=[
                            "10: Analisis faktor akurat dengan bukti eksplisit dan perbandingan logis.",
                            "7: Analisis cukup tepat namun bukti kurang lengkap.",
                            "4: Hanya mendeskripsikan skenario tanpa membandingkan penyebab.",
                        ],
                        max_score=35,
                        status=ReviewStatus.DRAFT_AI,
                    ),
                    AssessmentQuestion(
                        question_id="Q4-SUM-EVAL",
                        assessment_type="sumatif",
                        question_format="proyek",
                        bloom_level=BloomLevel.C5,
                        prompt=(
                            f"[Sumatif HOTS C5] Sebagai tim kecil, {c5_verb} kelayakan sebuah solusi "
                            f"berbasis '{topic}' untuk lingkungan sekolahmu, lalu susun rekomendasi perbaikan."
                        ),
                        answer_key=(
                            f"Menyajikan kriteria evaluasi yang jelas, menilai kelebihan/kekurangan solusi "
                            f"{topic}, dan memberi minimal dua rekomendasi perbaikan yang realistis."
                        ),
                        rubric_criteria=[
                            "Kriteria Evaluasi (15 poin): Jelas, relevan, dan terukur.",
                            "Kedalaman Kritik & Bukti (10 poin): Berbasis observasi nyata.",
                            "Rekomendasi Perbaikan (10 poin): Praktis dan berdampak.",
                        ],
                        max_score=35,
                        status=ReviewStatus.DRAFT_AI,
                    ),
                ]
            )
        else:
            questions.append(
                AssessmentQuestion(
                    question_id="Q3-SUM",
                    assessment_type="sumatif",
                    question_format="uraian",
                    bloom_level=BloomLevel.C3,
                    prompt=(
                        f"[Sumatif] Jelaskan langkah utama menyelesaikan persoalan '{topic}' "
                        "serta berikan satu contoh hasilnya."
                    ),
                    answer_key=(
                        f"Memuat urutan langkah kerja {topic} yang benar serta contoh hasil yang sesuai."
                    ),
                    rubric_criteria=[
                        "20: Langkah lengkap, akurat, dan contoh tepat.",
                        "12: Langkah cukup lengkap dengan kekeliruan minor.",
                        "5: Perlu pendampingan ulang pada konsep dasar.",
                    ],
                    max_score=30,
                    status=ReviewStatus.DRAFT_AI,
                )
            )

        return questions

    def _build_tujuan_pembelajaran(
        self,
        *,
        topic: str,
        subject: str,
        parsed_fase: FaseKurikulum,
        include_hots: bool,
    ) -> list[str]:
        tp = [
            f"Peserta didik mampu menjelaskan konsep inti {topic} dalam mata pelajaran {subject} ({parsed_fase.value}) dengan bahasa sendiri secara tepat.",
            f"Peserta didik mampu menerapkan prinsip {topic} untuk menyelesaikan permasalahan kontekstual secara mandiri maupun kolaboratif.",
        ]
        if include_hots:
            tp.append(
                f"Peserta didik mampu menganalisis serta mengevaluasi studi kasus terkait {topic} berbasis bukti dan mempresentasikan rekomendasinya."
            )
        return tp

    def _build_activities(
        self,
        *,
        topic: str,
        duration_minutes: int,
        core_method: str,
        pedagogical_focus: str,
    ) -> list[LearningActivityStep]:
        intro_min = max(10, round(duration_minutes * 0.15))
        closing_min = max(10, round(duration_minutes * 0.15))
        core_min = max(10, duration_minutes - intro_min - closing_min)

        return [
            LearningActivityStep(
                phase="Pendahuluan",
                duration_minutes=intro_min,
                teacher_action=(
                    f"Membuka kelas dengan salam, asesmen diagnostik singkat, dan pertanyaan pemantik tentang {topic}."
                ),
                student_action=(
                    f"Menjawab pertanyaan pemantik, mengaitkan pengalaman awal dengan {topic}, dan menyepakati tujuan belajar."
                ),
                differentiation_note="Gunakan bantuan visual/kata kunci bagi peserta didik yang membutuhkan penguatan awal.",
                status=ReviewStatus.DRAFT_AI,
            ),
            LearningActivityStep(
                phase="Inti",
                duration_minutes=core_min,
                teacher_action=(
                    f"Memfasilitasi {core_method} dengan penekanan {pedagogical_focus} dan memberi umpan balik formatif."
                ),
                student_action=(
                    f"Mengeksplorasi materi {topic}, berdiskusi dalam kelompok heterogen, menyusun temuan, dan mempresentasikan hasil."
                ),
                differentiation_note="Berikan kartu panduan bertingkat (scaffolding) atau tantangan pengayaan sesuai kesiapan.",
                status=ReviewStatus.DRAFT_AI,
            ),
            LearningActivityStep(
                phase="Penutup",
                duration_minutes=closing_min,
                teacher_action=(
                    f"Memandu sintesis kesimpulan {topic}, refleksi metakognitif, dan menyampaikan tindak lanjut pertemuan berikutnya."
                ),
                student_action=(
                    f"Menuliskan satu hal yang dipahami, satu pertanyaan tersisa tentang {topic}, dan umpan balik proses belajar."
                ),
                differentiation_note="Refleksi dapat disampaikan lisan, tulisan singkat, atau kartu exit ticket.",
                status=ReviewStatus.DRAFT_AI,
            ),
        ]
