#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent Ouest-France — Actualités locales Bruz sur ouest-france.fr.

OF bloque les scrapers HTTP (bot protection). Cet agent utilise Playwright
pour piloter un vrai Chrome avec le profil utilisateur (cookies inclus).

Prérequis :
    pip install playwright && playwright install chromium

Si Playwright n'est pas disponible, l'agent logue un avertissement et
retourne False sans planter l'orchestrateur.

Alternative manuelle : ouvrir Claude Code avec claude-in-chrome, naviguer
sur /bretagne/bruz-35170/ et lancer :  python3 scripts/agents/agent_ouestfrance.py --inject <json>
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent))
from utils import log, stable_id, today, known_urls, urls_en_revue, append_to_queue, check_content_changed
from agent_coup_de_pouce import depuis_presse, deposer_candidats

AGENT_NAME = "ouestfrance"

OF_BRUZ_URL = "https://www.ouest-france.fr/bretagne/bruz-35170/"
CHROME_PROFILE = Path.home() / "Library/Application Support/Google/Chrome"
FENETRE_JOURS = 7

MOTS_SUJET = ["bruz", "houssin", "conterie", "ker lann", "vert-buisson", "cosec"]
MOTS_THEME = ["trambus", "t4 ", "zac multisites", "rennes métropole"]
MOTS_EXCLUS = [
    "offre d'emploi", "recrutement", "cdi", "cdd",
    "us gosné", "fc bruz", "jeanne d'arc", "stade rennais",
    "nécrologie", "avis de décès",
    "saint-malo", "saint-grégoire", "dinard", "cancale",
    "météo", "horoscope",
]

# Tous les articles de la page, quelle que soit leur rubrique : Ouest-France classe
# souvent les grands sujets bruzois sous /rennes-35000/ ou /societe/ (14/12/2026 :
# « 297 maisons classées en zone inondable » ratée car seul /bruz-35170/bruz-… était lu).
# Le tri se fait ensuite dans _filter. Un article se reconnaît à l'UUID de son URL.
JS_EXTRACT = """
(function() {
  const results = [];
  const seen = new Set();
  const links = document.querySelectorAll('a[href]');
  for (const a of links) {
    const url = a.href.split('?')[0].split('#')[0];
    if (!/^https:\\/\\/www\\.ouest-france\\.fr\\/.+-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(url)) continue;
    if (seen.has(url)) continue;
    const titre = a.textContent.trim().replace(/\\s+/g, ' ');
    if (titre.length < 8) continue;  // lien-image : le lien-titre suit, ne pas le marquer vu
    seen.add(url);
    const container = a.closest('article') || a.closest('li') || a.parentElement;
    const time = container ? container.querySelector('time') : null;
    const dateStr = time ? (time.getAttribute('datetime') || '').substring(0,10) : '';
    const p = container ? container.querySelector('p') : null;
    const resume = p ? p.textContent.trim().substring(0,300).replace(/\\s+/g,' ') : '';
    results.push({ titre, url, date: dateStr, resume });
  }
  return JSON.stringify(results);
})()
"""


def _filter(articles: list[dict]) -> list[dict]:
    """Garde uniquement les articles Bruz récents et pertinents."""
    date_min = date.today() - timedelta(days=FENETRE_JOURS)
    kept = []
    for a in articles:
        try:
            if a.get("date") and date.fromisoformat(a["date"]) < date_min:
                continue
        except ValueError:
            pass
        texte = (a.get("titre", "") + " " + a.get("resume", "")).lower()
        # Bruz peut n'apparaître que dans le chapô ou dans la rubrique de l'URL.
        rubrique_bruz = "/bruz-35170/" in a.get("url", "")
        if not rubrique_bruz and not any(k in texte for k in MOTS_SUJET + MOTS_THEME):
            continue
        if any(k in texte for k in MOTS_EXCLUS):
            continue
        kept.append(a)
    return kept


def _get_chrome_cookies() -> list[dict]:
    """Extrait les cookies OF depuis le profil Chrome via browser_cookie3.

    Une dépendance absente LÈVE (environnement cassé → le run doit être marqué en
    erreur) : en 2026-07-03, browser_cookie3 manquant faisait passer l'agent pour
    "rien de nouveau" pendant des jours. Un échec de lecture transitoire, lui,
    reste un warning.
    """
    try:
        import browser_cookie3
    except ImportError as e:
        raise RuntimeError(
            "browser_cookie3 manquant dans le venv — pip install browser_cookie3"
        ) from e
    try:
        cj = browser_cookie3.chrome(domain_name=".ouest-france.fr")
        return [
            {"name": c.name, "value": c.value, "domain": c.domain or ".ouest-france.fr",
             "path": c.path or "/", "httpOnly": False, "secure": bool(c.secure)}
            for c in cj
        ]
    except Exception as e:
        log(f"Ouest-France : lecture cookies Chrome échouée ({e})", "ERR")
        return []


def _scrape_with_playwright() -> list[dict]:
    """Lance Chrome système via Playwright avec les cookies Chrome injectés.

    Utilise channel='chrome' (Chrome installé) plutôt que Chromium bundlé :
    OF retourne 403 sur headless Chromium mais accepte Chrome réel.
    """
    try:
        from playwright.sync_api import Error as PlaywrightError, sync_playwright
    except ImportError as e:
        raise RuntimeError(
            "Playwright manquant dans le venv — pip install playwright"
        ) from e

    cookies = _get_chrome_cookies()
    if not cookies:
        log("Ouest-France : aucun cookie Chrome disponible — site non lu.", "ERR")
        return []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                channel="chrome",
                args=["--disable-blink-features=AutomationControlled"],
            )
            ctx = browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
                locale="fr-FR",
            )
            ctx.add_cookies(cookies)
            page = ctx.new_page()
            try:
                page.goto(OF_BRUZ_URL, wait_until="domcontentloaded", timeout=20_000)
            except PlaywrightError as e:
                # Coupure passagère (changement de Wi-Fi, 13/12/2026) : un second essai.
                log(f"Ouest-France : premier essai échoué ({str(e).splitlines()[0]}) — nouvel essai.", "WARN")
                page.wait_for_timeout(10_000)
                page.goto(OF_BRUZ_URL, wait_until="domcontentloaded", timeout=20_000)
            page.wait_for_timeout(2000)
            raw = page.evaluate(JS_EXTRACT)
            browser.close()
        return json.loads(raw)
    except Exception as e:
        # ERR, pas WARN : sinon le run conclut « rien de nouveau » et le mail ne dit rien.
        motif = str(e).splitlines()[0] if str(e) else type(e).__name__
        log(f"Ouest-France : site non lu ({motif})", "ERR")
        return []


def run(inject: list[dict] | None = None) -> bool:
    """
    inject : liste d'articles pré-extraits (mode manuel via claude-in-chrome).
    Sans inject : tente Playwright.
    """
    if inject is not None:
        articles = inject
        log(f"Ouest-France : {len(articles)} articles injectés manuellement.")
    else:
        log("Scan Ouest-France — Bruz (Playwright)…")
        articles = _scrape_with_playwright()

    if not articles:
        log("Ouest-France : aucun article récupéré.")
        return False

    articles = _filter(articles)
    if not articles:
        log("Ouest-France : aucun article pertinent après filtrage.")
        return False

    # Dérive les signaux coup de pouce (dons/bénévoles/nouveau commerce) des
    # mêmes articles, sans re-scraper OF — voir agent_coup_de_pouce.depuis_presse.
    candidats_cdp = depuis_presse(articles)
    if candidats_cdp:
        deposer_candidats(candidats_cdp)

    existing = known_urls()
    en_revue = urls_en_revue()
    nouvelles = []
    for a in articles:
        teaser_text = a.get("resume") or a["titre"]
        # Un article OF peut être réécrit en place sous la même URL (piège
        # 2026-07-10, presse-6a717d8b : titre devenu contraire à la source) —
        # même détection que agent_mairie via le hash de contenu.
        changed = check_content_changed(a["url"], teaser_text)
        item = {
            "id": stable_id("of", a["url"]),
            "titre": a["titre"],
            "source_url": a["url"],
            "source_label": "Ouest-France",
            "date": a.get("date") or today(),
            "detail": a.get("resume", ""),
            "type": "presse",
        }
        if a["url"] not in existing:
            nouvelles.append(item)
            log(f"  🆕 {item['titre'][:70]}", "NEW")
        elif changed and a["url"] in en_revue:
            # Original encore en attente de revue : pas de second item (doublons OF du 01/12).
            log(f"  ↷ modifié, original encore en revue — pas de doublon : {a['titre'][:60]}", "INFO")
        elif changed:
            item["id"] = stable_id("of", a["url"] + "#" + today())
            item["titre"] = f"{item['titre']} (mise à jour)"
            item["maj"] = True  # même titre que l'original : ne pas l'écarter comme doublon
            nouvelles.append(item)
            log(f"  🔁 mise à jour détectée : {item['titre'][:70]}", "NEW")

    if not nouvelles:
        log("Ouest-France : aucun nouvel article.")
        return False

    n = append_to_queue(nouvelles)
    log(f"Ouest-France : {n} nouvelle(s) actu(s) → queue", "OK")
    return n > 0


if __name__ == "__main__":
    run()
