"""Amendements (~130 000) : sort, cosignatures, copier-coller entre groupes, sources citées par les auteurs."""

from __future__ import annotations

import re
import zipfile
import zlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from html import unescape
from itertools import pairwise

import orjson

from common import RAW, TAG, L, fold

SORTS = ["adopte", "rejete", "tombe", "retire", "nonsoutenu", "irrecevable", "autre"]
SRC = re.compile(
    r"(?:amendements?|sous-amendement|proposition|r[ée]daction|dispositif|mesure)\b[^.;]{0,45}?\b"
    r"(?:travaill[ée]+s?|r[ée]dig[ée]+s?|[ée]labor[ée]+s?|sugg[ée]r[ée]+s?|propos[ée]+s?|inspir[ée]+s?|pr[ée]par[ée]+s?|co-?[ée]crite?s?|construite?s?|issue?s? (?:d['’]une proposition|des propositions|d['’]un travail|des travaux|d['’][ée]changes|d['’]une collaboration)|port[ée]+s?|transmise?s?)"
    r"\s+(?:conjointement |directement |notamment |[ée]galement )?(?:en (?:lien|collaboration|concertation|partenariat|coop[ée]ration|coordination|dialogue)(?: [ée]troite?)? )?(?:avec|par|de|du|des)\s+"
    r"((?:le |la |les |l['’]|des |du |de la |de l['’])?[^.;:()«»]{3,110})",
    re.I,
)
# Ce qui n'est pas une source extérieure
INTERNE = re.compile(
    r"groupe|commission|rapporteu|gouvernement|deput|senat|collegue|ministre|assemblee|parlement|cet article|cet amendement|article|alinea|projet de loi|proposition de loi|present|conseil d etat|cour des comptes|texte|\bloi\b|notre|nos |mes |mon |ma |elle|\bil\b|auteur|meme|disposition|directive|dispositif|legislateur|conseil constitutionnel|signataire|coherence|supprimer|maniere|facon"
)
ORGA = re.compile(
    r"[A-ZÉÈÀ]{3,}|(?i:association|f[ée]d[ée]ration|syndicat|union|conf[ée]d[ée]ration|collectif|ordre|fondation|r[ée]seau|ligue|ONG|chambre|alliance|institut|f[ée]d[ée]|conseil national|coordination|mouvement|soci[ée]t[ée]|France [A-ZÉ]|Secours|Greenpeace|Oxfam|Familles|D[ée]partements|R[ée]gions|Unicef|m[ée]decins)"
)
GEN = {
    "ESS",
    "IAE",
    "DAB",
    "CSG",
    "CPF",
    "DOM",
    "UE",
    "SMIC",
    "AME",
    "AAH",
    "BTP",
    "RN",
    "LFI",
    "NFP",
    "EPR",
    "LIOT",
    "GDR",
    "UDR",
    "SOC",
    "PLF",
    "PLFSS",
    "PPL",
    "CMP",
    "TVA",
    "RSA",
    "PME",
    "TPE",
    "ESSMS",
    "EHPAD",
    "CNAM",
    "ETI",
    "AN",
    "APL",
    "ZFE",
    "ARS",
    "ONG",
    "ENR",
    "HLM",
}


def nstr(x):
    return x if isinstance(x, str) else None


def _work(a):
    k, n = a
    out = []
    with zipfile.ZipFile(RAW / "amendements.zip") as z:
        names = [x for x in z.namelist() if x.endswith(".json")][k::n]
        for name in names:
            x = orjson.loads(z.read(name))["amendement"]
            p = name.split("/")
            dos = p[1] if len(p) > 3 else None
            sg = x["signataires"]
            au = sg.get("auteur") or {}
            cv = x["cycleDeVie"]
            et = cv.get("etatDesTraitements") or {}
            s = nstr(cv.get("sort"))
            etat = (et.get("etat") or {}).get("libelle") or ""
            ss = (et.get("sousEtat") or {}).get("libelle") if isinstance(et.get("sousEtat"), dict) else None
            if s in ("Adopté", "Rejeté", "Tombé", "Retiré", "Non soutenu"):
                sort = SORTS[("Adopté", "Rejeté", "Tombé", "Retiré", "Non soutenu").index(s)]
            elif etat.startswith("Irrecevable"):
                sort = "irrecevable"
            elif etat == "Retiré":
                sort = "retire"
            else:
                sort = "autre"
            co = (
                L((sg.get("cosignataires") or {}).get("acteurRef")) if isinstance(sg.get("cosignataires"), dict) else []
            )
            corps = x["corps"].get("contenuAuteur")
            exp = nstr((corps or {}).get("exposeSommaire")) if isinstance(corps, dict) else None
            exp = re.sub(r"\s+", " ", unescape(TAG.sub(" ", exp or ""))).strip()
            src = None
            m = SRC.search(exp)
            if m:
                q = re.split(
                    r",| et (?=de|vise|propose|a pour)| qui | vise| afin| pour (?=\w+er\b)| dans | lors | propose| permet| a pour| reprend| en vue",
                    m.group(1),
                )[0].strip(" –-'’\"")
                if 3 < len(q) < 100 and ORGA.search(q) and not INTERNE.search(fold(q)):
                    src = q
            w = re.findall(r"[a-z0-9]+", fold(exp[:2500]))
            sk = (
                sorted({zlib.crc32(" ".join(w[i : i + 6]).encode()) for i in range(len(w) - 5)})[:32]
                if len(w) > 45
                else None
            )
            out.append(
                (
                    x["uid"],
                    dos,
                    "PO838901" in x["uid"],
                    x["identification"]["numeroLong"],
                    au.get("typeAuteur"),
                    nstr(au.get("acteurRef")),
                    [c for c in co if isinstance(c, str)],
                    nstr(cv.get("dateDepot")),
                    (nstr(cv.get("dateSort")) or "")[:10],
                    sort,
                    ss if sort == "irrecevable" else None,
                    src,
                    exp[:260],
                    sk,
                )
            )
    return out


def load():
    n = 8
    rows = []
    with ProcessPoolExecutor(4) as ex:
        for part in ex.map(_work, [(k, n) for k in range(n)]):
            rows += part
    return rows


ALIAS = [
    (k, re.compile(r))
    for k, r in [
        ("FNSEA", r"\bfnsea\b|\bfdsea\b|syndicats d exploitants agricoles"),
        ("Jeunes Agriculteurs", r"jeunes agriculteurs"),
        ("Confédération paysanne", r"confederation paysanne"),
        ("Coordination rurale", r"coordination rurale"),
        ("Chambres d'agriculture", r"chambres? d agriculture"),
        ("FNAB (agriculture biologique)", r"\bfnab\b|federation nationale d agriculture biologique"),
        ("Union sociale pour l'habitat", r"\bush\b|union sociale pour l habitat"),
        ("Fondation pour le logement (ex-Abbé Pierre)", r"abbe pierre|fondation pour le logement"),
        ("Association des maires de France", r"\bamf\b|association des maires de france"),
        ("Association des maires ruraux", r"\bamrf\b|maires ruraux"),
        ("Départements de France", r"departements de france"),
        ("Régions de France", r"regions de france"),
        ("Intercommunalités de France", r"intercommunalites de france"),
        ("France urbaine", r"france urbaine"),
        ("France nature environnement", r"\bfne\b|france nature environnement"),
        ("Conseil national des barreaux", r"\bcnb\b|conseil national des barreaux"),
        ("Ordre des experts-comptables", r"experts comptables"),
        ("Ordre des médecins", r"\bcnom\b|ordre (?:national )?des medecins"),
        ("Fédération hospitalière de France", r"\bfhf\b|federation hospitaliere"),
        ("ADMD (droit de mourir dans la dignité)", r"\badmd\b|droit de mourir"),
        ("Medef", r"\bmedef\b"),
        ("CPME", r"\bcpme\b"),
        ("U2P", r"\bu2p\b"),
        ("CFDT", r"\bcfdt\b"),
        ("CGT", r"\bcgt\b"),
        ("Greenpeace", r"greenpeace"),
        ("Oxfam", r"oxfam"),
        ("Unicef", r"\bunicef\b"),
        ("APF France handicap", r"\bapf\b"),
        ("ATD Quart Monde", r"\batd\b"),
        ("France assos santé", r"france assos sante"),
        ("Fédération des acteurs de la solidarité", r"acteurs de la solidarite"),
        ("FEDOM (entreprises d'outre-mer)", r"\bfedom\b|entreprises des outre mer"),
        ("Collectif handicaps", r"collectif handicaps?"),
        ("UDES (employeurs de l'économie sociale)", r"\budes\b|employeurs de l economie sociale"),
        ("Fédération des entreprises d'insertion", r"entreprises d insertion"),
        ("France universités", r"france universites"),
        ("CCI France", r"\bccis?\b|chambres? de commerce"),
        ("Canopée", r"\bcanopee\b"),
        ("Addictions France", r"addictions france"),
        ("Mouvement associatif", r"mouvement associatif"),
        ("Mouvement impact France", r"impact france"),
        ("Fédération bancaire française", r"\bfbf\b|federation bancaire"),
        ("France assureurs", r"france assureurs"),
        ("Fédération française du bâtiment", r"\bffb\b|federation francaise du batiment"),
        ("Capeb", r"\bcapeb\b"),
        ("Uniopss", r"\buniopss\b"),
        ("UFC-Que choisir", r"que choisir"),
        ("Ligue contre le cancer", r"ligue contre le cancer"),
    ]
]


def canon(src: str) -> str | None:
    """Un seul nom par organisation : alias connus, sigle seul, sinon le nom sans article."""
    f = fold(src)
    for k, rx in ALIAS:
        if rx.search(f):
            return k
    s = re.sub(r"^(le |la |les |l['’]|des |du |de la |de l['’]|de )+", "", src, flags=re.I).strip()
    if (
        (re.match(r"\w+(er|ir)\b", s) and not s[0].isupper())
        or re.match(r"(Proc[ée]der|R[ée]tablir|Supprimer|Compl[ée]ter|Taxe|Taux|Cr[ée]dit|Article)", s)
        or len(s) < 3
        or s.upper() in GEN
    ):
        return None
    return s[0].upper() + s[1:]


def copies(rows, seuil=0.6):
    """Exposés quasi identiques signés par des auteurs différents (Jaccard estimé sur 32 empreintes)."""
    S = {i: r[13] for i, r in enumerate(rows) if r[13] and r[5]}
    idx = defaultdict(list)
    for i, sk in S.items():
        for h in sk[:8]:
            idx[h].append(i)
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for ks in idx.values():
        if not 1 < len(ks) < 600:
            continue
        for a, b in pairwise(ks):
            for x, y in ((a, b), (ks[0], b)):
                if x != y and find(x) != find(y):
                    u = sorted(set(S[x]) | set(S[y]))[:32]
                    if len(set(u) & set(S[x]) & set(S[y])) / len(u) >= seuil:
                        parent[find(y)] = find(x)
    g = defaultdict(list)
    for x in list(parent):
        g[find(x)].append(x)
    return [v for v in g.values() if len(v) > 1 and len({rows[i][5] for i in v}) > 1]
