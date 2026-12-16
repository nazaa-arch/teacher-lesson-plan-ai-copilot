import type {
  AssessmentQuestion,
  BloomLevel,
  CoreSectionKey,
  DraftInput,
  FaseKurikulum,
  LessonPlan,
  ReviewStatus,
  ValidationIssue,
  ValidationReport,
} from "./types";

export const CORE_SECTIONS: readonly CoreSectionKey[] = [
  "capaian_pembelajaran",
  "tujuan_pembelajaran",
  "pemahaman_bermakna",
  "pertanyaan_pemantik",
  "activities",
  "differentiation",
  "assessments",
] as const;

export const FASE_METADATA: Record<
  FaseKurikulum,
  { jenjang: string; grades: number[]; pedagogicalFocus: string }
> = {
  "Fase A": {
    jenjang: "SD/MI",
    grades: [1, 2],
    pedagogicalFocus: "Literasi awal, numerasi konkret, dan eksplorasi lingkungan terdekat.",
  },
  "Fase B": {
    jenjang: "SD/MI",
    grades: [3, 4],
    pedagogicalFocus: "Pemahaman konsep dasar, inkuiri terbimbing, dan kolaborasi kelompok kecil.",
  },
  "Fase C": {
    jenjang: "SD/MI",
    grades: [5, 6],
    pedagogicalFocus: "Penalaran logis, pemecahan masalah kontekstual, dan kemandirian belajar.",
  },
  "Fase D": {
    jenjang: "SMP/MTs",
    grades: [7, 8, 9],
    pedagogicalFocus: "Analisis lintas konteks, proyek kolaboratif, dan argumentasi berbasis bukti.",
  },
  "Fase E": {
    jenjang: "SMA/MA/SMK",
    grades: [10],
    pedagogicalFocus: "Fondasi disipliner mendalam, riset sederhana, dan refleksi metakognitif.",
  },
  "Fase F": {
    jenjang: "SMA/MA/SMK",
    grades: [11, 12],
    pedagogicalFocus: "Sintesis tingkat lanjut, pemecahan masalah kompleks, dan kesiapan pasca-sekolah.",
  },
};

const SUBJECT_METHODS: Record<string, { method: string; profil: string[] }> = {
  Matematika: {
    method: "Problem-Based Learning (PBL) dengan representasi visual & diskusi strategi",
    profil: ["Bernalar Kritis", "Mandiri", "Bergotong Royong"],
  },
  "Bahasa Indonesia": {
    method: "Genre-Based Pedagogy & lokakarya menulis berbasis umpan balik sejawat",
    profil: ["Bernalar Kritis", "Kreatif", "Berkebinekaan Global"],
  },
  IPA: {
    method: "Inquiry-Based Learning melalui observasi, hipotesis, dan eksperimen terpandu",
    profil: ["Bernalar Kritis", "Bergotong Royong", "Kreatif"],
  },
  IPS: {
    method: "Studi kasus kontekstual & diskusi perspektif multipihak",
    profil: ["Berkebinekaan Global", "Bernalar Kritis", "Bergotong Royong"],
  },
  Informatika: {
    method: "Project-Based Learning (PjBL) dengan dekomposisi masalah & peer review",
    profil: ["Bernalar Kritis", "Kreatif", "Mandiri"],
  },
  "Pendidikan Pancasila": {
    method: "Simulasi musyawarah & analisis dilema etika kontekstual",
    profil: [
      "Beriman, Bertakwa kepada Tuhan YME, dan Berakhlak Mulia",
      "Berkebinekaan Global",
      "Bergotong Royong",
    ],
  },
};

export function isHotsLevel(level: BloomLevel): boolean {
  return level === "C4" || level === "C5" || level === "C6";
}

function nowIso(): string {
  return new Date().toISOString();
}

export function createLessonPlanDraft(input: DraftInput): LessonPlan {
  const faseInfo = FASE_METADATA[input.fase];
  if (!faseInfo.grades.includes(input.grade)) {
    throw new Error(
      `${input.fase} (${faseInfo.jenjang}) hanya mencakup kelas ${faseInfo.grades.join(", ")}.`
    );
  }
  const cleanTopic = input.topic.trim();
  const cleanSubject = input.subject.trim();
  if (!cleanTopic || !cleanSubject) {
    throw new Error("Mata pelajaran dan topik wajib diisi.");
  }

  const subjectMeta = SUBJECT_METHODS[cleanSubject] ?? {
    method: "Pembelajaran aktif berbasis masalah & refleksi terbimbing",
    profil: ["Bernalar Kritis", "Mandiri", "Kreatif"],
  };

  const introMin = Math.max(10, Math.round(input.duration_minutes * 0.15));
  const closingMin = Math.max(10, Math.round(input.duration_minutes * 0.15));
  const coreMin = Math.max(10, input.duration_minutes - introMin - closingMin);

  const focusNote = input.learning_focus?.trim()
    ? ` Penekanan khusus kelas: ${input.learning_focus.trim()}.`
    : "";

  const assessments: AssessmentQuestion[] = [
    {
      question_id: "Q1-DIAG",
      assessment_type: "diagnostik",
      question_format: "pilihan_ganda",
      bloom_level: "C2",
      prompt: `[Diagnostik Awal - ${cleanSubject}] Manakah pernyataan yang paling tepat untuk menjelaskan konsep dasar '${cleanTopic}'?`,
      options: [
        `A. Menghubungkan ${cleanTopic} dengan prinsip dasar yang tepat dan bukti relevan`,
        `B. Menghafal istilah ${cleanTopic} tanpa memahami konteks penggunaannya`,
        `C. Mengabaikan hubungan antara ${cleanTopic} dan permasalahan nyata`,
        `D. Menggunakan asumsi pribadi tanpa memeriksa fakta ${cleanTopic}`,
      ],
      answer_key: "A",
      rubric_criteria: [
        "Skor 10: Memilih A dan mampu memberi alasan singkat yang relevan.",
        "Skor 0: Memilih opsi lain (indikasi perlu penguatan prasyarat).",
      ],
      max_score: 10,
      status: "draft_ai",
      teacher_notes: "",
      locked: false,
    },
    {
      question_id: "Q2-FORM",
      assessment_type: "formatif",
      question_format: "uraian",
      bloom_level: "C3",
      prompt: `[Formatif - ${input.fase}] Sajikan satu contoh penerapan '${cleanTopic}' pada konteks keseharian siswa.`,
      answer_key: `Memuat definisi operasional ${cleanTopic}, langkah penerapan runtut, dan contoh konkret.`,
      rubric_criteria: [
        "4 (Sangat Baik): Contoh tepat, langkah runtut, disertai penjelasan sebab-akibat.",
        "3 (Baik): Contoh tepat dan langkah cukup jelas.",
        "2 (Cukup): Contoh kurang spesifik.",
      ],
      max_score: 20,
      status: "draft_ai",
      teacher_notes: "",
      locked: false,
    },
  ];

  if (input.include_hots) {
    assessments.push(
      {
        question_id: "Q3-SUM-HOTS",
        assessment_type: "sumatif",
        question_format: "uraian",
        bloom_level: "C4",
        prompt: `[Sumatif HOTS C4] Analisislah dua skenario berbeda mengenai '${cleanTopic}' dan tunjukkan faktor pembeda utamanya berdasarkan bukti.`,
        answer_key: `Membandingkan variabel kunci ${cleanTopic} dan menyimpulkan berbasis bukti.`,
        rubric_criteria: [
          "10: Analisis akurat dengan bukti eksplisit.",
          "7: Analisis cukup tepat namun bukti kurang lengkap.",
        ],
        max_score: 35,
        status: "draft_ai",
        teacher_notes: "",
        locked: false,
      },
      {
        question_id: "Q4-SUM-EVAL",
        assessment_type: "sumatif",
        question_format: "proyek",
        bloom_level: "C5",
        prompt: `[Sumatif HOTS C5] Evaluasilah kelayakan solusi berbasis '${cleanTopic}' untuk lingkungan sekolahmu dan susun dua rekomendasi perbaikan.`,
        answer_key: `Menyajikan kriteria evaluasi jelas, menilai kelebihan/kekurangan, dan memberi rekomendasi realistis.`,
        rubric_criteria: [
          "Kriteria Evaluasi (15): Jelas dan terukur.",
          "Rekomendasi Perbaikan (20): Praktis dan berbasis observasi.",
        ],
        max_score: 35,
        status: "draft_ai",
        teacher_notes: "",
        locked: false,
      }
    );
  }

  const timestamp = nowIso();
  const planId = `MA-${input.fase.replace("Fase ", "")}-${Math.random()
    .toString(36)
    .slice(2, 8)
    .toUpperCase()}`;

  return {
    plan_id: planId,
    title: `Modul Ajar ${cleanSubject}: ${cleanTopic}`,
    subject: cleanSubject,
    fase: input.fase,
    grade: input.grade,
    topic: cleanTopic,
    duration_minutes: input.duration_minutes,
    meetings: input.meetings,
    teacher_name: input.teacher_name.trim() || "Ibu/Bapak Guru",
    school_name: input.school_name.trim(),
    capaian_pembelajaran: `Pada akhir ${input.fase} (${faseInfo.jenjang}), peserta didik mampu memahami, menerapkan, dan merefleksikan konsep ${cleanTopic} secara kontekstual.${focusNote}`,
    tujuan_pembelajaran: [
      `Peserta didik mampu menjelaskan konsep inti ${cleanTopic} dalam ${cleanSubject} (${input.fase}) dengan tepat.`,
      `Peserta didik mampu menerapkan prinsip ${cleanTopic} untuk menyelesaikan masalah kontekstual.`,
      ...(input.include_hots
        ? [
            `Peserta didik mampu menganalisis dan mengevaluasi studi kasus ${cleanTopic} berbasis bukti.`,
          ]
        : []),
    ],
    pemahaman_bermakna: `Penguasaan ${cleanTopic} membantu peserta didik mengambil keputusan logis dan bertanggung jawab dalam kehidupan sehari-hari.`,
    pertanyaan_pemantik: [
      `Mengapa pemahaman tentang ${cleanTopic} penting dalam keseharian kita?`,
      `Masalah nyata apa di lingkungan sekitar yang dapat diselesaikan dengan konsep ${cleanTopic}?`,
    ],
    profil_pelajar_pancasila: subjectMeta.profil,
    activities: [
      {
        phase: "Pendahuluan",
        duration_minutes: introMin,
        teacher_action: `Membuka kelas, melakukan asesmen diagnostik awal, dan menyampaikan pertanyaan pemantik tentang ${cleanTopic}.`,
        student_action: `Menanggapi pertanyaan pemantik dan menyepakati tujuan pembelajaran ${cleanTopic}.`,
        differentiation_note: "Sediakan bantuan visual/kata kunci bagi siswa yang memerlukan penguatan awal.",
        status: "draft_ai",
        locked: false,
      },
      {
        phase: "Inti",
        duration_minutes: coreMin,
        teacher_action: `Memfasilitasi ${subjectMeta.method} (${faseInfo.pedagogicalFocus}) dan memberi umpan balik formatif.`,
        student_action: `Mengeksplorasi ${cleanTopic} dalam kelompok heterogen, menyusun temuan, dan mempresentasikan hasil.`,
        differentiation_note: "Gunakan kartu panduan bertingkat atau tantangan pengayaan sesuai kesiapan siswa.",
        status: "draft_ai",
        locked: false,
      },
      {
        phase: "Penutup",
        duration_minutes: closingMin,
        teacher_action: `Memandu sintesis kesimpulan ${cleanTopic} dan refleksi metakognitif.`,
        student_action: `Menuliskan pemahaman inti dan satu pertanyaan lanjutan tentang ${cleanTopic}.`,
        differentiation_note: "Refleksi boleh berupa exit ticket tertulis, lisan, atau sketsa konsep.",
        status: "draft_ai",
        locked: false,
      },
    ],
    differentiation: {
      konten: `Sediakan materi ${cleanTopic} dalam 3 format: infografis ringkas, teks bertahap, dan studi kasus pengayaan.`,
      proses: "Kelompok kesiapan awal memakai kartu pemantik terstruktur; kelompok mahir mengeksplorasi kasus terbuka.",
      produk: `Siswa memilih format unjuk kerja ${cleanTopic}: poster analisis, presentasi singkat, atau uraian tertulis.`,
    },
    assessments,
    section_statuses: {
      capaian_pembelajaran: "draft_ai",
      tujuan_pembelajaran: "draft_ai",
      pemahaman_bermakna: "draft_ai",
      pertanyaan_pemantik: "draft_ai",
      activities: "draft_ai",
      differentiation: "draft_ai",
      assessments: "draft_ai",
    },
    section_locks: {
      capaian_pembelajaran: false,
      tujuan_pembelajaran: false,
      pemahaman_bermakna: false,
      pertanyaan_pemantik: false,
      activities: false,
      differentiation: false,
      assessments: false,
    },
    revisions: [
      {
        timestamp,
        actor: "ai-copilot",
        section: "all",
        action: "draft_generated",
        summary: `Draf awal Kurikulum Merdeka dibuat untuk ${cleanSubject} (${input.fase}, Kelas ${input.grade}) topik '${cleanTopic}'.`,
      },
    ],
    created_at: timestamp,
    updated_at: timestamp,
  };
}

export function toggleSectionLock(
  plan: LessonPlan,
  section: CoreSectionKey,
  lock: boolean
): LessonPlan {
  const nextStatus: ReviewStatus = lock ? "locked" : "approved";
  const timestamp = nowIso();
  return {
    ...plan,
    section_locks: { ...plan.section_locks, [section]: lock },
    section_statuses: { ...plan.section_statuses, [section]: nextStatus },
    updated_at: timestamp,
    revisions: [
      ...plan.revisions,
      {
        timestamp,
        actor: `teacher:${plan.teacher_name}`,
        section,
        action: lock ? "teacher_locked" : "teacher_unlocked",
        summary: lock
          ? `Guru menyetujui dan mengunci bagian '${section}'.`
          : `Guru membuka kunci bagian '${section}'.`,
      },
    ],
  };
}

export function approveSection(plan: LessonPlan, section: CoreSectionKey): LessonPlan {
  const timestamp = nowIso();
  const isLocked = plan.section_locks[section];
  return {
    ...plan,
    section_statuses: {
      ...plan.section_statuses,
      [section]: isLocked ? "locked" : "approved",
    },
    updated_at: timestamp,
    revisions: [
      ...plan.revisions,
      {
        timestamp,
        actor: `teacher:${plan.teacher_name}`,
        section,
        action: "teacher_approved",
        summary: `Guru menyetujui bagian '${section}'.`,
      },
    ],
  };
}

export function applyTeacherTextEdit(
  plan: LessonPlan,
  section: "capaian_pembelajaran" | "pemahaman_bermakna",
  value: string
): LessonPlan {
  const timestamp = nowIso();
  return {
    ...plan,
    [section]: value,
    section_statuses: {
      ...plan.section_statuses,
      [section]: plan.section_locks[section] ? "locked" : "edited_by_teacher",
    },
    updated_at: timestamp,
    revisions: [
      ...plan.revisions,
      {
        timestamp,
        actor: `teacher:${plan.teacher_name}`,
        section,
        action: "teacher_edited",
        summary: `Guru menyunting langsung bagian '${section}'.`,
      },
    ],
  };
}

export function regenerateUnlockedSection(
  plan: LessonPlan,
  section: CoreSectionKey,
  instruction: string
): LessonPlan {
  if (plan.section_locks[section] || plan.section_statuses[section] === "locked") {
    throw new Error(
      `Bagian '${section}' terkunci oleh guru dan tidak dapat ditimpa oleh AI.`
    );
  }
  const directive = instruction.trim() || "Diperjelas agar lebih kontekstual untuk siswa.";
  const timestamp = nowIso();
  const updated: LessonPlan = {
    ...plan,
    section_statuses: { ...plan.section_statuses, [section]: "draft_ai" },
    updated_at: timestamp,
    revisions: [
      ...plan.revisions,
      {
        timestamp,
        actor: "ai-copilot",
        section,
        action: "ai_regenerated",
        summary: `AI menyusun ulang '${section}' sesuai arahan guru: ${directive}`,
      },
    ],
  };

  if (section === "capaian_pembelajaran") {
    updated.capaian_pembelajaran = `${plan.capaian_pembelajaran.replace(/\.$/, "")} (Penyempurnaan kopilot: ${directive}).`;
  } else if (section === "pemahaman_bermakna") {
    updated.pemahaman_bermakna = `${plan.pemahaman_bermakna.replace(/\.$/, "")} — ${directive}.`;
  } else if (section === "tujuan_pembelajaran") {
    updated.tujuan_pembelajaran = [
      ...plan.tujuan_pembelajaran,
      `Peserta didik mampu merefleksikan penerapan ${plan.topic} sesuai arahan: ${directive}.`,
    ];
  } else if (section === "pertanyaan_pemantik") {
    updated.pertanyaan_pemantik = [
      ...plan.pertanyaan_pemantik,
      `Bagaimana kita mengaitkan ${plan.topic} dengan ${directive}?`,
    ];
  }

  return updated;
}

export function validateLessonPlan(plan: LessonPlan): ValidationReport {
  const issues: ValidationIssue[] = [];
  const faseInfo = FASE_METADATA[plan.fase];
  if (!faseInfo.grades.includes(plan.grade)) {
    issues.push({
      code: "FASE_GRADE_MISMATCH",
      severity: "error",
      section: "metadata",
      message: `Kelas ${plan.grade} tidak sesuai dengan ${plan.fase}.`,
    });
  }
  if (!plan.capaian_pembelajaran.trim()) {
    issues.push({
      code: "MISSING_CP",
      severity: "error",
      section: "capaian_pembelajaran",
      message: "Capaian Pembelajaran tidak boleh kosong.",
    });
  }
  if (plan.tujuan_pembelajaran.length < 2) {
    issues.push({
      code: "FEW_TP",
      severity: "warning",
      section: "tujuan_pembelajaran",
      message: "Disarankan minimal 2 Tujuan Pembelajaran.",
    });
  }
  const hotsCount = plan.assessments.filter((q) => isHotsLevel(q.bloom_level)).length;
  const hotsRatio =
    plan.assessments.length > 0
      ? Number((hotsCount / plan.assessments.length).toFixed(2))
      : 0;

  const reviewed = CORE_SECTIONS.filter(
    (sec) => plan.section_statuses[sec] !== "draft_ai"
  ).length;
  const unreviewed = CORE_SECTIONS.filter(
    (sec) => plan.section_statuses[sec] === "draft_ai"
  );

  if (unreviewed.length > 0) {
    issues.push({
      code: "UNREVIEWED_AI_DRAFTS",
      severity: "warning",
      section: "human_control",
      message: `Bagian masih berstatus Draft AI: ${unreviewed.join(", ")}.`,
    });
  }

  const pedagogicalValid = !issues.some((i) => i.severity === "error");
  const humanSignoffComplete = unreviewed.length === 0;

  return {
    plan_id: plan.plan_id,
    pedagogical_valid: pedagogicalValid,
    human_signoff_complete: humanSignoffComplete,
    export_ready: pedagogicalValid && humanSignoffComplete,
    reviewed_sections: reviewed,
    total_sections: CORE_SECTIONS.length,
    human_review_percent: Number(((reviewed / CORE_SECTIONS.length) * 100).toFixed(1)),
    hots_ratio: hotsRatio,
    issues,
  };
}

export function exportLessonPlanMarkdown(plan: LessonPlan): string {
  const tpLines = plan.tujuan_pembelajaran.map((tp, idx) => `${idx + 1}. ${tp}`).join("\n");
  const pemantikLines = plan.pertanyaan_pemantik.map((q) => `- ${q}`).join("\n");
  const activityLines = plan.activities
    .map(
      (a) =>
        `### ${a.phase} (${a.duration_minutes} menit)\n- **Peran Guru:** ${a.teacher_action}\n- **Aktivitas Siswa:** ${a.student_action}\n- **Diferensiasi:** ${a.differentiation_note}`
    )
    .join("\n\n");
  const assessmentLines = plan.assessments
    .map(
      (q) =>
        `### ${q.question_id} — ${q.assessment_type} (${q.bloom_level}, Maks ${q.max_score})\n${q.prompt}\n- **Kunci:** ${q.answer_key}`
    )
    .join("\n\n");

  return `# ${plan.title}

- **Guru Penyusun:** ${plan.teacher_name}
- **Sekolah:** ${plan.school_name || "-"}
- **Fase / Kelas:** ${plan.fase} / Kelas ${plan.grade}
- **Alokasi:** ${plan.duration_minutes} menit (${plan.meetings} pertemuan)

## Capaian Pembelajaran
${plan.capaian_pembelajaran}

## Tujuan Pembelajaran
${tpLines}

## Pemahaman Bermakna
${plan.pemahaman_bermakna}

## Pertanyaan Pemantik
${pemantikLines}

## Kegiatan Pembelajaran
${activityLines}

## Pembelajaran Berdiferensiasi
- **Konten:** ${plan.differentiation.konten}
- **Proses:** ${plan.differentiation.proses}
- **Produk:** ${plan.differentiation.produk}

## Asesmen
${assessmentLines}
`;
}
