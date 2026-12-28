# BACKLOG — Bruz en Action

## 🔴 En cours

- [ ] **Bascule bruzenaction.fr (05/12)** — DNS OVH, code (38fe760) et domaine GitHub Pages faits ; déploiement OK, certificat HTTPS approuvé et HTTPS forcé. Reste : (2) passe navigateur sur `https://bruzenaction.fr` (nav, carte, images, bouton Signaler) ; (3) renouvellement du domaine affiché « Aucune » dans le manager OVH — **non urgent : échéance le 04/12/2029** (registre AFNIC, vérifié le 14/12) ; activer le renouvellement auto avec le président (Naoufal) à l'occasion ; (4) mettre à jour les liens publiés ailleurs (Facebook, Instagram, signatures, `meta.json`). **14/12 : le site s'ouvre bien sur le téléphone de Sylvain (illustration D25 visible)** ; la connexion TLS reste coupée depuis le Mac seulement (curl IPv4 et IPv6) → blocage probablement local (Mac ou réseau), cause non établie.
- [ ] **Veille — connexion du CLI `claude` à renouveler avant le 21/01/2027** (`loginExpiresAt` lu le 22/12 après `/login` ; la sélection a planté le 22/12 à 17h faute de renouvellement, veille relancée à la main à 17h27, OK). Solution durable : `claude setup-token` (jeton d'un an pour les jobs sans surveillance).
- [ ] **Veille — alerte trompeuse** : un `claude` introuvable ou cassé (`Exec format error`) est classé « cause réseau, rien à faire » par `run_agents.py` ; le traiter comme une vraie erreur.
- [ ] **Supprimer `~/.venvs/bruz-en-action.cassé-3.14.5`** (demander avant) — le départ autonome de 17h est confirmé les 11 et 12/12.
- [ ] **« À la une » de l'accueil (`components/ALaUne.tsx`, cc62c0b)** — une passée le 16/12 sur Cicé-Blossac (`of-7bab3a7c`) ; reste le pôle santé de la rue de Gavrinis, à épingler quand son actu sera prête (champs `a_la_une`, `titre_court`, `impact` dans `actus.json`) ; à chaque revue, donner un `titre_court` aux actes Mégalis (intitulés bruts illisibles).

*(rien — l'audit site fond & forme, `AUDIT_SITE_2026-07.md`, est terminé : lots 1 à 4 tous livrés, dernier en date le 17/07 avec `/histoire`, `/connaitre-bruz` et `/glossaire`. Détail dans le git log.)*

> ⚠️ Le 2026-07-27, deux reliquats de cet audit ont été retrouvés **en production** alors que les lots étaient marqués clos : `/metro` (B9) jamais supprimée et toujours servie en 200, et le câblage en dur des liens dossiers (B10). Un troisième défaut (libellés coupés en deux lignes dans les déroulants de la nav) n'est apparu qu'en ouvrant réellement un menu dans le navigateur. Avant de cocher un lot d'audit, ouvrir le site déployé et manipuler l'UI — le diff et le build vert ne montrent ni les pages orphelines ni les défauts de rendu derrière une interaction.

## 🟠 Prioritaire — Contenus annoncés à Patrick Roullé (mail du 28/11, Cc Gilbert)

> Principe convenu : le dialogue BEA / Municipalité alimente le site ; les réseaux sociaux s'animent avec des flash cards extraites du site.

- [ ] **Grand article « prise de mandat »** — l'état dans lequel la nouvelle équipe a trouvé la commune, avec un zoom sur l'acte manqué du groupe scolaire du Vert-Buisson. Matière à recueillir auprès de Patrick.
- [ ] **Trois zooms : urbanisme, finances, RH** — dans l'esprit d'un planning *high level* : ce qui est déjà engagé et qui engage la commune (décidé par d'autres), puis les marges de manœuvre et les blocages pour réaliser le programme. Finances : s'appuyer sur D03 (revu le 28/11) et `/statistiques#finances`. RH : 234 ETP, chapitre 012 à 10,8 M€ (CFU 2025).
- [ ] **Dossier écologie — suite de D26** (créé le 30/11 : biodiversité et végétalisation, actes du CM du 16/11 classés) : volet « résilience » à décider (dans D26 ou avec D13 canicule). **EC3** : les mares et haies du label TEN relèvent des continuités écologiques, mais la promesse reste `non_commence` → à trancher dans l'audit des statuts.
- [ ] **Dossier « eau »** — nouveau dossier, illustration prête (`input/illustrations/eau-src.jpeg`, à passer dans `scripts/integre_illustration.py` une fois le dossier créé). Premières pièces versées le 01/12 : actu sécheresse (sortie du niveau crise, classée D13 faute de dossier eau) et permis de la station d'épuration rue Charles-Coudé (Rennes Métropole, déposé le 09/10, noté dans D05) — à rapatrier dans le dossier eau à sa création.
- [ ] **Interviews *insider* sur les dossiers** — trambus (D01) et ZAC (D02). D01 « En profondeur » relu le 28/11. Règle de rédaction : séparer la parole d'élu (citée, nommée, datée) des faits sourcés. L'interviewé n'est pas une source pour les faits (Patrick est délégué aux mobilités).
- [ ] **Flash cards pour les réseaux sociaux** — format et outil à définir (extraction depuis les dossiers et `/statistiques`).

## 🟠 Prioritaire — Fonctionnalités

- [ ] **Référencement Google** — fichier de validation Search Console en ligne le 25/12 (`public/googlece0bfba273bce1d4.html`, ne pas supprimer). Reste côté Search Console : valider, envoyer `sitemap.xml`, demander l'indexation de l'accueil et des dossiers phares ; puis obtenir des liens vers le site (HelloAsso, Facebook, Instagram, annuaire de la mairie).
- [ ] **Statuts de promesses à réexaminer avec le maire** (alimente l'audit ⏸ plus bas) : **P3 #33 « repas annuel des aînés »** passée `en_cours` le 26/10 (repas CCAS du 18/10, complet) — reste à établir si c'est une création du mandat ou une tradition antérieure, et à constater le rythme annuel avant `tenu`. **P4 #34 « sécurité aux abords de toutes les écoles »** : une offre d'emploi d'agent de sécurité est ouverte (limite 30/09), mais le périmètre couvert n'est pas public.
- [ ] **Promesses mises à jour le 12/11 d'après la tribune de la majorité (Bruz Mag n°262) — à confirmer par un acte** : M1 trambus (terminus « positionné » à la gare, aucune décision Rennes Métropole), EC1 (végétalisation place Joly, lien avec les travaux de la semaine 864 non établi), S3 vidéoprotection (audit seulement), SC1 boulodrome (aucune délibération). À relire : **P6 piscine de la Conterie** (tribune coupée en bas de page, non lue) et **U4** à recouper avec le « marché rénovation thermique » du CM du 12/10.
- [ ] **Parole des élus** — enrichir `data/elus.json` au fil du mandat

## 🟡 À faire — Agents de veille
- [ ] **Sélection — résumés Mégalis encore faux malgré le texte du PDF** : revue du 17/12 (CM du 14/12), 5 résumés sur 13 retenus corrigés à la main, les erreurs portant sur qui paie et le sens de la décision : quote-part EPF de 425 k€ présentée comme celle de la Ville, avenant Plan B lu à l'envers, acompte de L'Escale (72 k€) pris pour la subvention (144 k€), dérogation de la semaine de 4 jours présentée comme accordée. En cause, probablement l'extrait de 1 800 caractères (montants et dispositif au-delà) et les dernières pages scannées (vote invisible sans OCR). Pistes : élargir l'extrait autour de « délibéré », passer en OCR les pages sans couche texte.

- [ ] **Fiches de conseils : reliquats du rattrapage du 20/12** : séance du 28/04/2025 absente de `cms.json` (10 actes sur Mégalis) ; numéros sans acte trouvé : 25-09-20, 25-06-02-8, 26-03-14 (avenant école de Ker Lann, inscrit à l'ordre du jour) ; vote absent du PDF pour 26-03-27.
- [ ] **Ouest-France — articles départementaux qui citent Bruz seulement dans le texte** : la reconnaissance en catastrophe naturelle sécheresse (24/12, 25 communes) n'avait Bruz ni dans le titre ni dans l'URL ; repérée à la main le 25/12. Piste : lire le corps des articles « Ille-et-Vilaine / Rennes » récents et y chercher « Bruz ».
- [ ] **Catastrophe naturelle sécheresse 2026 (D13)** : demander à la mairie combien de maisons bruzoises sont concernées ; après le 23/01/2027 (fin des déclarations), retirer `a_la_une` et mettre l'actu au passé.
- [ ] **Sélection — articles de classement métropolitain rejetés à tort** : « Pacé en baisse… » (18/12) écarté en pertinence 0 alors qu'il donnait la population de Bruz ; repêché à la main.
- [ ] **Bulletins retirés par la mairie** : 9 numéros de la Semaine à Bruz en 404 sans copie archivée (constat du 27/12). Décider si l'on garde une copie de chaque PDF dès sa parution (droit de réhébergement à vérifier) ou si l'on demande l'archivage à la Wayback Machine.
- [ ] **Alerte de panne sur la page des bulletins** (Bruz Mag, Semaine à Bruz) : si elle ne répond pas, le mail ne le dit pas encore, contrairement aux autres sources (13/12)
- [ ] **Pages mairie re-proposées en « (mise à jour) » sans changement visible** — « Broyage des végétaux à domicile » est revenu 4 fois depuis le 09/10 (rejets des 12/10, 09/12 et 13/12). Piste : ne re-proposer une page déjà rejetée que si son texte principal change vraiment (comparer le contenu, pas la page entière).
- [ ] **Extraction des bulletins trop pauvre sur les travaux/équipements** : `points_cles` = ~8 lignes génériques. Le Bruz Mag n°262 contenait boulodrome (2028), centrale solaire, foyer du FC, gymnases de Ker Lann, parking Pagnol, priorité écoles ; rien n'avait été capté (rattrapé à la main le 12/11 dans `promesses.json`). Piste : passe dédiée « travaux, équipements, subventions » sur les bulletins et résumés de CM.
- [ ] **CM du 12/10 — suivre les décisions** : publiés le 18/10 (liste des délibérations, PV du 21/09, fonds de concours Prigent/de Gaulle, marché rénovation thermique, convention Fondation étudiante). Rejetés : cession parking Pagnol, décisions du maire, CST, postes (DGS déjà couvert dans la fiche CM). Fonds de concours lié à D13 le 26/10.

- [ ] **Vérifier en conditions réelles que `sylv.bertrand@gmail.com` reçoit bien les signalements** (consentement OAuth fait le 05/09, `token.json` créé — reste ce test) : s'envoyer un email de test via le bouton "Signaler" du site déployé, pas seulement relire le code. Commande : `~/.venvs/bruz-en-action/bin/python3 scripts/agents/agent_signalements.py --setup` — utiliser le python du venv dédié, pas le `python3` système (sinon `ModuleNotFoundError: google_auth_oauthlib`).
- [ ] **Étendre les motifs interdits de `validate_data.check_urls_interdites()`** — le garde-fou créé le 01/08 n'attrape que `consent.google.com` et `organization/commune-de-bruz`, les deux cas déjà constatés. Toute nouvelle URL « vivante en apparence » (200 + page de repli) devra y être ajoutée. À terme, mieux vaudrait apprendre à `agent_qa --links` à comparer le contenu servi au contenu attendu, plutôt que d'entretenir une liste noire.
- [ ] **agent_coup_de_pouce — surveiller les premiers runs, bulletins (cron 17h, depuis le 28/07) et presse (depuis le 25/08)** :
  - *Bulletins* : l'extraction des PDF est le point fragile (3 défauts d'attribution corrigés au test : débordement entre colonnes, domaine d'email pris pour un site, en-tête de rubrique collé au titre) — **relire les contacts de chaque candidat contre le PDF avant publication**. Motifs `SIGNAUX` volontairement stricts : élargir si des appels évidents passent à travers.
  - *Presse* : `agent_ouestfrance.run()` passe ses articles filtrés à `agent_coup_de_pouce.depuis_presse()` (même registre `coup_de_pouce_pending.json`). Testé sur articles synthétiques seulement, pas encore vu en conditions réelles (cookies Chrome + Playwright). Le dédoublonnage `deja_connus` compare des titres normalisés : un même sujet titré différemment entre bulletin et presse peut revenir deux fois, la revue humaine tranche. Sources à évaluer plus tard : OnParticipe, podcast Radio Laser.
- [ ] **Lire l'article complet avant sélection (Ouest-France + liens Google News résolus)** — constaté le 12/10 : Playwright + cookies Chrome (`agent_ouestfrance._get_chrome_cookies()`) lit les articles OF **en entier** (200, pas de 403), y compris ceux venus de Google News une fois le lien résolu. Aujourd'hui `agent_select` ne voit que titre + extrait et Haiku extrapole (ex. `of-97a8ec45` résumé en « filière » alors que c'est le PhD Track quantique de l'ENS, 6 étudiants). Piste : récupérer le corps de l'article dans le pipeline et le passer à la sélection. ⚠️ Chargement lent (un `goto` a dépassé 25 s — utiliser `wait_until="commit"` + `wait_for_selector('article p')`).
- [ ] **agent_bruz_mag — revoir un bulletin traité par le cron 17h** : le n°863 (22/10) a échoué sous cron (CLI `claude` déconnecté du 20 au 23/10 — l'erreur était vide car seul stderr était loggé, corrigé le 26/10) ; rattrapé à la main le 26/10, 8 points propres. Reste à voir un numéro extrait par le cron lui-même.

## 🟡 À faire — Dossiers à instruire

- [ ] **Prêt de 4 M€ (D03)** : versement prévu au 30/06/2026 (maquette du BP 2026), à confirmer dans le CFU 2026 (printemps 2027).
- [ ] **D07 — projet de loi polices municipales** : débat à l'Assemblée à partir du 11/01/2027, puis commission mixte paritaire si le texte est modifié. Mettre à jour « En profondeur » et la liste « ce qu'on suit » selon le vote.
- [ ] **D07 — à préciser avec Philippe Pagès** : les 16 caméras sont-elles toutes prévues en 2027 ? l'hôtel de police est-il engagé ? Confirmer aussi les 6 000 étudiants de Ker Lann (source : Wikipédia).
- [ ] **D07 — police municipale** : vérifier l'arrivée du policier supplémentaire (01/02/2027) et le recrutement du chef de service, puis mettre à jour D07, « En profondeur » et la promesse S1.
- [ ] **Ton — avis du bureau** : « Nous soutenons la majorité Houssin » (« En profondeur » D01) alors que D03 et D07 disent sans position ; « mal implantés » (titre D12) ; « déclarations ambiguës » (D11).
- [ ] **Programmes immobiliers de Ker Lann (D20)** — Patrick en a évoqué deux (25/12), à identifier avec lui. Candidats : My Campus (Bouygues, déjà dans D20 ; 75 logements sociaux Néotoa en plus selon PSS-archi) et Kleezi (Lamotte, 35 rue Louis-Blériot, 87 ou 90 logements, livraison T2 2029, absent du site). Vérifier dans le registre ADS avant de publier.
- [ ] **Titres d'actus illisibles dans les dossiers** — intitulés bruts de délibérations (« Revision et modification des autorisations de programme… (ap/cp) »), plus visibles depuis que l'actualité est en tête (26/12) : les réécrire en français courant, et afficher `titre_court` quand il existe.
- [ ] **D12 — actus hors sujet** : trois des quatre `actus_recentes` ne parlent pas du city stade (départ du DGS, délégations des élus, parcours sportifs) ; les retirer et voir pourquoi `agent_dossiers` les y range (mots-clés « gymnase », « équipements sportifs » ?).
- [ ] **Ker Lann (M08)** : retrouver le vote du Conseil métropolitain du 05/02/2026 et confirmer la fin de Terre & Toit (seule source : Ouest-France, résumé)
- [ ] **PPRI (D27)** : annexe des demandes de Bruz et carte des zones à trouver ; webinaire préfecture le 07/01/2027, enquête publique début 2027
- [ ] **Incinérateur (M03)** : date de remise en service et taux de TEOM 2027 à suivre
- [ ] **Registre ADS (Mégalis, 27/11) — suites** : identifier le bâtiment de la démolition totale rue du Huit-Mai-1944 (PD 035 047 26 00014, commune, D24) ; suivre la décision sur la station d'épuration ; relire contre le PDF les lignes versées le 01/12 (OCR en colonnes). Prochains registres : même traitement — exploiter dans les dossiers plutôt que publier en actu.
- [ ] **D12** — City stade Siméon Belliard : toujours aucune délibération budgétaire trouvée pour la reconstruction (250-300k€ annoncés) ni avancée sur la procédure judiciaire riverains — re-vérifié le 05/09 (WebSearch), rien de neuf — re-vérifier périodiquement
- [ ] **D21 (Culture)** — Grand Logis : programmation, événement d'ampleur et évolution de jauge évoqués par la mairie (OF 10/07) mais aucun détail concret trouvé — re-vérifié le 05/09, la saison 2026-2027 est en ligne (legrandlogis-bruz.fr) mais toujours aucune trace de l'événement d'ampleur/jauge annoncé — re-creuser dès que la mairie communique
- [ ] **idees_ailleurs** — alimenter les dossiers avec des pratiques d'autres communes. État au 2026-07-27 : renseigné sur D13 (5 idées), D15 (3) et D05 (2) ; **vide sur les 15 autres** (D01, D02, D03, D04, D06, D07, D10, D11, D12, D16, D20, D21, D22, D23, D24)
- [ ] **D22 (Bonna Sabla)** — site racheté par Rennes Métropole via l'EPF de Bretagne (OF 04/06/2026, corrigé le 09/12) : retrouver l'acte (délibération Métropole/EPF, date, prix), puis suivre la reconversion (entreprises, emplois) et la sécurisation du site.
- [ ] **D23 (Démocratie locale)** — créé le 17/07 (pilier 7, 5 promesses D1-D5 toutes non_commence) : suivre toute délibération créant CMJ/Conseil des sages ou désignant des référents de quartier. **Renommage place du Vert-Buisson → place Robert-Barré** : dossier enrichi le 05/09 (délibération du 03/07, alerte Collectif médical du 27/08) — à suivre : la réponse du conseil municipal, et si ça prend encore de l'ampleur, reposer la question d'un dossier à part entière.
- [ ] **D11 (Manoir de la Noë)** — résultat de la concertation citoyenne « Nos Lieux Communs » du 9 juillet 2026 (usage de la partie non occupée du bâtiment/terrain) pas encore public — re-vérifié le 05/09 (WebSearch), rien de neuf sur l'issue de cette réunion spécifique — à suivre


- [ ] **D15 — confirmer les spécialistes listés par Keskeces** (2 dermatologues, 2 psychiatres, 5 radiologues, sans adresse) dans l'annuaire Ameli (rendu JS : passer par Chrome). Seuls la dermatologue de Ker Lann et l'ophtalmologue rue du Petit-Bé sont confirmés.

## 🟡 À faire — Design & Illustrations

- [ ] **Illustration `/histoire`** — page livrée sans image dédiée, à ajouter si besoin
- [ ] **Tout nouveau dossier doit repartir de `PROMPTS_ILLUSTRATIONS.md`** (bloc de style + `scripts/integre_illustration.py`) — les 18 dossiers sont illustrés au 2026-07-27, ne pas laisser un nouveau dossier sans image
- [ ] **Nom de domaine propre** — en attente de financement (pas d'action possible pour l'instant)

## 🟡 À faire — Données & Connaissance

- [ ] **Glossaire** — `/glossaire` livré le 17/07 mais ne consolide que le champ `glossaire` de D03 (8 termes) ; l'ajouter à d'autres dossiers au fil de l'instruction (finances D04, urbanisme D02/D05, etc.)
- [ ] **`RECHERCHE_HISTOIRE.md` — trous mineurs restants** (non bloquants, page `/histoire` déjà publiée) : page histoire de la mairie (lien mort 404), période pavillonnaire 1960-90 non détaillée par quartier, histoire de Pont-Réan, illustrations via archives départementales 35
- [ ] **bruz.json** — entretenir la base au fil de l'eau (dernière revue 2026-07-20 : CFU 2023/2024/2025 et BP 2026 chiffrés en détail dans `finances_communales`)
- [ ] **D03 — g1 (chapitre 731) 2015-2021** : toujours non publié en open data. Les séries DGFiP/OFGL 2009-2025 (`scripts/fetch_finances.py`) couvrent désormais l'évolution du budget sur /statistiques ; seul le détail chapitre 731 manque. Piste : demander les comptes administratifs à la mairie.
- [ ] **Finances — rafraîchir chaque année** : `python3 scripts/fetch_finances.py --force` dès la publication DGFiP/OFGL de l'exercice N-1 (été), puis saisir les grandes masses du nouveau CFU (`cfu_AAAA.grandes_masses`, mars) ; `validate_data.py` recoupe les sources. Prochain jalon : CFU 2026 (printemps 2027) → versement effectif du prêt CMB de 4 M€.
- [ ] **Fin de l'aide fonds de soutien (348 k€/an)** : date d'arrêt à établir. L'OFGL montre la créance à 0 fin 2025 alors qu'elle baissait de 0,43 M€/an — vérifier dans la maquette du CFU 2025.

## 🟡 À faire — Promesses

- [ ] **Audit statuts promesses.json** — ⏸ EN ATTENTE : discuter d'abord avec le maire des modes d'interaction/remontées avant de statuer (décision 2026-07-05). Contexte : les 50 promesses étaient toutes bloquées à `non_commence` depuis la création du tracker (jamais resynchronisées avec les décisions actées dans les dossiers). Une seule corrigée à ce jour (E1/#17 "adjoint vie économique" → `tenu`, 2026-07-04) — repasser sur les autres promesses liées à des décisions déjà actées ailleurs sur le site (ex. D04 maintien du taux TFB, D13 activation plan canicule)

## 🟡 À faire — Technique

- [ ] **Pages « En profondeur » codées en dur (`app/dossiers/[id]/en-profondeur/page.tsx`) : elles dérivent des dossiers** — constaté le 28/11 sur D03, D02 et D07 (affirmations périmées ou contredites par le dossier). Les repasser à chaque enrichissement de dossier ; à terme, tirer leurs chiffres de `dossiers.json` / `bruz.json` plutôt que du TSX. D01 relu et corrigé le 28/11.
- [ ] **Liens morts vers ville-bruz.fr (≈ 98)** : la mairie supprime les pages d'événements passés et ne garde en ligne que la dernière « Semaine à Bruz » (n°850 à 863 en 404). Basculer les sources de bulletins vers web.archive.org ou poser `url_expiree: true` ; l'agenda (événements passés purgés à +30 j) peut rester tel quel.
- [ ] **D02 — « 67 logements au Vert-Buisson » (Ouest-France, juillet 2025)** : le Vert-Buisson n'est pas nommé parmi les six secteurs de la délibération de création de la ZAC (15/12/2025) — rattachement à vérifier.

- [ ] **Build CI fragile : polices Google Fonts téléchargées au build** — le 22/11 (run 45029908026, push de `evenements.json`) `npm run build` a échoué sur `jetbrains_mono` (« Module not found » sur `fonts.gstatic.com`) ; relancé par un nouveau push, succès. Incident réseau du runner, pas de régression de code. Si ça se répète : héberger les polices (`next/font/local`) ou ajouter un retry dans `deploy.yml`. Le site en ligne n'a pas été touché (le déploiement ne se fait qu'après un build réussi).
- [ ] **CRs réunions** — réimporter les docx (encodage zip raté sur les accents) — fichiers source à relocaliser
- [ ] **Actus** — enrichir au fil des décisions

- [ ] **`presse-f2c23dbc` (Grand Logis, publié le 10/07) — source à retrouver** : l'URL stockée était tronquée à 291 caractères (identifiant d'article coupé), ni déballable ni résolvable. Marquée `source_url_expiree: true` le 01/08. Recherche web du 05/09 infructueuse (Ouest-France non indexable, rien d'équivalent ailleurs) — à re-sourcer à la main si l'article est retrouvé, sinon via l'extension Chrome Ouest-France (cf. piège 2026-09-01 sur agent_select). Voir aussi le dossier D21 ci-dessus, même sujet.

## 💡 Idées

- Alertes email/RSS quand une promesse change de statut
- Export PDF du tableau de bord par pilier
