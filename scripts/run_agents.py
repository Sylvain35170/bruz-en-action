#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrateur des agents de veille — Bruz en Action.
Lance tous les agents séquentiellement, commit + push si des données ont changé.

Usage : python3 scripts/run_agents.py
Cron  : launchd @ 17h — voir ~/Library/LaunchAgents/com.bruz-en-action.veille.plist
"""

import json
import signal
import socket
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from utils import ROOT, errors_logged, git_commit_push, log, reset_errors

# Garde-fou anti-blocage : aucun agent ne doit pouvoir figer tout le run.
# Le 26/08, agent_signalements est tombé sur flow.run_local_server() (attente
# navigateur) et a bloqué le process 6 jours — launchd voyant le job « running »
# a sauté tous les runs suivants. SIGALRM interrompt l'agent fautif (serveur
# wsgiref, socket, subprocess Claude CLI…) et le run continue avec les autres.
# 300s laisse largement la marge aux agents lents (Claude CLI, Playwright).
AGENT_TIMEOUT_S = 300
# Exceptions ciblées. Sélection : ~45 s par batch de 5 via le CLI, donc 35 items
# dépassent 300 s (incident du 18/11). Elle sauvegarde batch par batch, le plafond
# ne sert plus qu'à borner un vrai blocage. Le backstop global reste le perl alarm 1800.
AGENT_TIMEOUT_OVERRIDES = {"Sélection": 600}


class AgentTimeout(Exception):
    """Levée quand un agent dépasse AGENT_TIMEOUT_S."""


_timeout_courant = AGENT_TIMEOUT_S


def _raise_timeout(signum, frame):
    raise AgentTimeout(f"pas de retour après {_timeout_courant}s — agent interrompu")

# Pré-vol réseau. launchd rattrape un créneau manqué (Mac endormi à 17h) dès le
# réveil, souvent avant le retour du DNS : le 11/11 tous les agents ont échoué en
# NameResolutionError. On attend le réseau au lieu de dégrader tous les agents.
NETWORK_HOSTS    = ("www.ville-bruz.fr", "news.google.com", "oauth2.googleapis.com")
NETWORK_WAIT_S   = 600
NETWORK_POLL_S   = 15
SLEEP_GAP_S      = 120  # écart horloge murale / monotone => le Mac a dormi


def _network_ok() -> bool:
    """DNS des hôtes clés + une vraie connexion TCP.

    La résolution seule ne suffit pas : le 28/11, en réveil partiel (DarkWake),
    getaddrinfo répondait (cache) mais toute connexion échouait en
    « [Errno 49] Can't assign requested address » — « Réseau revenu » mentait.
    """
    try:
        for h in NETWORK_HOSTS:
            socket.getaddrinfo(h, 443)
        socket.create_connection((NETWORK_HOSTS[0], 443), timeout=10).close()
        return True
    except OSError:
        return False


# Une panne causée par le réseau local ou la veille du Mac n'est pas une panne
# de l'agent : elle se rattrape seule au run suivant (Mégalis relit 15 j, la
# Sélection garde sa queue). On la classe en ⚠️, cause nommée, pas en ❌.
NETWORK_ERR_MARKERS = ("Errno 49", "Errno 8", "Errno 50", "Errno 51", "NameResolution",
                       "Network is unreachable", "Failed to resolve", "ERR_NETWORK_CHANGED",
                       "ERR_INTERNET_DISCONNECTED", "ERR_NAME_NOT_RESOLVED")
CAUSE_RESEAU = "réseau local indisponible (Mac en veille ?) — rattrapé au prochain run"


def _cause_reseau(message: str, mac_a_dormi: bool) -> bool:
    """Vrai si l'échec s'explique par la veille du Mac ou l'absence de réseau local."""
    return mac_a_dormi or any(m in message for m in NETWORK_ERR_MARKERS) or not _network_ok()


def wait_for_network(max_wait: int = NETWORK_WAIT_S) -> bool:
    """Attend la résolution DNS des hôtes clés. False si toujours absente."""
    deadline = time.monotonic() + max_wait
    first = True
    while True:
        if _network_ok():
            if not first:
                log("Réseau revenu.", "OK")
            return True
        if first:
            log(f"Réseau indisponible — attente jusqu'à {max_wait}s…", "WARN")
            first = False
        if time.monotonic() >= deadline:
            return False
        time.sleep(NETWORK_POLL_S)


RUN_DIR  = Path.home() / ".shared-context" / "agent_runs"
LOG_FILE = Path(__file__).parent / "veille.log"


def _write_run_status(start: datetime, agent_steps: dict, any_updated: bool) -> None:
    """Écrit ~/.shared-context/agent_runs/bruz_veille.json après chaque run."""
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    has_error = any("❌" in str(v) for v in agent_steps.values())
    has_warn  = any("⚠️" in str(v) for v in agent_steps.values())
    data = {
        "agent":      "bruz_veille",
        "run_at":     start.strftime("%Y-%m-%d %H:%M"),
        "status":     "error" if has_error else ("partial" if has_warn else "ok"),
        "duration_s": (datetime.now() - start).seconds,
        "updated":    any_updated,
        "steps":      agent_steps,
        "log":        str(LOG_FILE),
    }
    (RUN_DIR / "bruz_veille.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


AGENTS = [
    # ── Collecte ──────────────────────────────────────────────────────────
    ("Enrichissement CMs", "agents.agent_enrichissement_cm"),  # Claude CLI → cms.json
    ("Mégalis",            "agents.agent_megalis"),            # XML open data → cms.json
    ("Bruz Mag",           "agents.agent_bruz_mag"),           # PDF/RSS → cms.json
    ("Mairie",             "agents.agent_mairie"),             # scraping → actus_queue.json
    ("Agenda",             "agents.agent_agenda"),             # scraping → evenements.json (direct, sans revue)
    ("Métropole",          "agents.agent_metropole_delibs"),   # API open data RM → actus_queue.json
    ("Ouest-France",       "agents.agent_ouestfrance"),        # scraping OF direct → actus_queue.json
    ("Presse",             "agents.agent_presse"),             # RSS Google News → actus_queue.json
    ("Coup de pouce",      "agents.agent_coup_de_pouce"),      # bulletins PDF → proposals/coup_de_pouce_pending.json
    ("Signalements",       "agents.agent_signalements"),       # Gmail bruzenaction@ → proposals/signalements.json
    # ── Sélection éditoriale (Claude CLI) ────────────────────────────────
    ("Sélection",          "agents.agent_select"),             # → proposals/YYYY-MM-DD.json
    ("Mailer",             "agents.agent_mailer"),             # → email directeurs éditoriaux
    # Pas de push automatique — le push se fait après revue humaine dans Claude Code
]


def main() -> None:
    global _timeout_courant
    start = datetime.now()
    log(f"=== Veille Bruz en Action — {start.strftime('%Y-%m-%d %H:%M')} ===")

    any_updated  = False
    agent_steps: dict = {}

    if not wait_for_network():
        log(f"Réseau absent après {NETWORK_WAIT_S}s — run abandonné, rien collecté "
            "(Mac en veille ?). Rattrapage au prochain run.", "WARN")
        _write_run_status(start, {"réseau": f"⚠️ run non exécuté — {CAUSE_RESEAU}"}, False)
        sys.exit(75)

    for name, module_path in AGENTS:
        log(f"\n── Agent {name} ──────────────────────────")
        reset_errors()
        wall0, mono0 = time.time(), time.monotonic()
        echec = None
        signal.signal(signal.SIGALRM, _raise_timeout)
        _timeout_courant = AGENT_TIMEOUT_OVERRIDES.get(name, AGENT_TIMEOUT_S)
        signal.alarm(_timeout_courant)
        try:
            import importlib
            mod = importlib.import_module(module_path)
            if name == "Mailer":
                # Le mail doit dire quand la veille du jour est incomplète.
                updated = mod.run(erreurs={n: st for n, st in agent_steps.items()
                                           if st.startswith(("❌", "⚠️"))})
            else:
                updated = mod.run()
            errs = errors_logged()
            if updated:
                any_updated = True  # une collecte partielle reste une collecte
            if errs:
                # L'agent a échoué sans lever : ne surtout pas le compter en succès.
                echec = errs[0]
            elif updated:
                agent_steps[name] = "✅ mis à jour"
                log(f"Agent {name} : données mises à jour.", "OK")
            else:
                agent_steps[name] = "✅ rien de nouveau"
                log(f"Agent {name} : rien de nouveau.")
        except AgentTimeout as e:
            echec = f"timeout — {e}"
        except Exception as e:
            echec = str(e)
            import traceback
            traceback.print_exc()
        finally:
            signal.alarm(0)  # désarme le watchdog quoi qu'il arrive
        # Les timers ne tournent pas pendant la veille système : si l'horloge
        # murale a avancé bien plus que la monotone, le Mac a dormi — le résultat
        # de cet agent est suspect, et on revérifie le réseau avant le suivant.
        gap = (time.time() - wall0) - (time.monotonic() - mono0)
        mac_a_dormi = gap > SLEEP_GAP_S
        if echec:
            if _cause_reseau(echec, mac_a_dormi):
                agent_steps[name] = f"⚠️ {CAUSE_RESEAU} ({echec})"
                log(f"Agent {name} : non abouti, cause réseau/veille — {echec}. "
                    "Rien à faire : rattrapé au prochain run.", "WARN")
            else:
                agent_steps[name] = f"❌ {echec}"
                log(f"Agent {name} : EN ERREUR — {echec}", "ERR")
        if mac_a_dormi:
            log(f"Agent {name} : veille système détectée (~{int(gap)}s) — résultat à vérifier.", "WARN")
            if not wait_for_network():
                log("Réseau absent après réveil — run interrompu. Rattrapage au prochain run.", "WARN")
                agent_steps["réseau"] = f"⚠️ run interrompu — {CAUSE_RESEAU}"
                break
        time.sleep(1)  # politesse entre agents

    log("\n── Bilan ──────────────────────────────────")
    en_erreur = [n for n, s in agent_steps.items() if s.startswith("❌")]
    en_alerte = [n for n, s in agent_steps.items() if s.startswith("⚠️")]
    if en_erreur:
        log(f"{len(en_erreur)} agent(s) en erreur : {', '.join(en_erreur)}", "ERR")
    if en_alerte:
        log(f"{len(en_alerte)} agent(s) non abouti(s) pour cause réseau/veille du Mac : "
            f"{', '.join(en_alerte)} — rien à faire, rattrapage au prochain run.", "WARN")

    if any_updated:
        log("Données collectées.", "OK")
        log("En attente de revue humaine → push après validation dans Claude Code.")
        agent_steps["push"] = "⏳ en attente revue"
    else:
        log("Aucune donnée nouvelle — rien à faire.")

    # Le bilan ne doit jamais affirmer un envoi qui n'a pas eu lieu.
    if "Mailer" in en_erreur:
        log("Notification NON envoyée — les propositions restent dans le registre.", "ERR")
    elif agent_steps.get("Mailer") == "✅ mis à jour":
        log("Notification envoyée.", "OK")

    elapsed = (datetime.now() - start).seconds
    log(f"Terminé en {elapsed}s.")
    _write_run_status(start, agent_steps, any_updated)


if __name__ == "__main__":
    main()
