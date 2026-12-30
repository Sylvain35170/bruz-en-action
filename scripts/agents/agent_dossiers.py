#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Dossiers — Enrichissement automatique des dossiers thématiques.

Lit actus.json et cms.json, détecte les items qui concernent un dossier
(par mots-clés), les injecte dans dossiers.json (section actus_recentes)
et met à jour last_activity + featured si activité récente.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from utils import DATA_DIR, load_json, log, save_json, today

AGENT_NAME = "dossiers"

# Mots-clés par dossier — ordre décroissant de précision
DOSSIER_KEYWORDS: dict[str, list[str]] = {
    "D01": ["t4", "trambus", "terminus", "tram", "mobilité", "ker lann", "gare bruz", "transport"],
    "D02": ["zac", "multisites", "logement", "urbanisme", "mrae", "ker lann", "mons rouaudière", "grand-pâtis"],
    # Pas « conseil municipal » : presque toute délibération Mégalis le contient
    # (« le conseil municipal a… »), ce qui envoyait en Finances le refuge LPO et
    # le dispositif TEN (2026-11-23).
    "D03": ["budget", "finances", "budget primitif", "bp 2026", "dotation"],
    "D04": ["fiscalité", "taxe foncière", "tfb", "salmon", "impôts locaux", "taux communal"],
    "D05": ["carte", "equipement", "quartier", "openstreetmap", "chantier", "voirie", "pont de la gare", "travaux zac", "pasteur"],
    "D06": ["piscine", "conterie", "natation", "bassin", "équipement aquatique"],
    "D07": ["police municipale", "sécurité", "vidéoprotection", "voisins vigilants", "gendarmerie", "clspd", "tranquillité"],
    "D10": ["écoles", "vert-buisson", "vert buisson", "groupe scolaire", "effectifs scolaires", "carte scolaire"],
    "D11": ["manoir de la noë", "plan b", "tiers-lieu", "guinguette"],
    "D12": ["city stade", "terrain synthétique", "équipements sportifs", "gymnase", "fabrice jan", "sport bruz", "siméon beliard"],
    "D13": ["canicule", "îlot de chaleur", "plan canicule", "vigilance rouge", "ccas"],
    "D15": ["médecin", "désert médical", "maison de santé", "msp", "offre de soins", "ars bretagne"],
    "D16": ["commerce", "artisan", "vie économique", "champ niguel", "haie gautrais", "marché de bruz", "entreprise bruz", "commerçant"],
    "D20": ["campus ker lann", "étudiant", "ens rennes", "ensai", "logement étudiant", "crous", "résidence étudiante"],
}

# Seuil : nb de jours depuis last_activity pour retirer le featured
FEATURED_STALE_DAYS = 60


def match_dossier(text: str) -> list[str]:
    """Retourne les IDs de dossiers concernés par ce texte."""
    text_l = text.lower()
    matched = []
    for dossier_id, keywords in DOSSIER_KEYWORDS.items():
        if any(k in text_l for k in keywords):
            matched.append(dossier_id)
    return matched


def points_du_dossier(seance: dict, dossier_id: str) -> str:
    """Points clés de la séance qui concernent ce dossier, en entier.

    Avant le 26/12/2026, on prenait les 300 premiers caractères de tous les points :
    texte coupé, et souvent sans rapport avec le dossier. Si seul le titre de la
    séance correspond, on garde le premier point plutôt que toute la séance.
    """
    points = [p.strip() for p in seance.get("points_cles", []) if p.strip()]
    concernes = [p for p in points if dossier_id in match_dossier(p)]
    return " | ".join(concernes or points[:1]) or (seance.get("resume_executif") or "").strip()


def build_news_item(source: dict, source_type: str) -> dict:
    # Schéma actus.json : source_url, detail, source_label (pas url/contenu/source)
    news = {
        "date": source.get("date", today())[:10],
        "titre": source.get("titre", "")[:120],
        "detail": (source.get("detail") or source.get("contenu") or "").strip(),
        "source_url": source.get("source_url") or source.get("url") or "",
        "source_label": source.get("source_label") or source.get("source") or source_type,
    }
    # Article rédigé par l'association : sans article_id, la page du dossier
    # n'affiche aucun lien vers /articles/<id> (rave-party, 28/12/2026).
    if source.get("type") == "analyse" and source.get("contenu"):
        news["article_id"] = source["id"]
    if source.get("source_url_expiree"):
        news["source_url_expiree"] = True
    return news


def run() -> bool:
    dossiers_data = load_json(DATA_DIR / "dossiers.json")
    actus_data = load_json(DATA_DIR / "actus.json")
    cms_data = load_json(DATA_DIR / "cms.json")

    dossiers = dossiers_data.get("dossiers", [])
    dossier_map = {d["id"]: d for d in dossiers}

    # S'assurer que chaque dossier a actus_recentes et les nouveaux champs
    for d in dossiers:
        d.setdefault("actus_recentes", [])
        d.setdefault("featured", False)
        d.setdefault("last_activity", d.get("date_ouverture", today()))

    known_urls_by_dossier: dict[str, set[str]] = {
        d["id"]: {a.get("source_url", "") for a in d.get("actus_recentes", []) if a.get("source_url")}
        for d in dossiers
    }
    # Une même actu (même date + même titre) peut avoir plusieurs sources
    # (Mégalis, Bruz Mag, Semaine à Bruz, YouTube pour un même CM) — ne garder
    # qu'une entrée par (date, titre) et par dossier, quelle que soit l'URL.
    known_events_by_dossier: dict[str, set[tuple[str, str]]] = {
        d["id"]: {(a.get("date", ""), a.get("titre", "")) for a in d.get("actus_recentes", [])}
        for d in dossiers
    }

    candidates: list[tuple[str, dict, str]] = []  # (dossier, item, libellé de log)

    # --- Depuis actus.json ---
    for actu in actus_data.get("actus", []):
        # Le champ `dossier` posé à la revue humaine fait foi : il évite le
        # sur-matching par mots-clés (ex. une bio qui cite Ker Lann/finances
        # injectée dans 4 dossiers hors sujet). Repli mots-clés sinon.
        assigned = actu.get("dossier")
        if assigned in dossier_map:
            targets = [assigned]
        else:
            texte = actu.get("titre", "") + " " + (actu.get("detail") or actu.get("contenu") or "")
            targets = match_dossier(texte)
        for dossier_id in targets:
            if dossier_id not in dossier_map:
                continue
            url = actu.get("source_url") or actu.get("url") or ""
            if url and url in known_urls_by_dossier[dossier_id]:
                continue
            if not url:
                continue  # ignorer les actus sans URL (évite les doublons)
            news = build_news_item(actu, "Presse / Mairie")
            event_key = (news["date"], news["titre"])
            if event_key in known_events_by_dossier[dossier_id]:
                continue
            dossier_map[dossier_id]["actus_recentes"].insert(0, news)
            known_urls_by_dossier[dossier_id].add(url)
            known_events_by_dossier[dossier_id].add(event_key)
            # Mettre à jour last_activity si plus récent — plafonné à aujourd'hui :
            # une actu datée dans le futur (ex. annonce d'un prochain CM) ne doit
            # pas épingler le dossier en tête de tri jusqu'à cette date
            activity_date = min(news["date"], today())
            if activity_date > dossier_map[dossier_id].get("last_activity", ""):
                dossier_map[dossier_id]["last_activity"] = activity_date
                dossier_map[dossier_id]["featured"] = True
            candidates.append((dossier_id, news, news["titre"][:60]))

    # --- Depuis cms.json (délibérations + Bruz Mag) ---
    for seance in cms_data.get("seances", []):
        texte = seance.get("titre", "") + " " + " ".join(seance.get("points_cles", []))
        for dossier_id in match_dossier(texte):
            if dossier_id not in dossier_map:
                continue
            event_key = (seance.get("date", today()), seance.get("titre", "")[:120])
            if event_key in known_events_by_dossier[dossier_id]:
                continue
            # Une seule entrée par séance : on prend la première source dont
            # l'URL n'est pas déjà connue (sources listées par ordre de fiabilité).
            for src in seance.get("sources", []):
                url = src.get("url", "")
                if url in known_urls_by_dossier[dossier_id]:
                    continue
                news = {
                    "date": seance.get("date", today()),
                    "titre": seance.get("titre", "")[:120],
                    "detail": points_du_dossier(seance, dossier_id),
                    "source_url": url,
                    "source_label": src.get("label", "Délibération"),
                }
                dossier_map[dossier_id]["actus_recentes"].insert(0, news)
                known_urls_by_dossier[dossier_id].add(url)
                known_events_by_dossier[dossier_id].add(event_key)
                activity_date = min(news["date"], today())
                if activity_date > dossier_map[dossier_id].get("last_activity", ""):
                    dossier_map[dossier_id]["last_activity"] = activity_date
                    dossier_map[dossier_id]["featured"] = True
                candidates.append((dossier_id, news, f"CM {seance['date']}"))
                break

    # Garder max 20 actus par dossier (les plus récentes en tête)
    for d in dossiers:
        d["actus_recentes"] = sorted(
            d["actus_recentes"], key=lambda x: x.get("date", ""), reverse=True
        )[:20]

    # Ne compter qu'après le plafond : une actu plus ancienne que les 20 déjà
    # présentes est insérée puis aussitôt écartée. Comptée avant, elle donnait
    # un « 🆕 [D05] ← CM 2026-04-08 » à chaque run sans rien écrire (26/10).
    injected = 0
    for dossier_id, news, libelle in candidates:
        if any(a is news for a in dossier_map[dossier_id]["actus_recentes"]):
            injected += 1
            log(f"  🆕 [{dossier_id}] ← {libelle}", "NEW")

    if injected == 0:
        log("Dossiers : aucune nouvelle info à injecter.", "INFO")
        return False

    dossiers_data["dossiers"] = dossiers
    dossiers_data["meta"]["last_updated"] = today()
    save_json(DATA_DIR / "dossiers.json", dossiers_data)
    log(f"Dossiers : {injected} injection(s) → dossiers.json", "OK")
    return True


if __name__ == "__main__":
    run()
