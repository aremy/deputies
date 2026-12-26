# Hémicycle

Pipeline Python (`pipeline/`) qui produit des JSON statiques, lus par un site Svelte (`src/`). Voir `README.md` pour l'organisation.

## Python

- **uv uniquement**, jamais `pip` ni `requirements.txt`. Ajouter une dépendance : `uv add <paquet>` (outil de développement : `uv add --dev <paquet>`). Lancer : `uv run …`. Committer `uv.lock`.
- **Ruff** formate et vérifie, **Pyright** en mode `standard` contrôle les types (équivalent Pylance). Réglages dans `pyproject.toml`.
- Avant de rendre un travail : `uv run pre-commit run --all-files` doit passer. Ne pas contourner avec `--no-verify`.
- Corriger la cause plutôt que d'ajouter `# noqa` ou `# type: ignore`. Si c'est inévitable, viser une règle précise et dire pourquoi.
- Chemins avec `pathlib`, annotations sur les nouvelles fonctions, docstrings et commentaires en français.

## Données

- Un remaniement du pipeline ne doit changer aucun chiffre : comparer `public/data` avant et après, avec `PYTHONHASHSEED=0`.
- `votes.verify` doit rester à 100 % de scrutins conformes.
- Ne jamais publier les conjoints, les noms de collaborateurs ni les déclarations de patrimoine des parlementaires.
- L'humour, léger, reste dans l'onglet Bizarreries (`src/pages/Bizarreries.svelte`) ; le reste du site est factuel. Chaque phénomène y est qualifié (gênant, rigolo, trompeur) avec sa réserve, sans insinuation d'illégalité. Les textes suivent les chiffres : rien d'écrit en dur.

- Mesure d'audience : rien avant l'accord, et ne jamais envoyer le député, le groupe, le scrutin ou les mots cherchés (ils révèlent des opinions politiques). Toute nouvelle rubrique s'ajoute à `RUBRIQUES` dans `src/lib/audience.svelte.js` ; tout nouveau service tiers se déclare dans `src/pages/Confidentialite.svelte`.

## Interface

- Tout indicateur, onglet ou en-tête chiffré a une aide au survol : définition et « Pourquoi c'est utile ». Textes dans `src/lib/metrics.js` (indicateurs individuels) et `src/lib/aide.js` (le reste), affichés avec `Info` ou `Mot`. Vérifier la définition dans `pipeline/`.
- Tout classement déclare son sens dans `src/lib/classements.js`  : à deux sens (meilleurs et pires), comportement positif ou négatif (on ne montre que les plus concernés), ou neutre. Un bout où trop de députés sont à égalité n'est pas affiché. Avant de mettre un chiffre en avant, vérifier où il se situe par rapport aux autres. Pour comparer, préférer un taux à un nombre brut.

## Publication

Tout push sur `main` republie le site : travailler sur une branche.
