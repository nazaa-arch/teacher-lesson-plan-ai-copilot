import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Teacher & Lesson-Plan AI Copilot | Kurikulum Merdeka",
  description:
    "Kopilot AI penyusun Modul Ajar dan asesmen Kurikulum Merdeka dengan kendali penuh di tangan guru.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="id">
      <body>{children}</body>
    </html>
  );
}
