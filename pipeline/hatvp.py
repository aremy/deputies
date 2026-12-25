"""Déclarations d'intérêts HATVP des députés et sénateurs.

On retient la déclaration la plus récente de chaque personne. Les données sur des tiers
(conjoint, noms des collaborateurs) sont volontairement écartées : seul leur nombre est gardé.
"""

from __future__ import annotations

import csv
import io
import re
from collections import Counter, defaultdict
from typing import Any

from lxml import etree

from common import RAW, fold

NP = "[Données non publiées]"
_SOCIETES = [
    ("TotalEnergies", r"\btotal ?energies?\b|^total( sa| se)?$"),
    ("LVMH", r"lvmh"),
    ("Air Liquide", r"air ?liquide"),
    ("Orange", r"^orange\b|france telecom"),
    ("BNP Paribas", r"\bbnp\b"),
    ("Crédit agricole", r"credit agricole|\bcasa\b"),
    ("Société générale", r"societe generale|^sg$"),
    ("AXA", r"^axa\b"),
    ("Engie", r"engie|gdf"),
    ("EDF", r"^edf\b|electricite de france"),
    ("Sanofi", r"sanofi"),
    ("Airbus", r"airbus|^eads"),
    ("Vinci", r"^vinci\b"),
    ("L'Oréal", r"l ?oreal"),
    ("Schneider Electric", r"schneider"),
    ("Safran", r"safran"),
    ("Thales", r"^thales"),
    ("Dassault", r"dassault"),
    ("Danone", r"danone"),
    ("Michelin", r"michelin"),
    ("Renault", r"renault"),
    ("Stellantis", r"stellantis|peugeot|^psa"),
    ("Veolia", r"veolia"),
    ("Hermès", r"^hermes"),
    ("Kering", r"kering"),
    ("Bouygues", r"bouygues"),
    ("Carrefour", r"carrefour"),
    ("Saint-Gobain", r"saint gobain"),
    ("Capgemini", r"capgemini"),
    ("STMicroelectronics", r"stmicro"),
    ("Eurotunnel / Getlink", r"getlink|eurotunnel"),
    ("FDJ", r"\bfdj\b|francaise des jeux"),
    ("Vivendi", r"vivendi"),
    ("Air France-KLM", r"air france"),
    ("ADP", r"^adp\b|aeroports de paris"),
    ("Legrand", r"^legrand"),
    ("Pernod Ricard", r"pernod"),
    ("Apple", r"^apple"),
    ("Amazon", r"^amazon"),
    ("Nvidia", r"nvidia"),
    ("Tesla", r"^tesla"),
    ("Alphabet / Google", r"alphabet|google"),
    ("Microsoft", r"microsoft"),
    ("ASML", r"asml"),
    ("Essilor", r"essilor"),
    ("Alstom", r"alstom"),
    ("Worldline", r"worldline"),
    ("Atos", r"^atos"),
    ("Ubisoft", r"ubisoft"),
    ("Accor", r"^accor"),
    ("Rubis", r"^rubis"),
    ("Valneva", r"valneva"),
    ("Eutelsat", r"eutelsat"),
    ("La Française de l'énergie", r"francaise de l energie"),
]
SOCIETES = [(n, re.compile(r)) for n, r in _SOCIETES]


def val(e, tag):
    x = e.findtext(tag)
    x = re.sub(r"\s+", " ", x).strip() if x else ""
    return re.sub(r"\s*\[Données non publiées\]\s*", " … ", x).strip() if x != NP else None


def num(s):
    if not s:
        return None
    s = re.sub(r"[^\d,.]", "", s).replace(",", ".")
    try:
        v = round(float(s)) if s else None
        return v if v is None or v < 1e9 else None  # au-delà : numéro de parts ou faute de frappe
    except ValueError:
        return None


def annees(e):
    out = {}
    for m in e.findall("remuneration/montant/montant"):
        y, v = m.findtext("annee"), num(m.findtext("montant"))
        if y and v is not None and re.fullmatch(r"(19|20)\d\d", y.strip()):
            out[y.strip()] = out.get(y.strip(), 0) + v
    return out


def rubrique(decl, tag, champs):
    out = []
    for e in decl.findall(f"{tag}/items/items"):
        x: dict[str, Any] = {c: val(e, src) for c, src in champs.items()}
        a = annees(e)
        if a:
            x["ans"] = a
            x["bn"] = val(e, "remuneration/brutNet")
        for c, src in (("du", "dateDebut"), ("au", "dateFin")):
            v = val(e, src)
            if v:
                x[c] = v
        if val(e, "conservee") == "true":
            x["conservee"] = True
        out.append({k: v for k, v in x.items() if v not in (None, "")})
    return [x for x in out if x]


PARL = re.compile(r"\b(deputee?|senateur|senatrice|parlementaire|assemblee nationale|senat)\b")


def load():
    best = {}
    nb = Counter()
    ctx = etree.iterparse(str(RAW / "hatvp.xml"), tag="declaration", recover=True)
    for _, e in ctx:
        g = e.find("general")
        typ = g.findtext("qualiteMandat/codTypeMandatFichier") if g is not None else None
        kind = g.findtext("typeDeclaration/id") if g is not None else None
        dc = g.find("declarant") if g is not None else None
        date_depot = e.findtext("dateDepot")
        if g is not None and dc is not None and date_depot and typ in ("depute", "senateur") and kind in ("DI", "DIA"):
            jj, mm, aa = date_depot[:10].split("/")
            depot = f"{aa}-{mm}-{jj}"
            nom, prenom = dc.findtext("nom") or "", dc.findtext("prenom") or ""
            ne = "-".join(reversed((dc.findtext("dateNaissance") or "").split("/")))
            key = (typ, fold(nom), fold(prenom))
            nb[key] += 1
            if key not in best or depot >= best[key]["depot"]:
                x = {
                    "typ": typ,
                    "nom": nom,
                    "prenom": prenom,
                    "ne": ne,
                    "depot": depot,
                    "decl": kind,
                    "lieu": g.findtext("organe/labelOrgane"),
                    "pro": rubrique(e, "activProfCinqDerniereDto", {"n": "description", "chez": "employeur"}),
                    "conseil": rubrique(e, "activConsultantDto", {"n": "description", "chez": "nomEmployeur"}),
                    "dirigeant": rubrique(e, "participationDirigeantDto", {"n": "nomSociete", "chez": "activite"}),
                    "parts": [],
                    "mandats": rubrique(e, "mandatElectifDto", {"n": "descriptionMandat"}),
                    "benevole": rubrique(
                        e, "fonctionBenevoleDto", {"n": "nomStructure", "chez": "descriptionActivite"}
                    ),
                    "ncollab": len(e.findall("activCollaborateursDto/items/items")),
                }
                for p in e.findall("participationFinanciereDto/items/items"):
                    n = val(p, "nomSociete")
                    x["parts"].append(
                        {
                            "n": n or "Société non publiée",
                            "eval": num(val(p, "evaluation")),
                            "rev": num(val(p, "remuneration")),
                            "cap": val(p, "capitalDetenu"),
                        }
                    )
                best[key] = x
        e.clear()
        parent = e.getparent()
        while parent is not None and e.getprevious() is not None:
            del parent[0]
    for k, x in best.items():
        x["ndecl"] = nb[k]
        x["parts"].sort(key=lambda p: -(p["eval"] or 0))
        x["total_parts"] = sum(p["eval"] or 0 for p in x["parts"])
        # Revenus déclarés hors mandat parlementaire, année civile par année civile
        rev = Counter()
        for rub in ("pro", "conseil", "dirigeant", "mandats"):
            for it in x[rub]:
                if not PARL.search(fold(it.get("n", "") + " " + it.get("chez", ""))) or rub in ("conseil", "dirigeant"):
                    for y, v in it.get("ans", {}).items():
                        rev[y] += v
        x["rev"] = dict(sorted(rev.items()))
        x["cote"] = sorted({n for p in x["parts"] for n, rx in SOCIETES if rx.search(fold(p["n"]))})
    return best


def statuts():
    out = defaultdict(list)
    with (RAW / "hatvp_liste.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["type_mandat"] in ("depute", "senateur"):
                out[(r["type_mandat"], fold(r["nom"]), fold(r["prenom"]))].append(r)
    return out


def senateurs():
    txt = (RAW / "senateurs.csv").read_bytes().decode("cp1252")
    rows = csv.DictReader(io.StringIO("\n".join(ligne for ligne in txt.splitlines() if not ligne.startswith("%"))))
    return [
        {
            "id": r["Matricule"],
            "civ": r["Qualité"],
            "nom": r["Nom usuel"],
            "prenom": r["Prénom usuel"],
            "ne": r["Date naissance"][:10],
            "g": r["Groupe politique"],
            "com": r["Commission permanente"],
            "dep": r["Circonscription"],
            "prof": r["Description de la profession"],
            "fct": r["Fonction au Bureau du Sénat"],
        }
        for r in rows
        if r["État"] == "ACTIF"
    ]
