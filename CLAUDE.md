# CLAUDE.md — Bruz en Action

## Contexte projet

Site citoyen de l'association **Bruz en Action** (loi 1901) — secrétaire : Sylvain Bertrand.
Objectif : suivre les engagements de la majorité municipale de Bruz (mandat 2026-2032, liste « Un nouvel élan pour Bruz »).

**Déploiement** : GitHub Pages sous le domaine `https://bruzenaction.fr/` (domaine OVH de l'association, depuis le 05/12/2026 — DNS : 4 A GitHub sur `@`, CNAME `www` → `sylvain35170.github.io.`, MX OVH intacts). L'ancienne adresse `sylvain35170.github.io/bruz-en-action/` redirige.
**Repo GitHub** : `https://github.com/Sylvain35170/bruz-en-action`
**Repo local** : `~/Documents/Dev/bruz-en-action/`

---

## Stack technique

| Couche | Techno |
|--------|--------|
| Framework | Next.js 16 (TypeScript) — export statique (`output: "export"`) |
| Style | Tailwind CSS v4 |
| Carte | Leaflet 1.9 + OpenStreetMap |
| Pipeline veille | Python — `scripts/agents/` + `run_agents.py` |
| Déploiement | `npm run build` → dossier `out/` → GitHub Pages |

**Pas de `basePath`** (site à la racine du domaine) — liens internes et assets en `/chemin`, **jamais** préfixés par `/bruz-en-action` (ancien préfixe GitHub Pages, retiré le 05/12/2026). URLs absolues : `https://bruzenaction.fr`.

---

## Structure données (`data/`)

| Fichier | Contenu |
|---------|---------|
| `dossiers.json` | Dossiers thématiques (D01–D11+) — structure citoyen |
| `promesses.json` | 50 promesses du programme municipal |
| `elus.json` | 33 élus 2026-2032 (maire + adjoints + délégués + opposition) |
| `actus.json` | Actualités (schema + seeds) |
| `cms.json` | Comptes-rendus CMs — séances de conseil municipal **uniquement** |
| `cms_megalis_2026.json` | Délibérations Mégalis enrichies |
| `bulletins.json` | Bruz Mag + Semaine à Bruz — distinct de `cms.json` (voir piège 2026-07-11) |
| `evenements.json` | Agenda |
| `institutions.json` | Page /qui-fait-quoi : compétences par échelon (commune/métropole/département/région/État) + rôles municipaux |
| `meta.json` | Description asso, bureau, contacts, sources surveillées |

### Structure dossier (schema citoyen)
```
ce_quon_sait · qui_decide · decisions · ce_quon_suit
```
Champs clés : `featured` (bool), `last_activity` (date ISO), `actus_recentes` (array), `categorie` (avec couleur).

---

## Pages / routes

```
/                   Homepage (hero + dossiers rotatifs + agenda + promesses + actus)
/dossiers           Index dossiers (tri featured + last_activity)
/dossiers/[id]      Détail dossier
/conseils           Timeline CMs + section Rennes Métropole
/conseils/[id]      Détail CM (délibérations, points clés, à surveiller)
/publications       Bruz Mag + Semaine à Bruz (data/bulletins.json)
/promesses          Tableau de bord promesses
/promesses/[id]     Détail promesse
/elus               Liste 33 élus
/qui-fait-quoi      Pédagogie institutions : compétences par échelon + rôles maire/adjoints/conseil
/carte              Carte Leaflet interactive (ZAC Multisites, T4, équipements)
```

### Champ `niveau` dans `qui_decide` (dossiers.json)
Chaque acteur de `qui_decide` porte un `niveau` : `commune` · `metropole` · `intercommunal` ·
`departement` · `region` · `etat` · `autre`. Config badges/couleurs : `NIVEAU_CONFIG` dans
`app/utils.ts` (partagée entre `/dossiers/[id]` et `/qui-fait-quoi`). Tout nouvel acteur
ajouté à un dossier doit avoir son `niveau`.

---

## Pipeline veille (`scripts/agents/`)

Collecte → sélection → revue humaine, **incrémentale jusqu'à revue** (refonte 2026-07-05) :

```
scrapers (mairie/OF/presse/mégalis/bruz_mag)
   → data/actus_queue.json                (gitignoré)
   → agent_select (Claude Haiku)
   → scripts/proposals/pending.json       (REGISTRE incrémental, gitignoré)
   → agent_mailer (email des pending)
   → revue humaine → data/actus.json → build + push
```

**Le registre `scripts/proposals/pending.json`** est le pivot : chaque item y entre une
seule fois avec un statut (`pending` / `accepted` / `rejected` + `first_seen`,
`decided_at`, `mailed_at`). `utils.known_urls()` inclut le registre → un item en attente
de revue ou rejeté n'est **jamais** re-scrapé, re-analysé ni re-mailé. Les items à
pertinence 0 sont auto-rejetés (mémorisés). Ne pas recréer de fichiers
`proposals/YYYY-MM-DD.json` (ancien format, archivé dans `proposals/archive/`).

**Revue — `scripts/review_proposals.py`** (convention "on examine les propositions") :
- `--list` : affiche les pending triés par pertinence
- `--accept id1,id2 --reject id3 [--dossier D05]` : publie dans `actus.json` + fige les statuts
- `--purge-accepted` : nettoie les accepted de +60 jours (les rejected restent — mémoire anti re-proposition)
- Après acceptation : `agent_dossiers` → `npm run build` → commit + push `data/`

**Mailer** : envoi quotidien systématique à 17h (un email à chaque run), avec TOUS les
pending du moment ou un message "rien de nouveau" si le registre est vide. Les items
sans date ne sont plus perdus. Depuis le 26/10, les agents en erreur sur le run (`run_agents.py` les passe
à `agent_mailer.run(erreurs=…)`) s'affichent en bandeau rouge et en préfixe du sujet
(« ⚠️ N agents en erreur · … ») : une veille incomplète ne se déguise plus en « Rien de nouveau ». `--dry-run` pour tester sans envoyer. Depuis le 27/08,
le mail inclut aussi les candidats coup de pouce en attente
(`agent_coup_de_pouce.candidats_en_attente()` — section dédiée, sans `mailed_at` : un
candidat reste listé tant qu'il n'a pas de `statut` "publié"/"rejeté" posé à la main
après recopie dans `data/coup_de_pouce.json`) : avant, il fallait penser à taper
`--list` manuellement, ce qui les faisait passer inaperçus.

**IDs** : `utils.stable_id(prefix, url)` (md5) — jamais `hash()` (randomisé par processus).

**Coup de pouce — expiration (`data/coup_de_pouce.json`)** : un item expose 3 mois par
défaut à compter de `dernier_signal` (`app/coup-de-pouce/page.tsx`, `EXPOSITION_JOURS`),
ou jusqu'à `date_fin` si l'échéance est explicite (événement daté — `date_fin` prime
toujours). Passé le délai, l'item ne disparaît pas : il bascule dans la section archive
repliable en bas de page, toujours consultable. Quand un item déjà publié est reconfirmé
par un nouveau signal (bulletin, presse), mettre à jour `dernier_signal` (pas
`date_ajout`, qui reste la date de première découverte affichée sur la fiche) pour
repousser l'échéance de 3 mois.

Agents : `agent_mairie` · `agent_ouestfrance` (Playwright + cookies Chrome ; lève si
dépendance manquante ; alimente aussi `coup_de_pouce_pending.json` via
`agent_coup_de_pouce.depuis_presse()` sur ses articles déjà filtrés — pas de second
scraper OF) · `agent_presse` (Google News RSS) · `agent_megalis` (YouTube RSS)
· `agent_bruz_mag` (PDF) · `agent_signalements` (Gmail — voir sous-section dédiée) ·
`agent_enrichissement_cm` (transcription + Claude) ·
`agent_metropole_delibs` (API open data `data.rennesmetropole.fr`, dataset
`deliberations-rennes-metropole-2021-copie` → queue de veille ; ⚠️ ODSQL : aucun filtre
texte côté API n'est fiable — full-text parenthésé + filtre de champ = 0 silencieux, et
`like` ne matche rien sur les objets à underscores (`B_2026-336-Amenagement_…`, format de
toutes les publications depuis juin 2026 : agent aveugle jusqu'au 26/10). L'agent ne filtre
plus que la date côté API et cherche les mots-clés en Python sur l'objet normalisé ; les CR
du conseil métropolitain ne sont PAS cherchables sur Mégalis) ·
`agent_agenda` (scraping agenda mairie → `evenements.json` **en direct, sans revue** —
événements marqués `source: agenda_mairie`, les saisies manuelles ne sont jamais touchées,
purge auto des événements passés de +30 j) · `agent_dossiers` (hors cron, post-revue).

Lancement : `python3 scripts/run_agents.py` (launchd tous les jours 17h).
Logs : `~/Library/Logs/bruz-en-action-veille.log`.
Environnement d'exécution : venv dédié `~/.venvs/bruz-en-action/` (voir piège 2026-07-01 ci-dessous — ne pas repointer le plist sur un python homebrew direct ou un venv sous `~/Documents`). **Un `brew upgrade` de python@3.14 casse ce venv** (il pointe sur le Cellar de la version patch supprimée — vu le 07/12 : 3.14.5 → 3.14.10) : le recréer avec `scripts/requirements.txt` (commande en tête du fichier), puis `playwright install chromium`, **puis redonner l'Accès complet au disque** au nouveau `~/.venvs/bruz-en-action/bin/python` — **c'est ce binaire-là que lancent les jobs launchd** (`install.sh`, depuis le 09/12) : le venv créé en copies a `python`, `python3`, `python3.14` comme fichiers distincts, l'accès donné à l'un ne vaut pas pour les autres, et ils s'affichent tous « python3 » dans la liste des Réglages. macOS lie l'autorisation à la signature ad hoc du binaire — retirer l'ancienne entrée « python » (−) et ajouter la nouvelle (+), décocher/recocher ne suffit pas. Sans ça, sous launchd seulement, la lecture des cookies Chrome échoue (« Unable to read database file » = `Operation not permitted`) et Ouest-France passe sans abonnement (vu les 07-08/12, corrigé le 09/12) ; depuis une session Claude/Terminal le test passe, il faut tester via un job launchd.

**Jobs launchd versionnés dans `scripts/launchd/`** (templates + `install.sh`) — c'est la
source de vérité, plus `~/Library/LaunchAgents/` seul. `bash scripts/launchd/install.sh`
régénère et recharge les 2 jobs (veille 17h, linkcheck lundi 8h). Le run est wrappé
`perl alarm 1800` (backstop 30 min) + watchdog SIGALRM par agent (300 s) dans
`run_agents.py` — cf. piège du blocage 6 jours (26/08 → 01/09).

### Récap des publications au bureau — `scripts/recap_publications.py` (depuis le 08/12)

Convention « on prépare le récap », **après** revue de la veille → commit + push → déploiement :
1. `python3 scripts/recap_publications.py` : liste ce qui est en ligne et pas encore annoncé
   (articles, nouveaux dossiers, dossiers modifiés hors champs auto `actus_recentes`/`last_activity`,
   brèves), et vérifie que le déploiement du HEAD poussé a réussi. Rien de nouveau → pas de mail.
2. Claude rédige le mail : résumé + lien par publication (dossiers cités « D15 — titre »),
   **questions que l'on pourrait poser aux élus** (demandes d'information, sans reproche),
   **propositions de posts** Facebook/Instagram. Une modif purement technique (lien de registre
   remplacé) ne s'annonce pas.
3. Texte brut affiché, envoi **uniquement sur le « go » de Sylvain** — connecteur Gmail perso,
   à Naoufal et Gilbert (adresses dans `~/.shared-context/annuaire.md`). Jamais d'envoi automatique.
4. Après envoi : `--mark-sent`. État local dans `scripts/proposals/recap_state.json` (gitignoré).

**Ton des posts : systématiquement positif** (consigne du 08/12) — on informe, on met en avant
la bonne nouvelle ; pas de question piège (« qu'a fait la commune ? »), pas de constat de manque,
pas de polémique. Les questions critiques vont dans la section « questions aux élus », jamais
dans les posts.

### Validation données — `scripts/validate_data.py`

Garde-fou avant commit et en CI (step avant `npm run build` dans `deploy.yml`) :
dates ISO ou null, IDs uniques, statuts promesses dans le référentiel, URLs http(s),
pas de `undefined`/`[object Object]` sérialisés. **À lancer avant tout commit de `data/`.**

### QA — link-checker (`scripts/agents/agent_qa.py`)

Vérifie les pages du site déployé (contenu attendu, absence de `undefined`/`[object Object]`) et, avec `--links`/`--links-only`, l'accessibilité de toutes les URLs `source_url`/`url`/`lien` trouvées dans `data/*.json`. Distingue "cassé confirmé" (404/DNS/timeout) d'"anti-bot probable" (403/429 — Ouest-France, HelloAsso, ac-rennes.fr, ARS Bretagne bloquent systématiquement même avec un User-Agent navigateur).

Automatisé en launchd : `com.bruz-en-action.linkcheck`, tous les lundis 8h, même venv dédié que la veille. Logs : `~/Library/Logs/bruz-en-action-linkcheck.log`.

Convention pour les liens confirmés morts sans alternative trouvée : ajouter `<clé>_expiree: true` à côté du champ URL plutôt que de supprimer la source (le link-checker les ignore ensuite).

### Signalements citoyens — `scripts/agents/agent_signalements.py`

Transforme les emails `[SIGNALEMENT]` reçus sur l'adresse des signalements
(`meta.json > contact.email_signalements` — `sylv.bertrand@gmail.com`, **le
même compte que `agent_mailer`**, cf. piège 2026-08-26 ci-dessous). Depuis le
05/12/2026, elle est distincte de l'adresse de contact publique de
l'association (`contact.email` = `bruzenaction@gmail.com`, relevée par le président, non lue par les agents) en tickets
dans `scripts/proposals/signalements.json` (gitignoré). Recherche par sujet
(`subject:"[SIGNALEMENT]"`) — aucun filtre/label Gmail à configurer. Dédoublonnage
par `message_id` directement dans le registre de tickets ; la boîte Gmail n'est
jamais modifiée (scope `gmail.readonly` seul).

Extraction du template best-effort (TYPE/RÉFÉRENCE/MESSAGE/SOURCE/EMAIL DE CONTACT) :
si aucun en-tête n'est reconnu (réponse en texte libre, client mail qui reformate),
le ticket garde `parsed: false` et le corps brut intégral plutôt que de perdre le
signalement.

- `--list` : tickets au statut `nouveau`
- `--close id1,id2` : marque des tickets `traité` après action (correction du site
  faite à la main, ou signalement classé sans suite)

**Setup requis avant premier run (une fois)** : même compte que le mailer →
réutilise son client OAuth (`~/.bruz-mailer-gmail/client_secret.json`, repli sur
`~/.bruz-signalements-gmail/client_secret.json` si absent) — pas de nouveau
projet Google Cloud à créer. Seul le token diffère (`~/.bruz-signalements-gmail/token.json`,
scope `gmail.readonly` propre à cet agent). Lancer **`python3 scripts/agents/agent_signalements.py --setup`**
une fois à la main pour le consentement navigateur (`--setup` est la seule voie
qui crée le token — un `run` nu se saute tant que le token n'existe pas, pour ne
jamais déclencher `flow.run_local_server()` sous launchd, cf. incident 6 j du 26/08).

---

## Règles métier

- **IDs dossiers** : `D01`, `D02`, … format fixe — ne jamais renuméroter
- **Promesses** : 50 au total — statuts : `non_commence` · `en_cours` · `tenu` · `partiel` · `abandonne` · `inconnu`
- **Élus opposition** : inclus dans `elus.json` — rôle neutre/factuel
- **Ton éditorial** : factuel, sourcé, constructif — pas de militantisme partisan
- **Segments ML** : sans objet ici (projet citoyen, pas ProPME)

---

## Pièges connus
### 2026-12-24 — Correction en attente, effectifs, échanges avec les élus
- **La veille publie tout ce qui est modifié dans `data/`** (`git_commit_push` : `git add data/`, commit, push). Ne jamais y laisser une correction non validée : la garder en patch hors du dépôt, puis `git apply` au moment de publier.
- **Vérifier un effectif en additionnant son détail** (D07 : 8 agents annoncés, 9 listés). Séparer les policiers des autres agents et dire si le responsable est compté.
- **Trames et brouillons internes ne se transmettent pas aux élus** : préparer une version courte (sujet, questions, faits à vérifier). Un propos d'élu se confirme par un document avant publication.

### 2026-12-17 — Bruz en Action (revue de veille, récap, agent Presse)
- **Actes Mégalis : relire le PDF entier.** 5 résumés de la sélection sur 13 retenus étaient faux (quote-part EPF prise pour celle de la Ville, avenant Plan B lu à l'envers, acompte pris pour la subvention, dérogation demandée présentée comme accordée). La dernière page est souvent scannée : le vote ne se lit qu'en OCR (`pdftoppm -r 300` + `tesseract -l eng`, pas de modèle `fra`). Des faits utiles sont hors sujet de l'acte (Sainte-Rose-de-Lima dans la convention MCE, responsable de PM vacant dans le tableau des effectifs).
- **Google News renvoie 429 dès la 1re requête certains soirs** : pause de 2 s + un seul nouvel essai après 30 s par run (6f90030) ; attendre à chaque refus dépasserait le watchdog de 300 s.
- **Questions aux élus et posts** : tenus dans le Google Sheet « Questions aux élus - Bruz en Action » (onglets « Questions » et « Posts », ce dernier créé le 17/12), alimentés à chaque récap. Une actu n'a qu'un lien source : un procès-verbal se publie comme actu à part.
### 2026-12-17 — Revue Mégalis : relire tout le PDF ; Google News 429 ; questions et posts dans le Drive
- 5 résumés de la sélection sur 13 retenus étaient faux (qui paie, sens de la décision, acompte pris pour le total) malgré l'extrait PDF. **Relire chaque acte retenu en entier**, et parcourir aussi ceux qu'on rejette : des faits utiles sont hors de leur sujet (fin des repas pour Sainte-Rose-de-Lima dans la convention MCE, poste de responsable de PM vacant dans le tableau des effectifs).
- Dernière page souvent scannée, donc vote invisible sans OCR : `pdftoppm -r 300 -png` + `tesseract -l eng` (modèle `fra` absent).
- Google News renvoie 429 dès la 1re requête certains soirs : `agent_presse` fait une pause de 2 s et un seul nouvel essai après 30 s par run (6f90030).
- Questions aux élus et propositions de posts : Google Sheet « Questions aux élus - Bruz en Action » (onglets « Questions », « Posts »), mis à jour à chaque récap. Une actu n'a qu'un lien source : un procès-verbal se publie comme actu à part.

### 2026-12-14 — Illustrations générées par IA : cadre blanc et bandeau très étroit
- Les images reçues (1408 × 704) ont un cadre blanc de 36 à 52 px : le rogner avant `scripts/integre_illustration.py`, qui ne le fait pas.
- Sur ordinateur, le bandeau d'un dossier fait 1200 × 260 px en `object-fit: cover` : seule une bande centrale est visible (les enfants de D25 sont presque hors cadre). Demander dans le prompt les personnages et sujets clés à mi-hauteur, et contrôler la page rendue, pas seulement l'image.

### 2026-12-14 — Échéances (connexion `claude`, domaine) : les lire à la source
- Connexion du CLI : `~/.local/bin/claude auth status` → `loginExpiresAt` (22/12/2026 à 13h55 heure de Paris au 14/12), au lieu d'une fourchette estimée.
- Domaine : `whois -h whois.nic.fr bruzenaction.fr` → échéance 04/12/2029. « Renouvellement : Aucune » chez OVH avait été pris à tort pour une urgence.

### 2026-12-07 — Registre ADS Mégalis : chaque publication supprime la précédente
- Le registre des autorisations du droit des sols est republié à chaque mise à jour sous un nouvel ID (`Hors_prefecture/2026/<id>/<hash>.pdf`) et l'ancien passe en 404 : le lien du 27/11 (1239190) est mort le 05/12, remplacé par 1244390. **À chaque nouvelle version : remplacer toutes les URL de l'ancienne dans `data/dossiers.json`** (D05, D10, D15, D24) et comparer les décisions plutôt que publier une actu.

### 2026-11-28 — Dette 2023 affichée à 81 €/hab au lieu de 568 (ratio de note synthétique repris tel quel)
- Le tableau « ratios » de la note du CFU 2023 (Ville) est incohérent (encours/pop = 81 €, RRF/pop = 2 071 € ⇒ population implicite de 13 200 hab). Repris tel quel, il a produit pendant des mois « dette quasi nulle » et « premier recours à l'emprunt en 2024 » dans D03 et /statistiques. Vrai encours : 11,1 M€ (ROB 2025, DGFiP, OFGL, à l'euro près).
- **Un chiffre financier ne se publie que recoupé par une 2e source indépendante** (DGFiP `series_dgfip`, OFGL `series_ofgl`, CFU, ROB). `validate_data.validate_finances()` bloque désormais tout écart > 1 % entre DGFiP et OFGL sur la dette, et entre CFU et DGFiP/OFGL sur les grandes masses.
- Les « charges de fonctionnement » DGFiP incluent les amortissements (ordre) et les « produits » les cessions : pour « recettes − dépenses = épargne », utiliser la série OFGL. L'équipement DGFiP inclut les subventions d'équipement versées (≠ OFGL en 2019/2021/2023).
- CFE/CVAE des entreprises bruzoises (Safran compris) = Rennes Métropole (FPU), jamais la commune.
