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

/** Une actu épinglée (`a_la_une`) cède la place à la plus récente au-delà de ce délai. */
const UNE_MAX_JOURS = 21;
const NB_BREVES = 4;
const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/;

const effDate = (a: Actu) => a.date ?? a.date_publication_estimee ?? "";
const jours = (recent: string, ancien: string) => (Date.parse(recent) - Date.parse(ancien)) / 86_400_000;

/** Titre affiché : version réécrite si elle existe, sinon le titre sans le préfixe « Bruz. » de la presse. */
const titreAffiche = (a: Actu) => a.titre_court ?? a.titre.replace(/^Bruz\.\s+/, "");

function fmtDate(a: Actu, month: "long" | "short") {
  const s = new Date(effDate(a)).toLocaleDateString("fr-FR", { day: "numeric", month });
  return a.date ? s : `≈ ${s}`;
}

export default function ALaUne({ actus, dossiers }: Props) {
  const triees = actus
    .filter(a => ISO_DATE.test(effDate(a)))
    .sort((a, b) => effDate(b).localeCompare(effDate(a)));
  if (triees.length === 0) return null;

  const epinglee = triees.find(a => a.a_la_une && jours(effDate(triees[0]), effDate(a)) <= UNE_MAX_JOURS);
  const une = epinglee ?? triees[0];
  const breves = triees.filter(a => a.id !== une.id).slice(0, NB_BREVES);

  const dossierDe = (a: Actu) => dossiers.find(d => d.id === a.dossier);
  const uneDossier = dossierDe(une);
  const uneColor = uneDossier ? catColor(uneDossier.categorie) : "#2563eb";
  const uneArticle = une.type === "analyse" && une.contenu ? `/articles/${une.id}` : null;
  const uneSource = une.source_url_expiree ? undefined : une.source_url;
  const uneHref = uneArticle ?? (uneDossier ? `/dossiers/${uneDossier.id}` : uneSource);
  const uneExterne = !uneArticle && !uneDossier;
  const uneLabel = uneArticle ? "Lire l'article →" : uneDossier ? "Lire le dossier →" : "Voir la source ↗";
  const uneImage = une.image ?? uneDossier?.image;

  return (
    <section aria-labelledby="a-la-une" style={{ background: "var(--surface-page)", borderBottom: "1px solid var(--border-subtle)" }}>
      <div style={{ maxWidth: "var(--container-max)", margin: "0 auto", padding: "36px var(--container-pad) 44px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", marginBottom: 20, flexWrap: "wrap", gap: 12 }}>
          <h2 id="a-la-une" style={{ fontSize: "clamp(1.4rem,2.8vw,2rem)", fontWeight: 900, margin: 0, color: "#0f172a" }}>À la une</h2>
          <a href="/actualites" style={{ fontSize: 14, fontWeight: 600, color: "#2563eb", textDecoration: "none" }}>
            Toutes les actualités →
          </a>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 24, alignItems: "stretch" }}>

          {/* Actu principale */}
          <article style={{ flex: "1.6 1 min(480px, 100%)", minWidth: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 14, overflow: "hidden", boxShadow: "0 1px 4px rgba(0,0,0,0.06)", display: "flex", flexDirection: "column" }}>
            {uneImage && (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={uneImage} alt="" style={{ width: "100%", height: 240, objectFit: "cover", display: "block" }} />
            )}
            <div style={{ padding: "20px 24px 24px", display: "flex", flexDirection: "column", gap: 12, flex: 1 }}>
              <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap", fontSize: 12 }}>
                {uneDossier && <span style={{ fontWeight: 700, color: uneColor }}>{uneDossier.categorie}</span>}
                <span style={{ color: "#64748b" }}>{fmtDate(une, "long")}</span>
              </div>
              <h3 style={{ margin: 0, fontSize: "clamp(1.2rem,2.2vw,1.6rem)", fontWeight: 800, lineHeight: 1.25 }}>
                <a href={uneHref} {...(uneExterne ? { target: "_blank", rel: "noopener noreferrer" } : {})} style={{ color: "#0f172a", textDecoration: "none" }}>
                  {titreAffiche(une)}
                </a>
              </h3>
              {(une.detail || une.resume) && (
                <p style={{ margin: 0, fontSize: 15, color: "#475569", lineHeight: 1.65 }}>{une.detail || une.resume}</p>
              )}
              {une.impact && (
                <div style={{ background: "#fffbeb", borderRadius: 10, padding: "12px 16px" }}>
                  <p style={{ margin: "0 0 4px", fontSize: 13, fontWeight: 800, color: "#92400e" }}>Ce que ça change à Bruz</p>
                  <p style={{ margin: 0, fontSize: 14, color: "#78350f", lineHeight: 1.6 }}>{une.impact}</p>
                </div>
              )}
              <div style={{ display: "flex", gap: 20, flexWrap: "wrap", marginTop: "auto", fontSize: 14, fontWeight: 700 }}>
                <a href={uneHref} {...(uneExterne ? { target: "_blank", rel: "noopener noreferrer" } : {})} style={{ color: "#2563eb", textDecoration: "none" }}>{uneLabel}</a>
                {uneArticle && uneDossier && (
                  <a href={`/dossiers/${uneDossier.id}`} style={{ color: "#2563eb", textDecoration: "none" }}>Voir le dossier →</a>
                )}
              </div>
            </div>
          </article>

          {/* Brèves */}
          <div style={{ flex: "1 1 min(320px, 100%)", minWidth: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 14, padding: "4px 22px", display: "flex", flexDirection: "column" }}>
            {breves.map((a, i) => {
              const d = dossierDe(a);
              const source = a.source_url_expiree ? undefined : a.source_url;
              const href = d ? `/dossiers/${d.id}` : source;
              return (
                <article key={a.id} style={{ flex: 1, padding: "16px 0", borderTop: i ? "1px solid #e2e8f0" : "none", display: "flex", flexDirection: "column", justifyContent: "center", gap: 5 }}>
                  <div style={{ display: "flex", gap: 10, fontSize: 12, flexWrap: "wrap" }}>
                    {d && <span style={{ fontWeight: 700, color: catColor(d.categorie) }}>{d.categorie}</span>}
                    <span style={{ color: "#64748b" }}>{fmtDate(a, "short")}</span>
                  </div>
                  <h3 style={{ margin: 0, fontSize: 15, fontWeight: 700, lineHeight: 1.4 }}>
                    <a href={href} {...(d ? {} : { target: "_blank", rel: "noopener noreferrer" })} style={{ color: "#0f172a", textDecoration: "none" }}>{titreAffiche(a)}</a>
                  </h3>
                  {source && a.source_label && (
                    <a href={source} target="_blank" rel="noopener noreferrer" style={{ fontSize: 12, color: "#2563eb", textDecoration: "none" }}>
                      Source : {a.source_label} ↗
                    </a>
                  )}
                </article>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}
