"""Utilitaires partagés : lecture des archives, normalisation, écriture JSON."""

from __future__ import annotations

import re
import unicodedata
import zipfile
from datetime import date
from functools import lru_cache
from html import unescape
from pathlib import Path

import orjson

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / ".cache" / "raw"
OUT = ROOT / "public" / "data"
LEG = "17"

# Ordre gauche → droite tel qu'assis dans l'hémicycle ; couleurs officielles de l'open data,
# assombries quand elles étaient illisibles sur fond blanc.
GROUPES = [
    ("GDR", "Gauche démocrate et républicaine", "#8C1127"),
    ("LFI", "La France insoumise – NFP", "#D7263D"),
    ("ECO", "Écologiste et social", "#4C9A52"),
    ("SOC", "Socialistes et apparentés", "#E87BA0"),
    ("LIOT", "Libertés, indépendants, outre-mer et territoires", "#D6B100"),
    ("DEM", "Les Démocrates", "#EE7F22"),
    ("EPR", "Ensemble pour la République", "#7B4591"),
    ("HOR", "Horizons & indépendants", "#3FA9D6"),
    ("DR", "Droite républicaine", "#4F7FC4"),
    ("UDR", "Union des droites pour la République", "#2B5C9E"),
    ("RN", "Rassemblement national", "#1E2352"),
    ("NI", "Non inscrits", "#8D949A"),
]
GCODE = {g[0]: i for i, g in enumerate(GROUPES)}
ABREV = {"LFI-NFP": "LFI", "ECOS": "ECO", "AD": "UDR", "DEM": "DEM"}


def gcode(abrev: str | None) -> str:
    a = (abrev or "NI").upper()
    a = ABREV.get(a, a)
    return a if a in GCODE else "NI"


def L(x):
    """Le JSON de l'AN écrit un objet seul au lieu d'une liste d'un élément."""
    return [] if x is None else x if isinstance(x, list) else [x]


def nil(x):
    return None if isinstance(x, dict) else x


def read_zip(name: str, pattern: str = r"\.json$"):
    rx = re.compile(pattern)
    with zipfile.ZipFile(RAW / name) as z:
        for n in z.namelist():
            if rx.search(n):
                yield n, z.read(n)


def read_json(name: str, pattern: str = r"\.json$"):
    for _, b in read_zip(name, pattern):
        yield orjson.loads(b)


def d(s: str | None) -> str | None:
    return s[:10] if isinstance(s, str) and len(s) >= 10 else None


@lru_cache(300_000)
def fold(s: str) -> str:
    """minuscules, sans accents ni apostrophes : la clé de toutes les comparaisons de texte"""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[-'’]", " ", s)).strip()


TAG = re.compile(r"<[^>]+>")


def text(html: str | None) -> str:
    return re.sub(r"\s+", " ", unescape(TAG.sub(" ", html or ""))).strip()


def write(path: str, obj) -> None:
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(orjson.dumps(obj, option=orjson.OPT_SERIALIZE_NUMPY))


def pct(a: float, b: float, nd: int = 1) -> float | None:
    return round(100 * a / b, nd) if b else None


def age(born: str, on: date) -> int:
    y, m, dd = map(int, born[:10].split("-"))
    return on.year - y - ((on.month, on.day) < (m, dd))


_THEMES = [
    (
        "Budget & impôts",
        r"finances|fin de gestion|budget|fiscal|impot|taxe|tva|comptes publics|reglement du budget|fraude|heritage|patrimoine des",
    ),
    (
        "Santé & social",
        r"securite sociale|sante|soin|medic|hopita|aide a mourir|palliatif|maladie|handicap|retraite|autonomie|cancer|sage|infirm|pharma|vieill|social|pathologi|malade|substances perfluo",
    ),
    ("Agriculture", r"agricol|agricult|elevage|viti|alimenta|pesticide|foret|forest|peche|loup|eleveur|semence"),
    (
        "Écologie & énergie",
        r"energ|climat|environnement|ecolog|nucleaire|eau\b|biodivers|pollu|pfas|plastique|dechet|eolien|renouvelable|artificialisation|zfe|carbone|animal|animaux|chien|chat|montagne|frelon|faibles emissions|perfluoro",
    ),
    (
        "Sécurité & justice",
        r"securite|justice|penal|police|gendarm|narco|crimin|delinqu|prison|terror|violence|viol\b|mineurs|incendie|ordre public|detention|magistrat|tranquillite|rave|avoirs saisis|expert judiciaire|victime|plainte|mariages simules|devoir conjugal",
    ),
    ("Immigration", r"immigr|etranger|asile|nationalite|droit du sol|retention|sejour|algerien|frontiere"),
    ("Logement", r"logement|habitat|loyer|locat|urbanisme|immobili|copropriete|squat|construction"),
    (
        "Travail & économie",
        r"travail|emploi|salaire|chomage|entreprise|econom|commerce|industri|simplification|consomm|banque|artisan|acierie|nationalis|concurrence|bancaire|apprenti|titre restaurant|contrat de professionnalisation|epargne|debits de boissons|ascenceur",
    ),
    (
        "Éducation & culture",
        r"education|ecole|scolaire|enseign|universit|etudiant|culture|audiovisuel|presse|patrimoine|sport|jeux olympiques|langue|recherche|enfan|jeunesse|parcoursup|reseaux sociaux|cinema",
    ),
    (
        "International & défense",
        r"militaire|defense|accord|convention|traite|ukraine|europe|international|armee|mercosur|gaza|israel|palestin|outre mer|protocole",
    ),
    (
        "Outre-mer & territoires",
        r"mayotte|outre|caledonie|corse|collectivite|commune|maire|municip|territoire|elu local|reunion|martinique|guadeloupe|guyane|departement|region",
    ),
    (
        "Institutions & société",
        r"constitution|election|electoral|motion|censure|referendum|assemblee|laicite|discrimin|egalite|vote|scrutin|parlement|voile|association|code noir|indivision|etat civil",
    ),
]
THEMES = [(n, re.compile(r)) for n, r in _THEMES]
# Certains thèmes doivent primer sur les mots génériques (« sécurité sociale » n'est pas « sécurité »).
PRIOR = [
    (
        "Santé & social",
        re.compile(
            r"securite sociale|aide a mourir|palliatif|fin de vie|audioprothes|patient|mortalite infantile|homosexu"
        ),
    ),
    ("Outre-mer & territoires", re.compile(r"mayotte|caledonie|vie chere|octroi de mer|chlordecone")),
    ("Agriculture", re.compile(r"agricol|agricult")),
    ("International & défense", re.compile(r"programmation militaire")),
    ("Institutions & société", re.compile(r"motion de censure|declaration de politique")),
]


def theme(title: str) -> str:
    t = fold(title)
    for n, rx in PRIOR:
        if rx.search(t):
            return n
    best, score = "Autres", 0
    for n, rx in THEMES:
        s = len(rx.findall(t))
        if s > score:
            best, score = n, s
    return best
