"use client";

import { useState, type ReactNode } from "react";

type Item = { id: string; categorie: string; carte: ReactNode };

/** Bandeau + grille de /dossiers : les pastilles de thème filtrent les cartes (rendues côté serveur). */
export default function DossiersFiltrables({ intro, items, note }: { intro: ReactNode; items: Item[]; note: ReactNode }) {
  const [theme, setTheme] = useState<string | null>(null);

  // Ordre des dossiers (D01, D02…) : stable, contrairement à la grille triée par activité
  const themes = Array.from(new Set([...items].sort((a, b) => a.id.localeCompare(b.id)).map(i => i.categorie)));
  const visibles = theme ? items.filter(i => i.categorie === theme) : items;

  const pastille = (label: string, count: number, actif: boolean, onClick: () => void) => (
    <button key={label} type="button" aria-pressed={actif} onClick={onClick} style={{
      padding: "6px 12px", borderRadius: 999, cursor: "pointer", fontFamily: "inherit",
      background: actif ? "#fff" : "rgba(255,255,255,0.1)",
      border: `1px solid ${actif ? "#fff" : "rgba(255,255,255,0.2)"}`,
      color: actif ? "#0E2F62" : "rgba(255,255,255,0.8)", fontSize: 12, fontWeight: 600,
    }}>
      {label} · {count}
    </button>
  );

  return (
    <>
      {/* Hero */}
      <section style={{ background: "linear-gradient(135deg, #0E2F62 0%, #1A4177 100%)", color: "#fff", paddingBottom: 48 }}>
        <div style={{ maxWidth: 1120, margin: "0 auto", padding: "40px 24px 0" }}>
          {intro}
          <div role="group" aria-label="Filtrer les dossiers par thème" style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            {pastille("Tous", items.length, theme === null, () => setTheme(null))}
            {themes.map(t => pastille(
              t, items.filter(i => i.categorie === t).length, theme === t,
              () => setTheme(theme === t ? null : t),
            ))}
          </div>
        </div>
      </section>

      {/* Grille */}
      <main style={{ flex: 1 }}>
        <div style={{ maxWidth: 1120, margin: "0 auto", padding: "48px 24px" }}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(min(340px, 100%), 1fr))", gap: 24 }}>
            {visibles.map(i => i.carte)}
          </div>
          {note}
        </div>
      </main>
    </>
  );
}
