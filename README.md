# Hémicycle

Explorer l'activité de l'Assemblée nationale (17e législature) en deux tons : **sérieux** et **roast**. Les chiffres sont les mêmes, seul le texte change.

Votes, présence, commissions, amendements, questions, comptes rendus de séance, liens entre députés, déclarations d'intérêts HATVP (députés et sénateurs) et projections.

## Lancer

Il faut Python 3.13 et Node 22.

```bash
pip install -r requirements.txt && npm install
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
| `src/` | site Svelte ; les deux voix sont dans `src/lib/metrics.js` et dans chaque page |

## Mise à jour chaque nuit

`.github/workflows/nuit.yml` télécharge, recalcule et publie sur GitHub Pages. À activer dans *Settings > Pages > Source : GitHub Actions*. Pages sur un dépôt privé demande une offre GitHub payante.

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
