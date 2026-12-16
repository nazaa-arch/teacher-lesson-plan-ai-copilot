import CopilotWorkspace from "@/components/CopilotWorkspace";

export default function HomePage() {
  return (
    <div className="page-shell">
      <a href="#main-content" className="skip-link visually-hidden">
        Lewati ke konten utama
      </a>
      <header className="site-header">
        <h1>Teacher &amp; Lesson-Plan AI Copilot</h1>
        <p>
          Kopilot penyusun Modul Ajar &amp; Asesmen Kurikulum Merdeka — draf dibantu AI,
          kendali dan persetujuan penuh tetap di tangan guru.
        </p>
      </header>
      <main id="main-content" tabIndex={-1}>
        <CopilotWorkspace />
      </main>
      <footer className="site-footer">
        Selaras dengan prinsip Teacher-in-the-Loop Kurikulum Merdeka &amp; etika AI
        pendidikan Indonesia.
      </footer>
    </div>
  );
}
