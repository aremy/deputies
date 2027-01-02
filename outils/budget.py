# /// script
# requires-python = ">=3.13"
# dependencies = ["openpyxl>=3.1"]
# ///
"""Fabrique public/budget/*.json, les comptes publics de la rubrique Budget.

Les données sont annuelles : à relancer à la main après chaque publication, puis à committer.

    uv run outils/budget.py

Sources : Eurostat (comptes des administrations par fonction, recettes, dette, PIB), Insee (liste des impôts,
tableau 3.217), ministère de l'Économie (crédits et niches fiscales par programme, situation budgétaire de l'État).
"""

import csv
import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import openpyxl

SORTIE = Path("public/budget")
AN = 2024  # dernière année dont les dépenses sont ventilées par fonction
ANNEES = list(range(1995, 2026))
CAISSES = {"etat": "S1311", "coll": "S1313", "secu": "S1314"}
PAYS = ["EU27_2020", "FR", "DE", "IT", "ES", "NL", "BE", "SE", "DK", "FI", "AT", "PL", "PT"]
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
MINEFI = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
INSEE_IMPOTS = "https://www.insee.fr/fr/statistiques/fichier/8988845/t_3217_fr.xlsx"
SITUATION = (
    "https://tabular-api.data.gouv.fr/api/resources/6e27f5b5-f78f-4d78-be9f-3e245ff4f16d/data/csv/"  # lois et exécution
)

# Fonctions : (nom court, explication). Les noms officiels (nomenclature COFOG) sont souvent obscurs.
FONCTIONS: dict[str, tuple[str, str]] = {
    "GF10": ("Retraites et protection sociale", "Pensions, allocations et aides versées aux ménages, hors soins."),
    "GF07": ("Santé", "Remboursements de soins, hôpitaux publics, prévention et recherche médicale."),
    "GF01": (
        "Administration et dette",
        "Intérêts de la dette, impôts et finances, Parlement, diplomatie, recherche fondamentale, contribution à l'Union européenne.",
    ),
    "GF04": (
        "Économie et transports",
        "Transports, aides aux entreprises et à l'emploi, énergie, agriculture, recherche appliquée.",
    ),
    "GF09": ("Éducation", "De la maternelle à l'université, cantines et transport scolaire compris."),
    "GF02": ("Défense", "Armées, équipements militaires et aide militaire à l'étranger."),
    "GF03": ("Police, justice, pompiers", "Police et gendarmerie, tribunaux, prisons, secours."),
    "GF08": ("Culture, sport et loisirs", "Équipements sportifs, culture, audiovisuel public."),
    "GF06": (
        "Logement et urbanisme",
        "Aménagement, logement social, eau potable, éclairage public. Les aides au logement des ménages sont en protection sociale.",
    ),
    "GF05": ("Environnement", "Déchets, eaux usées, lutte contre la pollution, biodiversité."),
    "GF0101": (
        "Parlement, impôts et diplomatie",
        "Assemblées, gouvernement, administration fiscale, affaires étrangères et contribution au budget européen.",
    ),
    "GF0102": ("Aide aux pays étrangers", "Aide publique au développement et soutien économique."),
    "GF0103": (
        "Services généraux",
        "Gestion du personnel, des bâtiments et de l'informatique, surtout dans les collectivités.",
    ),
    "GF0104": ("Recherche fondamentale", "CNRS, universités et autres organismes, sans application immédiate visée."),
    "GF0105": ("Recherche sur l'administration", ""),
    "GF0106": ("Autres services généraux", ""),
    "GF0107": (
        "Intérêts de la dette",
        "Intérêts versés aux prêteurs. Le remboursement du capital n'est pas une dépense en comptabilité nationale.",
    ),
    "GF0108": ("Transferts entre administrations", ""),
    "GF0201": ("Armées", "Personnel, équipement et opérations."),
    "GF0202": ("Défense civile", ""),
    "GF0203": ("Aide militaire à l'étranger", ""),
    "GF0204": ("Recherche militaire", ""),
    "GF0205": ("Autres dépenses de défense", ""),
    "GF0301": ("Police et gendarmerie", "Polices municipales comprises."),
    "GF0302": ("Pompiers et secours", ""),
    "GF0303": ("Tribunaux", "Justice judiciaire et administrative, aide juridictionnelle."),
    "GF0304": ("Prisons", ""),
    "GF0305": ("Recherche sur la sécurité", ""),
    "GF0306": ("Autres dépenses de sécurité", ""),
    "GF0401": (
        "Aides à l'économie et à l'emploi",
        "Soutien général aux entreprises, politiques de l'emploi, administration économique.",
    ),
    "GF0402": ("Agriculture, forêt et pêche", "Hors aides versées directement par l'Union européenne."),
    "GF0403": ("Énergie", "Soutien aux énergies renouvelables, boucliers tarifaires."),
    "GF0404": ("Industrie, mines et construction", ""),
    "GF0405": ("Transports", "Routes, trains, métros, bus et ports."),
    "GF0406": ("Télécommunications", "Déploiement de la fibre, par exemple."),
    "GF0407": ("Commerce et tourisme", "Commerce, hôtellerie, tourisme et projets à objectifs multiples."),
    "GF0408": ("Recherche appliquée à l'économie", "Crédit d'impôt recherche compris."),
    "GF0409": ("Autres affaires économiques", ""),
    "GF0501": ("Déchets", "Collecte, tri et traitement."),
    "GF0502": ("Eaux usées", "Égouts et stations d'épuration."),
    "GF0503": ("Lutte contre la pollution", "Air, sols, bruit et climat."),
    "GF0504": ("Biodiversité et paysages", ""),
    "GF0505": ("Recherche sur l'environnement", ""),
    "GF0506": ("Autres dépenses d'environnement", ""),
    "GF0601": ("Logement", "Construction et rénovation. Les APL sont en protection sociale."),
    "GF0602": ("Aménagement et urbanisme", "Équipements et aménagements des villes et des territoires."),
    "GF0603": ("Eau potable", ""),
    "GF0604": ("Éclairage public", ""),
    "GF0605": ("Recherche sur le logement", ""),
    "GF0606": ("Autres dépenses de logement", ""),
    "GF0701": ("Médicaments et matériel", "Remboursements en pharmacie, lunettes, prothèses, appareils."),
    "GF0702": ("Médecine de ville", "Médecins, dentistes, infirmiers, analyses et transports sanitaires."),
    "GF0703": (
        "Hôpitaux",
        "Hôpitaux publics, personnel compris. Les soins remboursés en clinique privée sont classés ailleurs.",
    ),
    "GF0704": ("Prévention et santé publique", ""),
    "GF0705": ("Recherche médicale", ""),
    "GF0706": ("Autres dépenses de santé", ""),
    "GF0801": ("Sport et loisirs", "Stades, piscines, parcs, clubs."),
    "GF0802": ("Culture", "Musées, bibliothèques, théâtres, patrimoine."),
    "GF0803": ("Audiovisuel et édition", ""),
    "GF0804": ("Cultes et vie associative", ""),
    "GF0805": ("Recherche sur la culture", ""),
    "GF0806": ("Autres dépenses culturelles", ""),
    "GF0901": ("Maternelle et primaire", ""),
    "GF0902": ("Collège et lycée", ""),
    "GF0903": ("Formations après le bac, hors supérieur", ""),
    "GF0904": (
        "Université et grandes écoles",
        "La recherche universitaire est classée à part, en recherche fondamentale.",
    ),
    "GF0905": ("Formation continue et divers", "Enseignement qui ne relève pas d'un niveau précis."),
    "GF0906": ("Cantines, transport, internats", "Services annexes à l'enseignement."),
    "GF0907": ("Recherche sur l'éducation", ""),
    "GF0908": ("Autres dépenses d'éducation", ""),
    "GF1001": ("Maladie et handicap", "Indemnités journalières, invalidité, allocation aux adultes handicapés."),
    "GF1002": (
        "Retraites et dépendance",
        "Pensions de tous les régimes, complémentaires comprises, et aide aux personnes âgées.",
    ),
    "GF1003": ("Pensions de réversion", "Versées au conjoint survivant."),
    "GF1004": ("Famille et enfance", "Allocations familiales, crèches, aide sociale à l'enfance."),
    "GF1005": ("Chômage", "Allocations et accompagnement."),
    "GF1006": ("Aides au logement", "APL et aides voisines."),
    "GF1007": ("Pauvreté et exclusion", "RSA, prime d'activité, hébergement d'urgence."),
    "GF1008": ("Recherche sur la protection sociale", ""),
    "GF1009": ("Autres dépenses sociales", ""),
}
# Nature de la dépense : postes comptables regroupés.
NATURES: list[tuple[str, list[str]]] = [
    ("Prestations versées aux ménages", ["D62"]),
    ("Soins et services remboursés", ["D632"]),
    ("Salaires et cotisations des agents", ["D1"]),
    ("Achats et fonctionnement", ["P2"]),
    ("Investissement", ["OP5ANP"]),
    ("Subventions aux entreprises", ["D3"]),
    ("Intérêts", ["D4"]),
    ("Transferts (associations, UE, étranger…)", ["D7", "D9"]),
    ("Impôts payés par l'administration", ["D29_D5_D8"]),
]

Feuille = tuple[str, str]  # (libellé affiché, début du libellé de l'Insee ou code Eurostat préfixé par « = »)
# Recettes : clé, nom, explication, postes Eurostat (signe, source, code), détail.
RECETTES: list[tuple[str, str, str, list[tuple[int, str, str]], list[Feuille]]] = [
    ("cotis", "Cotisations sociales", "Prélevées sur les salaires et les revenus des indépendants. Elles financent surtout les retraites, la santé et le chômage.",
     [(1, "tax", "D61")],
     [("Part des employeurs", "=D611"), ("Part des salariés", "=D613CE"), ("Indépendants", "=D613CS"), ("Retraités et inactifs", "=D613CN"), ("Cotisations volontaires", "=D613V"), ("Retraites des fonctionnaires, part de l'employeur public", "=D612")]),
    ("tva", "TVA", "Payée par les consommateurs. L'État en reverse une partie à la Sécurité sociale et aux collectivités.", [(1, "tax", "D211")], []),
    ("csg", "CSG et CRDS", "Prélevées sur presque tous les revenus, retraites et placements compris, au profit de la protection sociale.", [], [("CSG", "Contribution sociale généralisée"), ("CRDS", "Contribution au remboursement de la dette sociale")]),
    ("ir", "Impôt sur le revenu", "Impôt progressif et autres prélèvements sur les revenus des personnes, hors CSG et CRDS. Les crédits d'impôt sont comptés à part, en dépenses.", [(1, "tax", "D51A")],
     [("Impôt sur le revenu, avant crédits d'impôt", "Impôt sur le revenu des personnes physiques"), ("Prélèvement de solidarité", "Prélèvement de solidarité"), ("Prélèvements sur les revenus de placements", "Prélèvements sur les revenus de capitaux"), ("Contribution sur les hauts revenus", "Contribution différentielle")]),
    ("is", "Impôt sur les sociétés", "Prélevé sur les bénéfices des entreprises. Les crédits d'impôt sont comptés à part, en dépenses.", [(1, "tax", "D51B"), (1, "tax", "D51E")],
     [("Impôt sur les sociétés, avant crédits d'impôt", "Impôt sur les sociétés (IS)"), ("Remises des laboratoires pharmaceutiques", "Remises pharmaceutiques"), ("Contribution sociale sur les bénéfices", "Contribution sociale sur les bénéfices"), ("Contribution des grandes entreprises", "Contribution exceptionnelle sur les bénéfices")]),
    ("accise", "Énergie, tabac et alcool", "Taxes comprises dans le prix des carburants, de l'électricité, du gaz, du tabac et de l'alcool.", [(1, "tax", "D214A")],
     [("Carburants et produits pétroliers", "Accises sur les produits énergétiques"), ("Électricité", "Accises sur l'électricité"), ("Gaz naturel", "Accises sur le gaz"), ("Autres taxes sur l'énergie", "Autres taxes sur l'énergie"), ("Tabac", "Accises sur les tabacs"), ("Alcools et boissons", "Accises sur les alcools")]),
    ("foncier", "Taxe foncière et impôts de production", "Payés par les propriétaires et les entreprises, quel que soit leur bénéfice.", [(1, "tax", "D29"), (-1, "tax", "D29C")],
     [("Taxe foncière des ménages", "dont taxe foncière payée par les ménages"), ("Taxe foncière des entreprises et autres", "dont taxe foncière hors ménages"), ("Cotisation foncière des entreprises", "Cotisation foncière"), ("Cotisation sur la valeur ajoutée (CVAE)", "Cotisation sur la valeur ajoutée"), ("Taxe professionnelle (supprimée en 2010)", "Taxe professionnelle"), ("Contribution sociale de solidarité des sociétés", "Contribution sociale de solidarité"), ("Entreprises de réseaux (IFER)", "Impositions forfaitaires"), ("Quotas carbone", "Quotas carbone"), ("Surfaces commerciales", "Taxe sur les surfaces"), ("Véhicules des entreprises", "Taxes sur véhicules des entreprises"), ("Chambres consulaires", "Taxes pour organismes consulaires"), ("Bureaux", "Taxes sur les bureaux"), ("Prévention des inondations (GEMAPI)", "Taxe GEMAPI"), ("Autres taxes foncières locales", "Autres taxes adossées"), ("Producteurs d'électricité", "Contributions des producteurs")]),
    ("salaires", "Taxes sur les salaires", "Payées par les employeurs en plus des cotisations, pour la formation, les transports ou le logement.", [(1, "tax", "D29C")],
     [("Taxe sur les salaires", "Taxe sur les salaires"), ("Versement mobilité (transports)", "Versement mobilité"), ("Formation et apprentissage", "Contributions pour la formation"), ("Forfait social", "Forfait social"), ("Aide au logement (FNAL)", "Contribution au fonds national d'aide"), ("Autonomie (CNSA)", "Contribution de solidarité pour l'autonomie"), ("Effort de construction", "Participation des employeurs"), ("Garantie des salaires (AGS)", "Cotisations au régime de garantie"), ("Stock-options", "Contribution patronale sur stock")]),
    ("patri", "Successions, donations et patrimoine", "Impôts sur la transmission et la détention de patrimoine, et reste de taxe d'habitation.", [(1, "tax", "D91"), (1, "tax", "D59")],
     [("Successions", "dont sur successions"), ("Donations", "dont sur donations"), ("Impôt sur la fortune immobilière (ex-ISF)", "Impôt sur la fortune"), ("Taxe d'habitation", "Taxe d'habitation"), ("Redevance télé (supprimée en 2022)", "Contribution à l'audiovisuel"), ("Vignette automobile", "Taxe sur les véhicules (vignette")]),
    ("taxes", "Autres taxes", "Achats immobiliers, assurances, jeux, immatriculations, séjours, etc.", [(1, "tax", "D21"), (-1, "tax", "D211"), (-1, "tax", "D214A")],
     [("Achats immobiliers et enregistrement", "Droits d'enregistrement"), ("Assurances", "Taxe sur les conventions d'assurances"), ("Complémentaires santé", "Taxe de solidarité additionnelle"), ("Autres contrats d'assurance", "Autres taxes sur contrats"), ("Jeux et paris", "Prélèvements sur les jeux"), ("Agences de l'eau", "Redevances des agences"), ("Cartes grises", "Taxe sur les certificats"), ("Malus automobile", "Taxe additionnelle sur véhicules"), ("Transactions financières", "Taxe sur les transactions financières"), ("Transports", "Taxes sur services de transport"), ("Logement et construction", "Taxes sur services de logement"), ("Octroi de mer", "Octroi de mer"), ("Taxe de séjour", "Taxe de séjour"), ("Activités polluantes", "Taxe générale sur les activités"), ("Numérique et télécoms", "Taxes sur services numériques"), ("Médicaments", "Taxes sur ventes de produits pharma"), ("Spectacles", "Taxes sur spectacles")]),
    ("ventes", "Ventes et services payants", "Ce que paient les usagers (hôpital, cantines, crèches, eau, musées…) et la production que les administrations réalisent pour elles-mêmes.", [(1, "main", "P11"), (1, "main", "P12"), (1, "main", "P131")],
     [("Ventes de biens et services", "=P11"), ("Participation des usagers", "=P131"), ("Production pour usage propre (écriture comptable)", "=P12")]),
    ("autres", "Autres recettes", "Dividendes, loyers, intérêts, fonds européens, amendes et transferts divers.", [(1, "main", "D4REC"), (1, "main", "D39REC"), (1, "main", "D7REC"), (1, "main", "D9REC"), (-1, "main", "D91REC")],
     [("Dividendes et revenus de placements", "=D4REC"), ("Transferts courants (amendes, UE, divers)", "=D7REC"), ("Aides à l'investissement, surtout européennes", "=D92REC"), ("Subventions reçues", "=D39REC"), ("Autres transferts, moins les impôts non recouvrés", "=D99REC")]),
]  # fmt: skip
# Opérations par lesquelles une administration en finance une autre.
INTERNES = ("D4", "D7", "D9")


def lire(url: str) -> bytes:
    """Télécharge une adresse officielle."""
    if not url.startswith("https://"):
        raise ValueError(url)
    demande = urllib.request.Request(url, headers={"User-Agent": "hemicycle-budget"})  # noqa: S310 - https vérifié au-dessus
    with urllib.request.urlopen(demande, timeout=120) as r:  # noqa: S310 - idem
        return r.read()


class Cube:
    """Jeu Eurostat (JSON-stat) : valeur d'une case à partir de ses coordonnées."""

    def __init__(self, nom: str, **filtres: str | list[str]) -> None:
        self.d: dict[str, Any] = json.loads(lire(EUROSTAT + nom + "?" + urllib.parse.urlencode(filtres, doseq=True)))
        self.rang = {k: self.d["dimension"][k]["category"]["index"] for k in self.d["id"]}

    def __call__(self, **k: str | int) -> float | None:
        n = 0
        for dim, taille in zip(self.d["id"], self.d["size"], strict=True):
            r = self.rang[dim].get(str(k[dim])) if dim in k else 0
            if r is None:
                return None
            n = n * taille + r
        return self.d["value"].get(str(n))


def arrondi(x: float | None, n: int = 3) -> float | None:
    return None if x is None else round(x, n)


def impots() -> dict[str, list[float | None]]:
    """Tableau 3.217 de l'Insee : libellé → série en Md€, alignée sur ANNEES."""
    f = openpyxl.load_workbook(io.BytesIO(lire(INSEE_IMPOTS)), data_only=True).active
    if f is None:
        raise ValueError("tableau 3.217 vide")
    lignes = list(f.iter_rows(values_only=True))
    entete = next(r for r in lignes if str(AN) in [str(x)[:4] for x in r])
    col = {str(x)[:4]: i for i, x in enumerate(entete)}
    nombre = lambda x: float(x) if isinstance(x, int | float) else None  # noqa: E731 - « N.D. » et vides
    return {str(r[1]).strip(): [nombre(r[col[str(a)]]) for a in ANNEES] for r in lignes if r[1]}


def recettes(tax: Cube, princ: Cube) -> list[dict[str, Any]]:
    """Arbre des recettes : total, série, répartition par caisse et détail."""
    table = impots()

    def insee(debut: str) -> list[float | None]:
        trouve = [v for k, v in table.items() if k.startswith(debut)]
        if len(trouve) != 1:
            raise ValueError(f"impôt introuvable ou ambigu : {debut}")
        return trouve[0]

    def eurostat(source: str, code: str, an: int, secteur: str = "S13") -> float:
        return ((tax if source == "tax" else princ)(sector=secteur, na_item=code, time=an) or 0) / 1e3

    csg = [sum(x or 0 for x in paire) for paire in zip(insee("Contribution sociale généralisée"), insee("Contribution au remboursement de la dette sociale"), strict=True)]  # fmt: skip
    arbre = []
    for cle, nom, aide, postes, detail in RECETTES:
        serie = [sum(s * eurostat(src, c, a) for s, src, c in postes) for a in ANNEES]
        caisses = {k: sum(s * eurostat(src, c, AN, sec) for s, src, c in postes) for k, sec in CAISSES.items()}
        if cle == "csg":
            serie, caisses = csg, {"etat": 0.0, "coll": 0.0, "secu": csg[ANNEES.index(AN)]}
        elif cle == "ir":  # Eurostat réunit impôt sur le revenu, CSG et CRDS : on retire ces deux dernières
            serie = [x - y for x, y in zip(serie, csg, strict=True)]
            caisses["secu"] -= csg[ANNEES.index(AN)]
        elif cle == "autres":  # hors versements reçus d'une autre administration
            for k, sec in CAISSES.items():
                caisses[k] -= sum(
                    eurostat("main", f"{o}PAY_{sec}", AN, autre)
                    for o in INTERNES
                    for autre in CAISSES.values()
                    if autre != sec
                )
        enfants = []
        for libelle, ref in detail:
            s = (
                [eurostat("tax" if cle == "cotis" else "main", ref[1:], a) for a in ANNEES]
                if ref.startswith("=")
                else insee(ref)
            )
            if any(s):
                enfants.append({"n": libelle, "s": [arrondi(x) for x in s]})
        i = ANNEES.index(AN)
        reste = serie[i] - sum(e["s"][i] or 0 for e in enfants)
        if enfants and abs(reste) > 0.05:
            r = [x - sum(e["s"][j] or 0 for e in enfants) for j, x in enumerate(serie)]
            enfants.append({"n": "Autres et écarts de classement", "s": [arrondi(x) for x in r]})
            print(f"  {cle} : reste non détaillé {reste:.2f} Md€ sur {serie[i]:.1f}")
        arbre.append(
            {
                "k": cle,
                "n": nom,
                "d": aide,
                "s": [arrondi(x) for x in serie],
                "c": {k: arrondi(v) for k, v in caisses.items()},
                "e": enfants,
            }
        )
    return arbre


def depenses(fonc: Cube, europe: Cube) -> dict[str, dict[str, Any]]:
    """Par fonction : série, caisse qui paie le public (hors versements entre administrations), nature, comparaison."""
    sortie = {}
    for code in fonc.rang["cofog99"]:
        v = lambda poste, an=AN, sec="S13", c=code: (fonc(sector=sec, cofog99=c, na_item=poste, time=an) or 0) / 1e3  # noqa: E731
        if code == "GF0108" or not (v("TE") or code == "TOTAL"):  # 01.8 : purement interne
            continue
        caisses = {
            k: v("TE", AN, sec) - sum(v(f"{o}_{a}", AN, sec) for o in INTERNES for a in CAISSES.values() if a != sec)
            for k, sec in CAISSES.items()
        }
        ecart = sum(caisses.values()) - v("TE")
        if abs(ecart) > 0.3:
            print(f"  {code} : écart entre caisses et total {ecart:.2f} Md€")
        natures = [(nom, sum(v(p) for p in postes)) for nom, postes in NATURES]
        nom, aide = FONCTIONS.get(code, ("Ensemble", ""))
        sortie[code] = {
            "n": nom,
            "d": aide,
            "s": [arrondi(v("TE", a)) if a <= AN else None for a in ANNEES],
            "c": {k: arrondi(x) for k, x in caisses.items()},
            "t": [[i, arrondi(x)] for i, (_, x) in enumerate(natures) if abs(x) >= 0.01],
            "u": [europe(geo=p, cofog99=code, time=AN) for p in PAYS],
        }
    return sortie


def etat() -> dict[str, Any]:
    """Budget de l'État : missions, programmes, actions, sous-actions ; et niches fiscales par mission."""
    texte = lire(MINEFI + "plf-2026-budget-vert/exports/csv?delimiter=%3B").decode("utf-8-sig")
    lignes = list(csv.DictReader(io.StringIO(texte), delimiter=";"))
    valeurs = ("execution_2024_cp", "lfi_2025_cp_ou_prevision_2025_si_depense_fiscale", "plf_2026_cp_ou_prevision_2026_si_depense_fiscale")  # fmt: skip
    noms = {"PSRCT": "Versements aux collectivités locales", "PSRUE": "Contribution à l'Union européenne", "T3_CAS": "Retraites des agents : double compte retiré"}  # fmt: skip
    programmes = {x["numero_programme"]: x["programme"] for x in lignes if x["numero_programme"] and x["programme"]}

    def noeud(nom: str) -> dict[str, Any]:
        return {"n": nom, "v": [0.0, 0.0, 0.0], "e": {}}

    def range_(racine: dict[str, Any], chemin: list[tuple[str, str]], v: list[float]) -> None:
        for x in range(3):
            racine["v"][x] += v[x]
        for cle, nom in chemin:
            racine = racine["e"].setdefault(cle, noeud(nom))
            for x in range(3):
                racine["v"][x] += v[x]

    credits, niches = noeud("Budget de l'État"), noeud("Niches fiscales")
    for x in lignes:
        v = [float(x[c] or 0) / 1e9 for c in valeurs]
        # Mesures de périmètre : montants fictifs ajoutés pour comparer les années, absents de l'exécution.
        if x["code_depense"].startswith("MP/MT") or not any(v):
            continue
        mission = re.sub(r" - Plan de relance$", "", x["mission"])
        mission = {"Avances à l'audiovisuel public": "Audiovisuel public"}.get(mission, mission)
        mission = noms.get(mission, mission)
        if x["type_depense"] == "Dépenses fiscales":
            libelle = re.sub(r"\s*-? part [^-]*\d+ ?%$", "", x["libelle"]).strip()
            range_(niches, [(mission, mission), (x["code_depense"], libelle)], v)
        elif x["type_depense"] == "Crédits budgétaires":
            prog, action = x["numero_programme"], x["code_action_si_credit_budgetaire"]
            fonds = "Fonds de concours (recettes versées par des tiers)"
            nom = lambda code, lib, f=fonds: f if code == "FDC/ADP" else lib  # noqa: E731
            range_(credits, [(mission, mission), (prog or mission, programmes.get(prog, mission)),
                             (action, nom(action, x["action_si_credit_budgetaire"])), (x["code_depense"], nom(x["code_depense"], x["libelle"]))], v)  # fmt: skip

    # La charge de la dette n'est pas dans ce fichier : elle vient de la situation budgétaire de l'État.
    texte = lire(SITUATION).decode("utf-8-sig")
    dette = {r["Texte législatif"]: r for r in csv.DictReader(io.StringIO(texte)) if r["Ligne d'information"].startswith("Charges de la dette")}  # fmt: skip
    v = [float(dette["Exécution"]["2024"]) / 1e9, float(dette["LFI"]["2025"]) / 1e9, 0.0]
    range_(credits, [("dette", "Intérêts de la dette de l'État")], v)

    def plat(x: dict[str, Any], cle: str = "") -> dict[str, Any]:
        """Dictionnaires → listes triées ; un niveau qui ne fait que répéter son parent disparaît."""
        enfants = [plat(e, k) for k, e in x["e"].items()]
        if len(enfants) == 1:
            enfants = enfants[0].get("e", [])
        enfants.sort(key=lambda e: -abs(e["v"][0] or e["v"][1] or e["v"][2] or 0))
        o: dict[str, Any] = {"k": cle, "n": x["n"], "v": [arrondi(a, 6) for a in x["v"]]}
        if cle == "dette":
            o["v"][2] = None
        if enfants:
            o["e"] = enfants
        return o

    return {"credits": plat(credits), "niches": plat(niches)}


def main() -> None:
    fonc = Cube("gov_10a_exp", geo="FR", unit="MIO_EUR")
    princ = Cube("gov_10a_main", geo="FR", unit="MIO_EUR")
    tax = Cube("gov_10a_taxag", geo="FR", unit="MIO_EUR")
    europe = Cube("gov_10a_exp", unit="PC_GDP", sector="S13", na_item="TE", time=str(AN), geo=PAYS)
    europe_tot = Cube("gov_10a_main", unit="PC_GDP", sector="S13", na_item=["TE", "TR", "B9"], time=str(AN), geo=PAYS)
    dette = Cube("gov_10dd_edpt1", geo="FR", unit="MIO_EUR", sector="S13", na_item="GD")
    pib = Cube("nama_10_gdp", geo="FR", unit="CP_MEUR", na_item="B1GQ")
    prix = Cube("nama_10_gdp", geo="FR", unit="PD20_EUR", na_item="B1GQ")
    pop = Cube("nama_10_pe", geo="FR", unit="THS_PER", na_item="POP_NC")

    def serie(f: Cube, **k: str) -> list[float | None]:
        return [arrondi(x / 1e3) if (x := f(time=a, **k)) is not None else None for a in ANNEES]

    dep = depenses(fonc, europe)
    rec = recettes(tax, princ)
    versements = {
        f"{a}-{b}": arrondi(sum((princ(sector=CAISSES[a], na_item=f"{o}PAY_{CAISSES[b]}", time=AN) or 0) for o in INTERNES) / 1e3)
        for a in CAISSES for b in CAISSES if a != b
    }  # fmt: skip
    comptes: dict[str, Any] = {
        "an": AN,
        "annees": ANNEES,
        "maj": max(c.d["updated"] for c in (fonc, princ, tax, pib))[:10],
        "pib": serie(pib),
        "prix": [arrondi(prix(time=a)) for a in ANNEES],
        "pop": serie(pop),  # millions d'habitants
        "dette": serie(dette),
        "dep": serie(princ, sector="S13", na_item="TE"),
        "rec": serie(princ, sector="S13", na_item="TR"),
        "caisses": {k: {"dep": arrondi((princ(sector=s, na_item="TE", time=AN) or 0) / 1e3), "rec": arrondi((princ(sector=s, na_item="TR", time=AN) or 0) / 1e3)} for k, s in CAISSES.items()},
        "versements": versements,
        "natures": [n for n, _ in NATURES],
        "pays": PAYS,
        "europe": {k: [europe_tot(geo=p, na_item=c) for p in PAYS] for k, c in (("dep", "TE"), ("rec", "TR"), ("solde", "B9"))},
        "recettes": rec,
        "depenses": dep,
    }  # fmt: skip
    # Contrôles : les détails doivent redonner les totaux officiels.
    i = ANNEES.index(AN)
    controles = {
        "recettes": (sum(r["s"][i] for r in rec), comptes["rec"][i]),
        "recettes par caisse": (sum(x for r in rec for x in r["c"].values()), comptes["rec"][i]),
        "dépenses par fonction": (sum(dep[c]["s"][i] for c in dep if len(c) == 4), dep["TOTAL"]["s"][i]),
        "dépenses par caisse": (sum(x for c in dep if len(c) == 4 for x in dep[c]["c"].values()), dep["TOTAL"]["s"][i]),
    }
    for nom, (a, b) in controles.items():
        print(f"  {nom} : {a:.1f} pour {b:.1f} Md€")
        if abs(a - b) > 1:
            raise SystemExit(f"{nom} : le détail ne redonne pas le total")
    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, d in (("comptes", comptes), ("etat", etat())):
        f = SORTIE / f"{nom}.json"
        f.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"{f} : {f.stat().st_size / 1e3:.0f} ko")


if __name__ == "__main__":
    main()
