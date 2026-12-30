import { catColor } from "../lib/categories";
import type { Actu } from "../types";

interface DossierLie {
  id: string;
  titre: string;
  categorie: string;
  image?: string | null;
}

interface Props {
  actus: Actu[];
  dossiers: DossierLie[];
}

const NB_ARTICLES = 4;

const effDate = (a: Actu) => a.date ?? a.date_publication_estimee ?? "";

/** Articles rédigés par l'association : ils restent visibles quand « À la une » les a remplacés. */
export default function NosArticles({ actus, dossiers }: Props) {
  const articles = actus
    .filter(a => a.type === "analyse" && a.contenu)
    .sort((a, b) => effDate(b).localeCompare(effDate(a)))
    .slice(0, NB_ARTICLES);
  if (articles.length === 0) return null;

  return (
    <section aria-labelledby="nos-articles" style={{ background: "#fff", borderBottom: "1px solid var(--border-subtle)" }}>
      <div style={{ maxWidth: "var(--container-max)", margin: "0 auto", padding: "36px var(--container-pad) 44px" }}>
        <h2 id="nos-articles" style={{ fontSize: "clamp(1.4rem,2.8vw,2rem)", fontWeight: 900, margin: "0 0 6px", color: "#0f172a" }}>
          Nos articles et analyses
        </h2>
        <p style={{ margin: "0 0 20px", fontSize: 15, color: "#64748b" }}>
          Les sujets que nous avons creusés, sources à l&apos;appui.
        </p>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(min(440px, 100%), 1fr))", gap: 20 }}>
          {articles.map(a => {
            const dossier = dossiers.find(d => d.id === a.dossier);
            const image = a.image ?? dossier?.image;
            const color = dossier ? catColor(dossier.categorie) : "#2563eb";
            return (
              <a key={a.id} href={`/articles/${a.id}`} style={{
                display: "flex", flexDirection: "column", background: "#fff", border: "1px solid #e2e8f0",
                borderRadius: 14, overflow: "hidden", boxShadow: "0 1px 4px rgba(0,0,0,0.06)", textDecoration: "none",
              }}>
                {image && (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={image} alt="" loading="lazy" style={{ width: "100%", height: 160, objectFit: "cover", display: "block" }} />
                )}
                <div style={{ padding: "16px 20px 20px", display: "flex", flexDirection: "column", gap: 8, flex: 1, borderTop: `3px solid ${color}` }}>
                  <span style={{ fontSize: 12, color: "#64748b" }}>
                    {new Date(effDate(a)).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" })}
                  </span>
                  <h3 style={{ margin: 0, fontSize: 18, fontWeight: 800, lineHeight: 1.3, color: "#0f172a" }}>{a.titre_court ?? a.titre}</h3>
                  {(a.detail || a.resume) && (
                    <p style={{ margin: 0, fontSize: 14, color: "#475569", lineHeight: 1.6 }}>{a.detail || a.resume}</p>
                  )}
                  <span style={{ marginTop: "auto", paddingTop: 4, fontSize: 14, fontWeight: 700, color: "#2563eb" }}>Lire l&apos;article →</span>
                </div>
              </a>
            );
          })}
        </div>
      </div>
    </section>
  );
}
