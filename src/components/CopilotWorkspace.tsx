"use client";

import { useMemo, useState } from "react";
import {
  FASE_METADATA,
  applyTeacherTextEdit,
  approveSection,
  createLessonPlanDraft,
  exportLessonPlanMarkdown,
  regenerateUnlockedSection,
  toggleSectionLock,
  validateLessonPlan,
} from "@/lib/copilot";
import type {
  CoreSectionKey,
  FaseKurikulum,
  LessonPlan,
  ReviewStatus,
} from "@/lib/types";

const STATUS_LABELS: Record<ReviewStatus, string> = {
  draft_ai: "Draft AI (Perlu Tinjauan)",
  edited_by_teacher: "Diedit Guru",
  approved: "Disetujui Guru",
  locked: "Terkunci oleh Guru",
};

const SUBJECT_OPTIONS = [
  "Matematika",
  "Bahasa Indonesia",
  "IPA",
  "IPS",
  "Informatika",
  "Pendidikan Pancasila",
];

export default function CopilotWorkspace() {
  const [subject, setSubject] = useState("Matematika");
  const [fase, setFase] = useState<FaseKurikulum>("Fase D");
  const [grade, setGrade] = useState(8);
  const [topic, setTopic] = useState("Teorema Pythagoras");
  const [durationMinutes, setDurationMinutes] = useState(80);
  const [teacherName, setTeacherName] = useState("Ibu Sari Wulandari");
  const [schoolName, setSchoolName] = useState("SMPN 1 Sidoarjo");
  const [includeHots, setIncludeHots] = useState(true);

  const [topicTouched, setTopicTouched] = useState(false);
  const [liveStatus, setLiveStatus] = useState("");
  const [exportPreview, setExportPreview] = useState("");

  const [plan, setPlan] = useState<LessonPlan>(() =>
    createLessonPlanDraft({
      subject: "Matematika",
      fase: "Fase D",
      grade: 8,
      topic: "Teorema Pythagoras",
      duration_minutes: 80,
      meetings: 1,
      teacher_name: "Ibu Sari Wulandari",
      school_name: "SMPN 1 Sidoarjo",
      include_hots: true,
    })
  );

  const validation = useMemo(() => validateLessonPlan(plan), [plan]);
  const allowedGrades = FASE_METADATA[fase].grades;
  const topicInvalid = topicTouched && topic.trim().length === 0;

  function handleFaseChange(nextFase: FaseKurikulum) {
    setFase(nextFase);
    const validGrades = FASE_METADATA[nextFase].grades;
    if (!validGrades.includes(grade)) {
      setGrade(validGrades[0]);
    }
  }

  function handleGenerate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setTopicTouched(true);
    if (!topic.trim()) {
      setLiveStatus("Kesalahan: Topik pembelajaran wajib diisi sebelum menyusun draf.");
      return;
    }
    const nextPlan = createLessonPlanDraft({
      subject,
      fase,
      grade,
      topic,
      duration_minutes: durationMinutes,
      meetings: 1,
      teacher_name: teacherName,
      school_name: schoolName,
      include_hots: includeHots,
    });
    setPlan(nextPlan);
    setExportPreview("");
    setLiveStatus(`Draf baru Modul Ajar ${nextPlan.plan_id} berhasil dibuat.`);
  }

  function handleToggleLock(section: CoreSectionKey) {
    const nextLocked = !plan.section_locks[section];
    setPlan((prev) => toggleSectionLock(prev, section, nextLocked));
    setLiveStatus(
      nextLocked
        ? `Bagian ${section} dikunci oleh guru. AI tidak dapat menimpa bagian ini.`
        : `Kunci bagian ${section} dibuka.`
    );
  }

  function handleApprove(section: CoreSectionKey) {
    setPlan((prev) => approveSection(prev, section));
    setLiveStatus(`Bagian ${section} disetujui oleh guru.`);
  }

  function handleRegenerate(section: CoreSectionKey) {
    if (plan.section_locks[section]) {
      setLiveStatus(
        `Aksi ditolak: Bagian ${section} sedang terkunci oleh guru. Buka kunci terlebih dahulu jika ingin menyusun ulang.`
      );
      return;
    }
    setPlan((prev) =>
      regenerateUnlockedSection(
        prev,
        section,
        "Perjelas keterkaitan dengan konteks keseharian siswa Indonesia."
      )
    );
    setLiveStatus(`Kopilot AI menyusun ulang bagian ${section}.`);
  }

  function handleExportMarkdown() {
    setExportPreview(exportLessonPlanMarkdown(plan));
    setLiveStatus("Pratinjau ekspor Markdown Modul Ajar diperbarui.");
  }

  return (
    <div className="workspace-grid">
      <section className="card" aria-labelledby="form-heading">
        <h2 id="form-heading">Parameter Modul Ajar</h2>
        <form onSubmit={handleGenerate} noValidate>
          <div className="field">
            <label htmlFor="subject-select">Mata Pelajaran</label>
            <select
              id="subject-select"
              name="subject"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
            >
              {SUBJECT_OPTIONS.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="fase-select">Fase Kurikulum Merdeka</label>
            <select
              id="fase-select"
              name="fase"
              value={fase}
              onChange={(e) => handleFaseChange(e.target.value as FaseKurikulum)}
            >
              {(Object.keys(FASE_METADATA) as FaseKurikulum[]).map((f) => (
                <option key={f} value={f}>
                  {f} ({FASE_METADATA[f].jenjang})
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="grade-select">Kelas</label>
            <select
              id="grade-select"
              name="grade"
              value={grade}
              onChange={(e) => setGrade(Number(e.target.value))}
            >
              {allowedGrades.map((g) => (
                <option key={g} value={g}>
                  Kelas {g}
                </option>
              ))}
            </select>
          </div>

          <div className="field">
            <label htmlFor="topic-input">
              Topik / Materi <span aria-hidden="true">*</span>
            </label>
            <span id="topic-hint" className="hint">
              Contoh: Teorema Pythagoras, Teks Argumentasi, Siklus Air.
            </span>
            <input
              id="topic-input"
              name="topic"
              type="text"
              required
              value={topic}
              aria-invalid={topicInvalid ? "true" : "false"}
              aria-describedby={topicInvalid ? "topic-hint topic-error" : "topic-hint"}
              onBlur={() => setTopicTouched(true)}
              onChange={(e) => setTopic(e.target.value)}
            />
            {topicInvalid && (
              <div id="topic-error" className="error-msg">
                <span role="img" aria-label="Error">
                  !
                </span>{" "}
                Topik pembelajaran wajib diisi.
              </div>
            )}
          </div>

          <div className="field">
            <label htmlFor="duration-input">Alokasi Waktu (Menit)</label>
            <input
              id="duration-input"
              name="duration"
              type="number"
              min={30}
              max={240}
              value={durationMinutes}
              onChange={(e) => setDurationMinutes(Number(e.target.value) || 80)}
            />
          </div>

          <div className="field">
            <label htmlFor="teacher-input">Nama Guru Penyusun</label>
            <input
              id="teacher-input"
              name="teacher"
              type="text"
              autoComplete="name"
              value={teacherName}
              onChange={(e) => setTeacherName(e.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="school-input">Satuan Pendidikan</label>
            <input
              id="school-input"
              name="school"
              type="text"
              value={schoolName}
              onChange={(e) => setSchoolName(e.target.value)}
            />
          </div>

          <div className="checkbox-row">
            <input
              id="hots-checkbox"
              name="include_hots"
              type="checkbox"
              checked={includeHots}
              onChange={(e) => setIncludeHots(e.target.checked)}
            />
            <label htmlFor="hots-checkbox">Sertakan Asesmen HOTS (C4–C5)</label>
          </div>

          <button type="submit" className="primary">
            Susun Draf Modul Ajar
          </button>
        </form>
      </section>

      <section aria-labelledby="editor-heading">
        <div className="status-bar">
          <div>
            <h2 id="editor-heading" style={{ margin: 0 }}>
              {plan.title}
            </h2>
            <p style={{ margin: "0.2rem 0 0", color: "var(--text-muted)" }}>
              {plan.fase} · Kelas {plan.grade} · {plan.duration_minutes} menit · Guru:{" "}
              <strong>{plan.teacher_name}</strong>
            </p>
          </div>
          <div>
            <strong>Tinjauan Guru: {validation.human_review_percent}%</strong> (
            {validation.reviewed_sections}/{validation.total_sections} bagian) ·{" "}
            <span>HOTS: {Math.round(validation.hots_ratio * 100)}%</span>
          </div>
        </div>

        <div aria-live="polite" className="visually-hidden">
          {liveStatus}
        </div>

        {liveStatus && (
          <div
            role="status"
            style={{
              padding: "0.75rem 1rem",
              borderRadius: "8px",
              background: "#eff6ff",
              border: "1px solid #bfdbfe",
              marginBottom: "1rem",
            }}
          >
            {liveStatus}
          </div>
        )}

        <article className="section-card">
          <div className="section-header">
            <h3>1. Capaian Pembelajaran (CP)</h3>
            <span className={`badge badge-${plan.section_statuses.capaian_pembelajaran}`}>
              {STATUS_LABELS[plan.section_statuses.capaian_pembelajaran]}
            </span>
          </div>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="cp-editor" className="visually-hidden">
              Sunting Capaian Pembelajaran
            </label>
            <textarea
              id="cp-editor"
              value={plan.capaian_pembelajaran}
              onChange={(e) =>
                setPlan((prev) =>
                  applyTeacherTextEdit(prev, "capaian_pembelajaran", e.target.value)
                )
              }
            />
          </div>
          <div className="action-row">
            <button
              type="button"
              className="accent"
              onClick={() => handleApprove("capaian_pembelajaran")}
            >
              Setujui Bagian
            </button>
            <button
              type="button"
              className="secondary"
              aria-pressed={plan.section_locks.capaian_pembelajaran}
              onClick={() => handleToggleLock("capaian_pembelajaran")}
            >
              {plan.section_locks.capaian_pembelajaran ? "Buka Kunci" : "Kunci dari AI"}
            </button>
            <button
              type="button"
              className="secondary"
              aria-disabled={plan.section_locks.capaian_pembelajaran}
              onClick={() => handleRegenerate("capaian_pembelajaran")}
            >
              Minta Kopilot Perhalus
            </button>
          </div>
        </article>

        <article className="section-card">
          <div className="section-header">
            <h3>2. Pemahaman Bermakna</h3>
            <span className={`badge badge-${plan.section_statuses.pemahaman_bermakna}`}>
              {STATUS_LABELS[plan.section_statuses.pemahaman_bermakna]}
            </span>
          </div>
          <div className="field" style={{ marginBottom: 0 }}>
            <label htmlFor="pemahaman-editor" className="visually-hidden">
              Sunting Pemahaman Bermakna
            </label>
            <textarea
              id="pemahaman-editor"
              value={plan.pemahaman_bermakna}
              onChange={(e) =>
                setPlan((prev) =>
                  applyTeacherTextEdit(prev, "pemahaman_bermakna", e.target.value)
                )
              }
            />
          </div>
          <div className="action-row">
            <button
              type="button"
              className="accent"
              onClick={() => handleApprove("pemahaman_bermakna")}
            >
              Setujui Bagian
            </button>
            <button
              type="button"
              className="secondary"
              aria-pressed={plan.section_locks.pemahaman_bermakna}
              onClick={() => handleToggleLock("pemahaman_bermakna")}
            >
              {plan.section_locks.pemahaman_bermakna ? "Buka Kunci" : "Kunci dari AI"}
            </button>
            <button
              type="button"
              className="secondary"
              aria-disabled={plan.section_locks.pemahaman_bermakna}
              onClick={() => handleRegenerate("pemahaman_bermakna")}
            >
              Minta Kopilot Perhalus
            </button>
          </div>
        </article>

        <article className="section-card">
          <div className="section-header">
            <h3>3. Tujuan Pembelajaran &amp; Pemantik</h3>
            <span className={`badge badge-${plan.section_statuses.tujuan_pembelajaran}`}>
              {STATUS_LABELS[plan.section_statuses.tujuan_pembelajaran]}
            </span>
          </div>
          <ul>
            {plan.tujuan_pembelajaran.map((tp, index) => (
              <li key={index}>{tp}</li>
            ))}
          </ul>
          <div className="action-row">
            <button
              type="button"
              className="accent"
              onClick={() => {
                handleApprove("tujuan_pembelajaran");
                handleApprove("pertanyaan_pemantik");
              }}
            >
              Setujui Tujuan &amp; Pemantik
            </button>
            <button
              type="button"
              className="secondary"
              aria-pressed={plan.section_locks.tujuan_pembelajaran}
              onClick={() => handleToggleLock("tujuan_pembelajaran")}
            >
              {plan.section_locks.tujuan_pembelajaran ? "Buka Kunci TP" : "Kunci TP"}
            </button>
          </div>
        </article>

        <article className="section-card">
          <div className="section-header">
            <h3>4. Rangkaian Kegiatan &amp; Asesmen ({plan.assessments.length} Butir)</h3>
            <span className={`badge badge-${plan.section_statuses.assessments}`}>
              {STATUS_LABELS[plan.section_statuses.assessments]}
            </span>
          </div>
          <ul>
            {plan.activities.map((step) => (
              <li key={step.phase}>
                <strong>
                  {step.phase} ({step.duration_minutes} menit):
                </strong>{" "}
                {step.teacher_action}
              </li>
            ))}
          </ul>
          <ul>
            {plan.assessments.map((item) => (
              <li key={item.question_id}>
                <strong>
                  {item.question_id} ({item.assessment_type.toUpperCase()} · {item.bloom_level}):
                </strong>{" "}
                {item.prompt}
              </li>
            ))}
          </ul>
          <div className="action-row">
            <button
              type="button"
              className="accent"
              onClick={() => {
                handleApprove("activities");
                handleApprove("differentiation");
                handleApprove("assessments");
              }}
            >
              Setujui Kegiatan, Diferensiasi &amp; Asesmen
            </button>
            <button type="button" className="secondary" onClick={handleExportMarkdown}>
              Pratinjau Ekspor Markdown
            </button>
          </div>
        </article>

        {exportPreview && (
          <article className="section-card" aria-label="Pratinjau Markdown">
            <h3>Pratinjau Modul Ajar (Markdown)</h3>
            <pre
              style={{
                whiteSpace: "pre-wrap",
                background: "var(--surface-muted)",
                padding: "1rem",
                borderRadius: "8px",
                overflowX: "auto",
              }}
            >
              {exportPreview}
            </pre>
          </article>
        )}
      </section>
    </div>
  );
}
