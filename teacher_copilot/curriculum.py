"""Kurikulum Merdeka reference data, phase metadata, and subject templates."""

from __future__ import annotations

from dataclasses import dataclass

from .models import BloomLevel, FaseKurikulum


@dataclass(frozen=True)
class FaseInfo:
    """Metadata describing a Kurikulum Merdeka developmental phase."""

    fase: FaseKurikulum
    jenjang: str
    grades: tuple[int, ...]
    jp_minutes: int
    pedagogical_focus: str


FASE_METADATA: dict[FaseKurikulum, FaseInfo] = {
    FaseKurikulum.FASE_A: FaseInfo(
        fase=FaseKurikulum.FASE_A,
        jenjang="SD/MI",
        grades=(1, 2),
        jp_minutes=35,
        pedagogical_focus="Literasi awal, numerasi konkret, dan eksplorasi lingkungan terdekat.",
    ),
    FaseKurikulum.FASE_B: FaseInfo(
        fase=FaseKurikulum.FASE_B,
        jenjang="SD/MI",
        grades=(3, 4),
        jp_minutes=35,
        pedagogical_focus="Pemahaman konsep dasar, inkuiri terbimbing, dan kolaborasi kelompok kecil.",
    ),
    FaseKurikulum.FASE_C: FaseInfo(
        fase=FaseKurikulum.FASE_C,
        jenjang="SD/MI",
        grades=(5, 6),
        jp_minutes=35,
        pedagogical_focus="Penalaran logis, pemecahan masalah kontekstual, dan kemandirian belajar.",
    ),
    FaseKurikulum.FASE_D: FaseInfo(
        fase=FaseKurikulum.FASE_D,
        jenjang="SMP/MTs",
        grades=(7, 8, 9),
        jp_minutes=40,
        pedagogical_focus="Analisis lintas konteks, proyek kolaboratif, dan argumentasi berbasis bukti.",
    ),
    FaseKurikulum.FASE_E: FaseInfo(
        fase=FaseKurikulum.FASE_E,
        jenjang="SMA/MA/SMK",
        grades=(10,),
        jp_minutes=45,
        pedagogical_focus="Fondasi disipliner mendalam, riset sederhana, dan refleksi metakognitif.",
    ),
    FaseKurikulum.FASE_F: FaseInfo(
        fase=FaseKurikulum.FASE_F,
        jenjang="SMA/MA/SMK",
        grades=(11, 12),
        jp_minutes=45,
        pedagogical_focus="Sintesis tingkat lanjut, pemecahan masalah kompleks, dan kesiapan pasca-sekolah.",
    ),
}

PROFIL_PELAJAR_PANCASILA: tuple[str, ...] = (
    "Beriman, Bertakwa kepada Tuhan YME, dan Berakhlak Mulia",
    "Berkebinekaan Global",
    "Bergotong Royong",
    "Mandiri",
    "Bernalar Kritis",
    "Kreatif",
)

BLOOM_OPERATIONAL_VERBS: dict[BloomLevel, tuple[str, ...]] = {
    BloomLevel.C1: ("mengidentifikasi", "menyebutkan", "mengingat"),
    BloomLevel.C2: ("menjelaskan", "merangkum", "mengklasifikasikan"),
    BloomLevel.C3: ("menerapkan", "menghitung", "mendemonstrasikan"),
    BloomLevel.C4: ("menganalisis", "membandingkan", "mengurai"),
    BloomLevel.C5: ("mengevaluasi", "mengkritisi", "memvalidasi"),
    BloomLevel.C6: ("merancang", "menciptakan", "menyusun solusi"),
}


@dataclass(frozen=True)
class SubjectTemplate:
    """Pedagogical starter template for a subject area."""

    subject: str
    aliases: tuple[str, ...]
    cp_template: str
    meaningful_understanding: str
    default_profil: tuple[str, ...]
    core_method: str


SUBJECT_TEMPLATES: tuple[SubjectTemplate, ...] = (
    SubjectTemplate(
        subject="Matematika",
        aliases=("math", "matematika", "mtk"),
        cp_template=(
            "Pada akhir {fase} ({jenjang}), peserta didik mampu memahami, memodelkan, dan "
            "memecahkan masalah kontekstual yang berkaitan dengan {topic} menggunakan representasi "
            "matematis dan penalaran logis."
        ),
        meaningful_understanding=(
            "Konsep {topic} bukan sekadar rumus abstrak, melainkan alat berpikir untuk "
            "mengambil keputusan yang akurat dalam situasi nyata."
        ),
        default_profil=("Bernalar Kritis", "Mandiri", "Bergotong Royong"),
        core_method="Problem-Based Learning (PBL) dengan representasi visual & diskusi strategi",
    ),
    SubjectTemplate(
        subject="Bahasa Indonesia",
        aliases=("bahasa indonesia", "bindo", "indonesia"),
        cp_template=(
            "Pada akhir {fase} ({jenjang}), peserta didik mampu menyimak, membaca kritis, "
            "dan memproduksi teks bertema {topic} secara efektif, santun, dan sesuai konteks audiens."
        ),
        meaningful_understanding=(
            "Kemampuan mengolah dan menyampaikan gagasan tentang {topic} memperkuat empati, "
            "daya kritis, dan partisipasi aktif dalam masyarakat."
        ),
        default_profil=("Bernalar Kritis", "Kreatif", "Berkebinekaan Global"),
        core_method="Genre-Based Pedagogy & lokakarya menulis berbasis umpan balik sejawat",
    ),
    SubjectTemplate(
        subject="IPA",
        aliases=("ipa", "ilmu pengetahuan alam", "sains", "fisika", "biologi", "kimia"),
        cp_template=(
            "Pada akhir {fase} ({jenjang}), peserta didik mampu melakukan penyelidikan ilmiah, "
            "menganalisis fenomena {topic}, dan mengaitkannya dengan dampak lingkungan serta kehidupan sehari-hari."
        ),
        meaningful_understanding=(
            "Pemahaman ilmiah terhadap {topic} membantu peserta didik mengambil sikap bertanggung jawab "
            "terhadap alam dan teknologi di sekitarnya."
        ),
        default_profil=("Bernalar Kritis", "Bergotong Royong", "Kreatif"),
        core_method="Inquiry-Based Learning melalui observasi, hipotesis, dan eksperimen terpandu",
    ),
    SubjectTemplate(
        subject="IPS",
        aliases=("ips", "ilmu pengetahuan sosial", "sejarah", "geografi", "ekonomi", "sosiologi"),
        cp_template=(
            "Pada akhir {fase} ({jenjang}), peserta didik mampu menelaah dinamika sosial, "
            "ekonomi, atau historis terkait {topic} serta merumuskan refleksi berbasis bukti."
        ),
        meaningful_understanding=(
            "Mempelajari {topic} menumbuhkan kepekaan sosial dan kemampuan membaca persoalan komunitas "
            "secara adil dan kontekstual."
        ),
        default_profil=("Berkebinekaan Global", "Bernalar Kritis", "Bergotong Royong"),
        core_method="Studi kasus kontekstual & diskusi perspektif multipihak",
    ),
    SubjectTemplate(
        subject="Informatika",
        aliases=("informatika", "tik", "koding", "komputer", "ai"),
        cp_template=(
            "Pada akhir {fase} ({jenjang}), peserta didik mampu menerapkan berpikir komputasional, "
            "merancang solusi digital terkait {topic}, dan mengevaluasi etika serta keamanannya."
        ),
        meaningful_understanding=(
            "Teknologi pada topik {topic} paling berdampak ketika dirancang secara etis, inklusif, "
            "dan tetap berada di bawah kendali keputusan manusia."
        ),
        default_profil=("Bernalar Kritis", "Kreatif", "Mandiri"),
        core_method="Project-Based Learning (PjBL) dengan dekomposisi masalah & peer code review",
    ),
    SubjectTemplate(
        subject="Pendidikan Pancasila",
        aliases=("pendidikan pancasila", "ppkn", "pkn", "pancasila"),
        cp_template=(
            "Pada akhir {fase} ({jenjang}), peserta didik mampu mengaktualisasikan nilai Pancasila "
            "dalam menyikapi isu {topic} di lingkungan sekolah dan masyarakat."
        ),
        meaningful_understanding=(
            "Nilai kebangsaan pada {topic} hidup melalui tindakan nyata sehari-hari yang menghormati "
            "martabat sesama."
        ),
        default_profil=(
            "Beriman, Bertakwa kepada Tuhan YME, dan Berakhlak Mulia",
            "Berkebinekaan Global",
            "Bergotong Royong",
        ),
        core_method="Simulasi musyawarah & analisis dilema etika kontekstual",
    ),
)

GENERIC_TEMPLATE = SubjectTemplate(
    subject="Umum",
    aliases=(),
    cp_template=(
        "Pada akhir {fase} ({jenjang}), peserta didik mampu memahami konsep inti {topic}, "
        "menerapkannya dalam konteks nyata, dan merefleksikan proses belajarnya secara mandiri."
    ),
    meaningful_understanding=(
        "Penguasaan {topic} memberi bekal pengetahuan dan keterampilan praktis yang relevan "
        "dengan kehidupan peserta didik."
    ),
    default_profil=("Bernalar Kritis", "Mandiri", "Kreatif"),
    core_method="Pembelajaran aktif berbasis masalah & refleksi terbimbing",
)


def list_supported_subjects() -> list[str]:
    """Return canonical subject names with dedicated Kurikulum Merdeka templates."""
    return [tpl.subject for tpl in SUBJECT_TEMPLATES]


def resolve_subject_template(subject: str) -> SubjectTemplate:
    """Match a subject name or alias to a template, falling back to generic."""
    normalized = subject.strip().lower()
    for tpl in SUBJECT_TEMPLATES:
        if normalized == tpl.subject.lower() or normalized in tpl.aliases:
            return tpl
    return GENERIC_TEMPLATE


def infer_fase_from_grade(grade: int) -> FaseKurikulum:
    """Infer Kurikulum Merdeka phase from Indonesian grade number (1-12)."""
    for info in FASE_METADATA.values():
        if grade in info.grades:
            return info.fase
    raise ValueError(f"Grade must be between 1 and 12 (got {grade}).")


def validate_grade_for_fase(fase: FaseKurikulum, grade: int) -> None:
    """Ensure the selected grade matches the developmental phase."""
    info = FASE_METADATA[fase]
    if grade not in info.grades:
        expected = ", ".join(str(g) for g in info.grades)
        raise ValueError(
            f"{fase.value} ({info.jenjang}) covers grade(s) {expected}, got grade {grade}."
        )
