#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Récapitulatif des publications pour le bureau (président + trésorier).

Déroulé (convention « on prépare le récap ») — jamais d'envoi automatique :
  1. revue de la veille → publication → commit + push → déploiement ;
  2. `python3 scripts/recap_publications.py` liste ce qui est en ligne et n'a
     pas encore été annoncé, après avoir vérifié que le déploiement du commit
     poussé a réussi ;
  3. Claude rédige le mail (résumés, liens, propositions de posts), l'affiche
     en texte brut, et ne l'envoie que sur le « go » de Sylvain (connecteur
     Gmail perso) ;
  4. après envoi : `--mark-sent` fige ce qui a été annoncé.

Rien de nouveau → pas de mail. L'état est comparé à ce qui a été annoncé, pas
à la date du jour : rien n'est oublié, rien n'est annoncé deux fois.

Usage :
  python3 scripts/recap_publications.py               # ce qui reste à annoncer
  python3 scripts/recap_publications.py --json        # idem, en JSON
  python3 scripts/recap_publications.py --mark-sent   # après l'envoi
  python3 scripts/recap_publications.py --init-from <commit>
      # première fois : tout ce qui était publié à <commit> compte comme annoncé

État : scripts/proposals/recap_state.json (gitignoré, local).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "scripts" / "proposals" / "recap_state.json"
SITE = "https://bruzenaction.fr"

# Champs de dossier réécrits automatiquement par agent_dossiers : leur
# changement ne constitue pas une mise à jour éditoriale.
CHAMPS_VOLATILS = {"actus_recentes", "last_activity", "mots_cles_ia"}


def _git_show(commit: str, chemin: str) -> dict:
    """Lit un fichier JSON tel qu'il était à un commit donné."""
    sortie = subprocess.run(
        ["git", "show", f"{commit}:{chemin}"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(sortie)


def _lire(chemin: str, commit: str | None = None) -> dict:
    if commit:
        return _git_show(commit, chemin)
    return json.loads((ROOT / chemin).read_text(encoding="utf-8"))


def _empreinte_dossier(dossier: dict) -> str:
    """Hash du contenu éditorial d'un dossier (hors champs automatiques)."""
    utile = {k: v for k, v in dossier.items() if k not in CHAMPS_VOLATILS}
    brut = json.dumps(utile, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()[:16]


def instantane(commit: str | None = None) -> dict:
    """Ids des actus et empreintes des dossiers, au commit donné ou en local."""
    actus = _lire("data/actus.json", commit)["actus"]
    dossiers = _lire("data/dossiers.json", commit)["dossiers"]
    return {
        "actus": sorted(a["id"] for a in actus),
        "dossiers": {d["id"]: _empreinte_dossier(d) for d in dossiers},
    }


def nouveautes(etat: dict) -> dict:
    """Ce qui est publié en local et absent de l'état annoncé."""
    actus = _lire("data/actus.json")["actus"]
    dossiers = {d["id"]: d for d in _lire("data/dossiers.json")["dossiers"]}
    deja = set(etat["actus"])

    articles, breves = [], []
    for a in actus:
        if a["id"] in deja:
            continue
        item = {
            "id": a["id"],
            "date": a.get("date"),
            "titre": a.get("titre"),
            "resume": a.get("resume") or a.get("detail", "")[:300],
            "dossier": a.get("dossier"),
            "source": a.get("source_label"),
            "source_url": a.get("source_url"),
        }
        if a.get("type") == "analyse":
            item["lien"] = f"{SITE}/articles/{a['id']}"
            articles.append(item)
        else:
            d = a.get("dossier")
            item["lien"] = f"{SITE}/dossiers/{d}" if d else f"{SITE}/actualites"
            breves.append(item)

    nouveaux_dossiers, dossiers_maj = [], []
    for did, d in dossiers.items():
        ancienne = etat["dossiers"].get(did)
        if ancienne == _empreinte_dossier(d):
            continue
        item = {
            "id": did,
            "titre": d.get("titre"),
            "chapeau": d.get("chapeau"),
            "lien": f"{SITE}/dossiers/{did}",
        }
        (nouveaux_dossiers if ancienne is None else dossiers_maj).append(item)

    return {
        "articles": articles,
        "nouveaux_dossiers": nouveaux_dossiers,
        "dossiers_mis_a_jour": dossiers_maj,
        "breves": breves,
    }


def verifier_deploiement() -> tuple[bool | None, str]:
    """Le commit local est-il poussé et déployé avec succès ?

    Returns:
        (True, msg) si déployé ; (False, msg) si non ; (None, msg) si la
        vérification n'a pas pu se faire (réseau, gh) — à signaler, pas à taire.
    """
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                              text=True).stdout.strip()

    if git("status", "--porcelain", "data/actus.json", "data/dossiers.json"):
        return False, "data/actus.json ou dossiers.json modifiés et non commités"
    head = git("rev-parse", "HEAD")
    if head != git("rev-parse", "origin/main"):
        return False, "HEAD n'est pas poussé sur origin/main"
    try:
        sortie = subprocess.run(
            ["gh", "run", "list", "--workflow", "deploy.yml", "--limit", "10",
             "--json", "headSha,status,conclusion"],
            cwd=ROOT, capture_output=True, text=True, timeout=60, check=True,
        ).stdout
    except (subprocess.SubprocessError, OSError) as e:
        return None, f"vérification du déploiement impossible ({type(e).__name__})"
    for run in json.loads(sortie):
        if run["headSha"] == head:
            if run["status"] != "completed":
                return False, "déploiement en cours"
            if run["conclusion"] == "success":
                return True, f"déployé ({head[:7]})"
            return False, f"déploiement en échec ({run['conclusion']})"
    return False, f"aucun déploiement trouvé pour {head[:7]}"


def charger_etat() -> dict | None:
    if not STATE_FILE.exists():
        return None
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def sauver_etat(etat: dict) -> None:
    STATE_FILE.write_text(json.dumps(etat, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def afficher(n: dict, deploiement: tuple[bool | None, str]) -> None:
    ok, msg = deploiement
    print(f"Déploiement : {'✅' if ok else '⚠️' if ok is None else '❌'} {msg}\n")
    total = sum(len(v) for v in n.values())
    if not total:
        print("Rien de nouveau à annoncer : pas de mail.")
        return
    titres = {
        "articles": "Articles", "nouveaux_dossiers": "Nouveaux dossiers",
        "dossiers_mis_a_jour": "Dossiers mis à jour", "breves": "Brèves",
    }
    for cle, libelle in titres.items():
        if not n[cle]:
            continue
        print(f"## {libelle} ({len(n[cle])})")
        for it in n[cle]:
            date_ = f"{it['date']} · " if it.get("date") else ""
            print(f"- {date_}{it['titre']}  [{it['id']}]")
            print(f"  {it['lien']}")
        print()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--json", action="store_true")
    p.add_argument("--mark-sent", action="store_true")
    p.add_argument("--init-from", metavar="COMMIT")
    args = p.parse_args()

    if args.init_from:
        etat = instantane(args.init_from)
        etat["dernier_envoi"] = None
        etat["base"] = args.init_from
        sauver_etat(etat)
        print(f"État initialisé à {args.init_from} : {len(etat['actus'])} actus, "
              f"{len(etat['dossiers'])} dossiers comptés comme annoncés.")
        return 0

    etat = charger_etat()
    if etat is None:
        print("Pas d'état : lancer d'abord --init-from <commit>.", file=sys.stderr)
        return 1

    if args.mark_sent:
        nouvel = instantane()
        nouvel["dernier_envoi"] = date.today().isoformat()
        nouvel["base"] = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                                        cwd=ROOT, capture_output=True,
                                        text=True).stdout.strip()
        sauver_etat(nouvel)
        print(f"Annoncé jusqu'à {nouvel['base']} — état mis à jour.")
        return 0

    n = nouveautes(etat)
    dep = verifier_deploiement()
    if args.json:
        print(json.dumps({"deploiement": {"ok": dep[0], "message": dep[1]}, **n},
                         ensure_ascii=False, indent=2))
    else:
        afficher(n, dep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
