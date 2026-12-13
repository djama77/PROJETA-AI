import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PROJETA AI — Gestion intelligente de projets",
  description: "Plateforme d'aide à la conception, à la planification et au suivi des projets."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}