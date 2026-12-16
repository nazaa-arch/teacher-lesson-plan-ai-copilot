export type FaseKurikulum =
  | "Fase A"
  | "Fase B"
  | "Fase C"
  | "Fase D"
  | "Fase E"
  | "Fase F";

export type BloomLevel = "C1" | "C2" | "C3" | "C4" | "C5" | "C6";

export type ReviewStatus =
  | "draft_ai"
  | "edited_by_teacher"
  | "approved"
  | "locked";

export type CoreSectionKey =
  | "capaian_pembelajaran"
  | "tujuan_pembelajaran"
  | "pemahaman_bermakna"
  | "pertanyaan_pemantik"
  | "activities"
  | "differentiation"
  | "assessments";

export interface DifferentiationProfile {
  konten: string;
  proses: string;
  produk: string;
}

export interface LearningActivityStep {
  phase: "Pendahuluan" | "Inti" | "Penutup";
  duration_minutes: number;
  teacher_action: string;
  student_action: string;
  differentiation_note: string;
  status: ReviewStatus;
  locked: boolean;
}

export interface AssessmentQuestion {
  question_id: string;
  assessment_type: "diagnostik" | "formatif" | "sumatif";
  question_format: "pilihan_ganda" | "uraian" | "proyek" | "observasi";
  bloom_level: BloomLevel;
  prompt: string;
  options?: string[];
  answer_key: string;
  rubric_criteria: string[];
  max_score: number;
  status: ReviewStatus;
  teacher_notes: string;
  locked: boolean;
}

export interface RevisionRecord {
  timestamp: string;
  actor: string;
  section: string;
  action: string;
  summary: string;
}

export interface LessonPlan {
  plan_id: string;
  title: string;
  subject: string;
  fase: FaseKurikulum;
  grade: number;
  topic: string;
  duration_minutes: number;
  meetings: number;
  teacher_name: string;
  school_name: string;
  capaian_pembelajaran: string;
  tujuan_pembelajaran: string[];
  pemahaman_bermakna: string;
  pertanyaan_pemantik: string[];
  profil_pelajar_pancasila: string[];
  activities: LearningActivityStep[];
  differentiation: DifferentiationProfile;
  assessments: AssessmentQuestion[];
  section_statuses: Record<CoreSectionKey, ReviewStatus>;
  section_locks: Record<CoreSectionKey, boolean>;
  revisions: RevisionRecord[];
  created_at: string;
  updated_at: string;
}

export interface ValidationIssue {
  code: string;
  severity: "error" | "warning";
  section: string;
  message: string;
}

export interface ValidationReport {
  plan_id: string;
  pedagogical_valid: boolean;
  human_signoff_complete: boolean;
  export_ready: boolean;
  reviewed_sections: number;
  total_sections: number;
  human_review_percent: number;
  hots_ratio: number;
  issues: ValidationIssue[];
}

export interface DraftInput {
  subject: string;
  fase: FaseKurikulum;
  grade: number;
  topic: string;
  duration_minutes: number;
  meetings: number;
  teacher_name: string;
  school_name: string;
  include_hots: boolean;
  learning_focus?: string;
}
