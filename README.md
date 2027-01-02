# Hémicycle

Explorer l'activité de l'Assemblée nationale (17e législature) : palmarès des députés et des groupes, cartes de France, fiches, scrutins, débats, un onglet **Bizarreries** (phénomènes étonnants, corrélations douteuses) et une page **Comprendre** sur le travail de l'Assemblée.

Votes, présence, commissions, amendements, questions, comptes rendus de séance, liens entre députés, déclarations d'intérêts HATVP (députés et sénateurs) et projections. Une partie **Sénat** propose le même suivi pour les sénateurs depuis octobre 2023. Une rubrique à part, **Budget**, relie recettes et dépenses publiques.

## Lancer

Il faut [uv](https://docs.astral.sh/uv/) (qui installe Python 3.13 au besoin) et Node 22.

```bash
uv sync && npm install && uv run pre-commit install
```

```bash
npm run data
```

```bash
npm run dev
```

`npm run data` télécharge environ 650 Mo la première fois, puis seulement ce qui a changé. Le calcul prend environ trois minutes. `npm run build` produit `dist/`, un dossier statique à déposer sur n'importe quel hébergeur : aucun serveur ni base de données.

## Organisation

| Dossier | Rôle |
|---|---|
| `pipeline/fetch.py` | téléchargement avec reprise (Assemblée, HATVP, Sénat) |
| `pipeline/ref.py` | députés, groupes et mandats, datés |
| `pipeline/votes.py` | matrice nominative, positions de groupe, proximités |
| `pipeline/amendements.py` | sort, organisations citées, textes copiés |
| `pipeline/debats.py` | temps de parole, interruptions, vocabulaire, tonalité |
| `pipeline/activite.py` | commissions et questions |
| `pipeline/hatvp.py` | déclarations d'intérêts |
| `pipeline/projections.py` | habitudes de vote et test à l'aveugle |
| `pipeline/build.py` | assemble tout dans `public/data` |
| `pipeline/senat.py`, `senat_bases.py` | partie Sénat, calculée à part dans `public/senat` (`npm run data:senat`, environ 620 Mo la première fois, une minute de calcul) |
| `outils/carte.mjs` | fabrique `public/geo/carte.json`, le fond de carte (versionné, à refaire si le découpage change) |
| `outils/budget.py` | fabrique `public/budget/`, les comptes publics de la rubrique Budget (versionnés, annuels : `uv run outils/budget.py` après chaque publication de l'Insee ou du budget) |
| `src/senat/` | pages du Sénat (`#/senat`) ; définitions et sens des classements dans `indic.js` |
| `src/` | site Svelte ; définitions dans `src/lib/metrics.js` et `aide.js`, sens des classements dans `classements.js`, verdicts statistiques dans `correlations.js` |

## Qualité du code Python

Ruff formate et vérifie, Pyright contrôle les types avec le moteur et le niveau de Pylance. Tout est réglé dans `pyproject.toml` et s'applique à quatre endroits : l'éditeur (`.vscode/`), chaque commit (pre-commit), les modifications de Claude Code (`.claude/`) et GitHub (`qualite.yml`).

```bash
uv run pre-commit run --all-files
```

Dependabot propose chaque semaine les mises à jour uv, npm et GitHub Actions. Rien n'est fusionné automatiquement, car toute fusion dans `main` republie le site.

## Mesure d'audience

Google Analytics 4, seulement après accord du visiteur (`src/lib/audience.svelte.js`). Sans identifiant `G-…`, il n'y a ni mesure ni bandeau. Dans GA4 : le flux commun aux sites de `aremy.github.io` (le chemin les distingue), *mesures améliorées* désactivées de préférence (doublons ; le code les empêche déjà de voir les liens sortants), Google Signals désactivé. L'identifiant va dans `ID`, en tête de ce fichier (ou `VITE_GA_ID` au moment du build).

| Événement | Paramètre (dimension personnalisée, portée événement) |
|---|---|
| `page_view` | `section`, `metric` |
| `setting_chosen` | `setting` |
| `search_opened`, `search_result_opened` | `search_result_type` (type de page ouverte) |
| `external_link_opened` | `external_site` |
| `reading_completed` | aucun |

## Mise à jour chaque nuit

`.github/workflows/publier.yml` découple trois étapes et saute celles dont le résultat est déjà en cache :

| Déclencheur | Télécharge | Calcule | Construit et publie |
|---|---|---|---|
| chaque nuit, ou lancement manuel | ce qui a changé | oui | oui |
| push qui modifie `pipeline/` ou `uv.lock` | non | oui | oui |
| tout autre push | non | non | oui |

GitHub efface un cache inutilisé pendant 7 jours ; l'étape manquante est alors refaite. À activer dans *Settings > Pages > Source : GitHub Actions*.

La publication s'arrête si plus de 2 % des scrutins recalculés s'écartent des totaux officiels.

## Choix éditoriaux

- Présidents (Assemblée, groupes, commissions) et anciens ministres hors classement par défaut ; il faut au moins 1 000 scrutins pour être classé.
- Congés maladie et maternité absents des données : le site le rappelle.
- Conjoints et collaborateurs ne sont jamais nommés.
- Les déclarations de patrimoine des parlementaires, consultables seulement en préfecture, ne sont pas utilisées.
- La tonalité est un comptage de mots dont les listes sont publiées, pas une lecture d'intention.

La page « Méthode et limites » du site détaille chaque calcul.

## Sources

[Assemblée nationale](https://data.assemblee-nationale.fr/), [HATVP](https://www.hatvp.fr/open-data/), [Sénat](https://data.senat.fr/), sous Licence Ouverte.
