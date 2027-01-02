"""Construit public/senat : l'activité des sénateurs depuis le renouvellement d'octobre 2023.

Indépendant du calcul de l'Assemblée (build.py), pour qu'une panne d'une chambre ne bloque pas l'autre.

    uv run pipeline/senat.py            télécharge ce qui a changé, puis calcule
    uv run pipeline/senat.py --local    calcule avec les fichiers déjà présents

Particularité du Sénat : aux scrutins publics ordinaires, un seul sénateur dépose les bulletins de tout son
groupe. Le vote ne prouve donc pas la présence ; celle-ci vient des relevés officiels (séance, commissions).
"""

from __future__ import annotations

import re
import sys
import zlib
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from itertools import combinations
from statistics import median

import orjson

from amendements import INTERNE, ORGA, SRC, canon, copies
from common import ROOT, age, d, fold, pct, text, theme
from senat_bases import Ligne, tables, telecharger

OUT = ROOT / "public" / "senat"
DEBUT = "2023-10-02"  # ouverture de la session qui suit le renouvellement de septembre 2023
SESSION = "2023"
MOIS_MIN = 12  # ancienneté minimale pour être classé
# De la gauche vers la droite ; le code est celui des bases du Sénat, resté inchangé quand un groupe change de nom.
GROUPES = [
    ("CRCE-K", "CRC", "Communiste, républicain, citoyen et écologiste – Kanaky", "#8C1127"),
    ("SER", "SOC", "Socialiste, écologiste et républicain", "#E87BA0"),
    ("GEST", "GEST", "Écologiste – Solidarité et territoires", "#4C9A52"),
    ("RDSE", "RDSE", "Rassemblement démocratique et social européen", "#D6B100"),
    ("RDPI", "LREM", "Rassemblement des démocrates, progressistes et indépendants", "#7B4591"),
    ("UC", "UC", "Union centriste et indépendants", "#3FA9D6"),
    ("INDEP", "RTLI", "Les Indépendants – République et territoires", "#16807A"),
    ("LR", "UMP", "Les Républicains", "#3E6BB5"),
    ("UNT", "UNT", "Union nationale pour les territoires", "#1E2352"),
    ("NI", "NI", "Non inscrits", "#8D949A"),
]
SIGLE = {code: s for s, code, _, _ in GROUPES}
RANG = {s: i for i, (s, *_) in enumerate(GROUPES)}
VRAIS = [s for s, *_ in GROUPES if s != "NI"]
COMMISSIONS = {
    "CAE": "Affaires économiques",
    "ETRD": "Affaires étrangères et défense",
    "SOCI": "Affaires sociales",
    "AFCL": "Culture, éducation et communication",
    "CDD": "Aménagement du territoire et développement durable",
    "FINC": "Finances",
    "LOIS": "Lois",
}
SORTS = ["adopte", "rejete", "retire", "tombe", "nonsoutenu", "irrecevable", "autre"]
SORT = {
    **dict.fromkeys(("A", "B", "1", "2"), 0),
    **dict.fromkeys(("J", "K", "3"), 1),
    **dict.fromkeys(("R", "4"), 2),
    **dict.fromkeys(("S", "5"), 3),
    "N": 4,
}
Tables = dict[str, list[Ligne]]
Periode = tuple[str, str, str]  # valeur, début, fin


def ecrire(chemin: str, obj: object) -> None:
    p = OUT / chemin
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(orjson.dumps(obj))


def jour(s: str) -> str:
    return d(s) or ""


def actif_le(periodes: list[Periode], j: str) -> str:
    """Valeur en vigueur un jour donné ; la plus récente si deux périodes se touchent."""
    return next((v for v, a, b in reversed(periodes) if a <= j and (not b or j <= b)), "")


def majorite(voix: Counter[str]) -> str:
    """Position majoritaire d'un groupe (1 pour, 2 contre, 3 abstention), vide en cas d'égalité."""
    tete = voix.most_common(2)
    return "" if not tete or (len(tete) > 1 and tete[0][1] == tete[1][1]) else tete[0][0]


def mois_entre(a: str, b: str) -> float:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days / 30.44


def moyenne(valeurs: list[float]) -> float | None:
    return round(sum(valeurs) / len(valeurs), 2) if valeurs else None


def lire_senateurs() -> Tables:
    return tables(
        "senateurs",
        {
            "activite": (
                "actid typactcod catactcod comcod datdeb nb_participants actlib",
                lambda r: r["datdeb"] >= DEBUT and r["nb_participants"] not in ("", "0"),
            ),
            "activite_participant": ("actid senmat typactparcod", None),
            "sen": (
                "senmat quacod sennomuse senprenomuse sennomtec sendatnai etasencod sendespro sencircou "
                "sencirnumcou sengrppolcodcou sentypappcou sencomcodcou senfem",
                None,
            ),
            "elusen": ("senmat dptnum eludatdeb eludatfin", None),
            "memgrppol": ("memgrppolid senmat grppolcod memgrppoldatdeb memgrppoldatfin", None),
            "fonmemgrppol": ("memgrppolid fongrppolcod fonmemgrppoldatfin", None),
            "memcom": ("memcomid senmat orgcod memcomdatdeb memcomdatfin", lambda r: r["orgcod"] in COMMISSIONS),
            "fonmemcom": ("memcomid foncomcod fonmemcomdatfin", None),
            "senbur": ("senmat burcod senburdatdeb senburdatfin", None),
            "minind": ("senmat mindatdeb mindatfin", None),
            "dpt": ("dptnum dptcod dptlib dptnbrsen regcod temvalcod", None),
            "reg": ("regcod reglib", None),
            "mandat_local": ("senmat temvalcod typmancod titelecod article organisme", None),
            "titele": ("titelecod titelelib titelelibfem", None),
        },
    )


def lire_dosleg() -> Tables:
    return tables(
        "dosleg",
        {
            "auteur": ("autcod typautcod autmat", None),
            "ecr": ("rapcod texcod autcod signataire", lambda r: r["signataire"] == "o"),
            "texte": ("texcod oritxtcod lecassidt txtoritxtdat", None),
            "oritxt": ("oritxtcod oritxtlib codass", None),
            "lecass": ("lecassidt lecidt codass", None),
            "lecture": ("lecidt loicod typleccod", None),
            "loi": ("loicod typloicod etaloicod signet loient loitit date_loi", None),
            "typloi": ("typloicod typloilib groupe typloiabr", None),
            "etaloi": ("etaloicod etaloilib", None),
            "rap": ("rapcod coddenrap raptil raptitcou date_depot rapurl typurl", None),
            "date_seance": ("lecidt code", None),
            "lecassrap": ("lecassidt rapcod", None),
            "scr": ("sesann scrnum code scrint scrdat scrpou scrcon", lambda r: r["sesann"] >= SESSION),
            "corscr": ("sesann corscrtxt", lambda r: r["sesann"] >= SESSION),
            "votsen": ("sesann scrnum senmat posvotcod stavotidt", lambda r: r["sesann"] >= SESSION),
        },
    )


def lire_ameli() -> Tables:
    gardes: set[str] = set()

    def voulu(r: Ligne) -> bool:
        # États 9 (discuté), 10 et 11 (irrecevable) ; 7 et 8 sont des versions remplacées ou retirées avant diffusion.
        if r["datdep"] < DEBUT or r["etaid"] not in ("9", "10", "11"):
            return False
        gardes.add(r["id"])
        return True

    return tables(
        "ameli",
        {
            "amd": ("id txtid sorid irrid etaid num obj datdep", voulu),
            "amdsen": ("amdid senid rng", lambda r: r["amdid"] in gardes),
            "sen_ameli": ("entid mat", None),
            "txt_ameli": ("id num int doslegsignet sesdepid txttyp", None),
        },
    )


def lire_questions() -> Tables:
    return tables(
        "questions",
        {
            "tam_questions": (
                "matricule natquecod reference titre rubrique datejodepot datejorep1 mindepotlib sorquecod",
                lambda r: r["datejodepot"] >= DEBUT,
            )
        },
    )


def lire_debats() -> Tables:
    return tables(
        "debats",
        {
            "intdivers": ("autcod secdiverscle intfon", None),
            "intpjl": ("autcod secdiscle intfon", lambda r: int(r["secdiscle"] or 0) > 2_000_000),
            "secdis": ("secdiscle lecassidt datsea", None),
            "secdivers": ("secdiverscle typseccod datsea", None),
        },
    )


LECTURES = {
    "senateurs": lire_senateurs,
    "dosleg": lire_dosleg,
    "ameli": lire_ameli,
    "questions": lire_questions,
    "debats": lire_debats,
}


def lire(nom: str) -> Tables:
    return LECTURES[nom]()


class Senat:
    """Sénateurs de la période, avec leurs groupes et commissions datés."""

    def __init__(self, bases: dict[str, Tables]) -> None:
        b = bases["senateurs"]
        self.b = b
        self.dpt = {r["dptnum"]: r for r in b["dpt"]}
        reg = {r["regcod"]: r["reglib"] for r in b["reg"]}
        mandats: dict[str, list[Periode]] = defaultdict(list)
        for r in b["elusen"]:
            if r["eludatdeb"]:
                mandats[r["senmat"]].append((r["dptnum"], jour(r["eludatdeb"]), jour(r["eludatfin"])))
        self.mandats = {m: sorted(ps, key=lambda p: p[1]) for m, ps in mandats.items()}
        self.ids = sorted(m for m, ps in self.mandats.items() if any(not f or f >= DEBUT for _, _, f in ps))
        connus = set(self.ids)
        self.sen = {r["senmat"]: r for r in b["sen"] if r["senmat"] in connus}
        self.groupes = self._periodes(b["memgrppol"], "grppolcod", "memgrppoldatdeb", "memgrppoldatfin", connus)
        self.coms = self._periodes(b["memcom"], "orgcod", "memcomdatdeb", "memcomdatfin", connus)
        renouveles = {r["dptnum"] for r in b["elusen"] if jour(r["eludatdeb"]) == "2026-10-01"}
        titres = {r["titelecod"]: r for r in b["titele"]}
        roles = self._roles()
        self.fiche: dict[str, dict] = {}
        for m in self.ids:
            s, ps = self.sen[m], self.mandats[m]
            dep = self.dpt.get(ps[-1][0], {})
            femme = s["senfem"] == "OUI"
            loc = []
            for r in b["mandat_local"]:
                if r["senmat"] == m and r["temvalcod"] == "ACTIF" and r["titelecod"] in titres:
                    t = titres[r["titelecod"]]
                    nom = (femme and t["titelelibfem"]) or t["titelelib"]
                    lien = r["article"] + ("" if r["article"].endswith("'") else " ") if r["article"] else ""
                    loc.append(f"{nom} {lien}{r['organisme']}".strip() if r["organisme"] else nom)
            en_poste = not ps[-1][2]
            fin = self.fin(m)
            code = dep.get("dptcod", "")
            self.fiche[m] = {
                "id": m,
                "n": f"{s['senprenomuse']} {s['sennomuse']}",
                "nom": s["sennomuse"],
                "prenom": s["senprenomuse"],
                "f": femme,
                "g": SIGLE.get(self.groupe(m, fin), "NI"),
                "att": {"-A": "apparenté", "-R": "rattaché"}.get(s["sentypappcou"], "") if en_poste else "",
                "actif": en_poste,
                "fin": "" if en_poste else fin,
                "dep": re.sub(r" \(Série \d\)", "", dep.get("dptlib", s["sencircou"])),
                "ndep": code.zfill(2) if code.isdigit() and len(code) < 3 else code,
                "reg": reg.get(dep.get("regcod", ""), ""),
                "cm": actif_le(self.coms.get(m, []), fin),
                "prof": s["sendespro"],
                "age": age(jour(s["sendatnai"]), date.today()) if s["sendatnai"] else None,
                "anc": round(sum(mois_entre(a, f or date.today().isoformat()) for _, a, f in ps) / 12, 1),
                "mandat": (2032 if ps[-1][0] in renouveles else 2029) if en_poste else None,
                "role": roles.get(m, "") if en_poste else "",
                "loc": sorted(set(loc)),
                "mois": round(self.duree(m), 1),
            }

    @staticmethod
    def _periodes(lignes: list[Ligne], val: str, deb: str, fin: str, connus: set[str]) -> dict[str, list[Periode]]:
        out: dict[str, list[Periode]] = defaultdict(list)
        for r in lignes:
            if r["senmat"] in connus and (not r[fin] or jour(r[fin]) >= DEBUT):
                out[r["senmat"]].append((r[val], jour(r[deb]), jour(r[fin])))
        return {m: sorted(ps, key=lambda p: p[1]) for m, ps in out.items()}

    def _roles(self) -> dict[str, str]:
        """Fonctions qui changent l'activité : leurs titulaires sont hors classement par défaut."""
        r: dict[str, str] = {}
        for x in self.b["minind"]:
            if x["mindatdeb"] and (not x["mindatfin"] or jour(x["mindatfin"]) >= DEBUT):
                r[x["senmat"]] = "ministre pendant la période"
        grp = {x["memgrppolid"]: x for x in self.b["memgrppol"] if not x["memgrppoldatfin"]}
        for x in self.b["fonmemgrppol"]:
            if x["fongrppolcod"].startswith("PDT") and not x["fonmemgrppoldatfin"] and x["memgrppolid"] in grp:
                r[grp[x["memgrppolid"]]["senmat"]] = "préside son groupe"
        com = {x["memcomid"]: x for x in self.b["memcom"] if not x["memcomdatfin"]}
        for x in self.b["fonmemcom"]:
            if x["foncomcod"] == "PDTCOM" and not x["fonmemcomdatfin"] and x["memcomid"] in com:
                r[com[x["memcomid"]]["senmat"]] = "préside sa commission"
        for x in self.b["senbur"]:
            if not x["senburdatfin"]:
                if x["burcod"] == "PDTSEN":
                    r[x["senmat"]] = "préside le Sénat"
                elif x["burcod"] == "VICPDTSEN":
                    r.setdefault(x["senmat"], "vice-préside le Sénat")
        return r

    def groupe(self, m: str, j: str) -> str:
        return actif_le(self.groupes.get(m, []), j)

    def sigle(self, m: str, j: str) -> str:
        return SIGLE.get(self.groupe(m, j), "NI")

    def siege(self, m: str, j: str) -> bool:
        return any(a <= j and (not f or j <= f) for _, a, f in self.mandats[m])

    def fin(self, m: str) -> str:
        return self.mandats[m][-1][2] or date.today().isoformat()

    def duree(self, m: str) -> float:
        """Mois de mandat depuis le début de la période."""
        auj = date.today().isoformat()
        return sum(
            max(0.0, mois_entre(max(a, DEBUT), min(f or auj, auj))) for _, a, f in self.mandats[m] if (f or auj) > DEBUT
        )


def presences(S: Senat, M: dict[str, dict]) -> dict:
    """Présences relevées par le Sénat : commission permanente, examen des textes, grands rendez-vous."""
    genre: dict[str, tuple[str, str, str]] = {}
    for a in S.b["activite"]:
        t, c, j = a["typactcod"], a["catactcod"], jour(a["datdeb"])
        if t == "COM_PERMANENTE" and c == "AUTRE" and a["comcod"] in COMMISSIONS:
            genre[a["actid"]] = ("com", j, a["comcod"])
        elif t == "SEANCE_PLENIERE" and c in ("EXAMEN", "DEBAT", "DECL_GVT"):
            genre[a["actid"]] = ("sea", j, "")
        elif t == "SEANCE_PLENIERE" and c in ("QAG", "EXPLI_VOTE_SCRUSOL"):
            genre[a["actid"]] = ("gr", j, "")
    present: dict[str, set[str]] = defaultdict(set)
    autres: dict[str, Counter[str]] = defaultdict(Counter)
    typ = {a["actid"]: a["typactcod"] for a in S.b["activite"]}
    for p in S.b["activite_participant"]:
        if p["typactparcod"] != "PRESENT" or p["senmat"] not in M:
            continue
        if p["actid"] in genre:
            present[p["senmat"]].add(p["actid"])
        elif p["actid"] in typ:
            autres[p["senmat"]][typ[p["actid"]]] += 1
    parmois: dict[str, Counter[str]] = {"sea": Counter(), "base": Counter()}
    for m in M:
        n: Counter[str] = Counter()
        ok: Counter[str] = Counter()
        for k, (g, j, com) in genre.items():
            if not S.siege(m, j) or (g == "com" and actif_le(S.coms.get(m, []), j) != com):
                continue
            n[g] += 1
            la = k in present[m]
            ok[g] += la
            if g == "sea":
                parmois["base"][j[:7]] += 1
                parmois["sea"][j[:7]] += la
        for g, mini in (("com", 10), ("sea", 20), ("gr", 5)):
            M[m][g] = pct(ok[g], n[g]) if n[g] >= mini else None
            M[m][g + "n"] = [ok[g], n[g]]
        M[m]["enq"] = autres[m]["COM_ENQUETE"] + autres[m]["MISSION"] + autres[m]["COM_SPECIALE"]
        M[m]["dlg"] = autres[m]["DELEGATION"] + autres[m]["COM_EURO"]
    mois = sorted(parmois["base"])
    return {"mois": mois, "sea": [pct(parmois["sea"][x], parmois["base"][x]) for x in mois]}


def titre_scrutin(s: str) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"^sur ", "", s)
    return s[:1].upper() + s[1:]


def genre_scrutin(t: str) -> str:
    f = fold(t)
    for k, rx in (
        ("amendement", r"^(l |les |le )?(sous )?amendements?"),
        ("motion", r"^(la |l )?(motion|question prealable|exception)"),
        ("ensemble", r"^(l ensemble|les conclusions|le projet|la proposition|l article unique)"),
        ("article", r"^(l |les )?articles?"),
    ):
        if re.match(rx, f):
            return k
    return "autre"


class Dossiers:
    """Textes de loi, rapports et propositions."""

    def __init__(self, bases: dict[str, Tables]) -> None:
        b = bases["dosleg"]
        self.b = b
        self.mat = {r["autcod"]: r["autmat"] for r in b["auteur"]}
        self.qui = {r["autcod"]: r["typautcod"] for r in b["auteur"]}
        self.loi = {r["loicod"]: r for r in b["loi"]}
        self.lec = {r["lecidt"]: r for r in b["lecture"]}
        self.las = {r["lecassidt"]: r for r in b["lecass"]}
        self.genre = {r["typloicod"]: r for r in b["typloi"]}
        self.par_signet = {r["signet"]: r["loicod"] for r in b["loi"] if r["signet"]}
        # Dans cette table, « lecidt » désigne en réalité le passage devant une assemblée (lecassidt).
        self.par_seance = {r["code"]: self.loi_de(r["lecidt"]) for r in b["date_seance"]}

    def loi_de(self, lecassidt: str) -> str:
        la = self.las.get(lecassidt)
        return self.lec[la["lecidt"]]["loicod"] if la and la["lecidt"] in self.lec else ""

    def titre(self, loicod: str) -> str:
        r = self.loi[loicod]
        t = r["loient"] or r["loitit"]
        return t[:1].upper() + t[1:]


def scrutins(S: Senat, D: Dossiers, M: dict[str, dict]) -> tuple[list[dict], dict]:
    """Votes nominatifs, positions de groupe, loyauté. S'arrête si les totaux s'écartent de ceux du Sénat."""
    voix: dict[tuple[str, str], dict[str, str]] = defaultdict(dict)
    for v in D.b["votsen"]:
        voix[v["sesann"], v["scrnum"]][v["senmat"]] = v["posvotcod"]
    liste, ecarts = [], 0
    suivi: dict[str, Counter[str]] = defaultdict(Counter)
    accords: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    coh: dict[str, list[float]] = defaultdict(list)
    cohm: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    gagne: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    blocs: dict[str, dict[str, str]] = defaultdict(dict)
    for r in sorted(D.b["scr"], key=lambda r: (jour(r["scrdat"]), int(r["sesann"]), int(r["scrnum"]))):
        k, j = (r["sesann"], r["scrnum"]), jour(r["scrdat"])
        if j < DEBUT:
            continue
        V = voix[k]
        n = Counter(V.values())
        ecarts += (n["1"], n["2"]) != (int(r["scrpou"] or 0), int(r["scrcon"] or 0))
        parg: dict[str, Counter[str]] = defaultdict(Counter)
        gde = {m: S.sigle(m, j) for m in V if m in M}
        for m, p in V.items():
            if p in "123" and m in gde:
                parg[gde[m]][p] += 1
        pos = {g: majorite(parg[g]) for g in VRAIS}
        ok = int(r["scrpou"] or 0) > int(r["scrcon"] or 0)
        for g in VRAIS:
            tot = sum(parg[g].values())
            if tot >= 5 and pos[g]:
                c = 100 * parg[g][pos[g]] / tot
                coh[g].append(c)
                cohm[g][j[:7]].append(c)
                if pos[g] != "3":
                    gagne[g][0] += (pos[g] == "1") == ok
                    gagne[g][1] += 1
        for a, b in combinations(VRAIS, 2):
            if pos[a] and pos[b]:
                accords[a, b][0] += pos[a] == pos[b]
                accords[a, b][1] += 1
        sid = f"{k[0]}-{k[1]}"
        diss = []
        for m, p in V.items():
            if m not in gde:
                continue
            suivi[m]["nb"] += 1
            suivi[m]["vote"] += p in "123"
            g = gde[m]
            if p in "123" and g != "NI" and pos[g]:
                suivi[m]["avec"] += p == pos[g]
                suivi[m]["base"] += 1
                if p != pos[g]:
                    diss.append(m)
                    M[m]["diss"].append([sid, int(p), int(pos[g])])
        loi = D.par_seance.get(r["code"], "")
        t = titre_scrutin(r["scrint"])
        liste.append(
            {
                "id": sid,
                "d": j,
                "t": t,
                "k": genre_scrutin(t),
                "loi": loi,
                "p": int(r["scrpou"] or 0),
                "c": int(r["scrcon"] or 0),
                "a": n["3"],
                "ok": ok,
                "pos": "".join(pos[g] or "0" for g in VRAIS),
                "ndiss": len(diss),
            }
        )
        blocs[f"{k[0]}-{int(k[1]) // 50}"][sid] = "".join(V.get(m, "0") for m in S.ids)
    if ecarts > 0.02 * len(liste):
        sys.exit(f"Sénat : {ecarts} scrutins sur {len(liste)} s'écartent des totaux officiels.")
    print(f"scrutins : {len(liste)}, dont {len(liste) - ecarts} conformes aux totaux officiels")
    for nom, b in blocs.items():
        ecrire(f"votes/{nom}.json", b)
    ecrire("votes/ids.json", S.ids)
    for m, x in M.items():
        s = suivi[m]
        x["nb"] = s["nb"]
        x["part"] = pct(s["vote"], s["nb"])
        x["loy"] = pct(s["avec"], s["base"]) if s["base"] >= 50 else None
    noms = {m: S.fiche[m]["n"] for m in M}
    for r in D.b["corscr"]:
        for m, n in noms.items():
            if re.search(rf"\b{re.escape(n)}\b", r["corscrtxt"]):
                M[m]["fix"] += 1
    mois = sorted({s["d"][:7] for s in liste})
    return liste, {
        "conformes": [len(liste) - ecarts, len(liste)],
        "accords": {f"{a}|{b}": [pct(x, n), n] for (a, b), (x, n) in accords.items()},
        "coh": {g: moyenne(coh[g]) for g in VRAIS},
        "gagne": {g: pct(*gagne[g]) for g in VRAIS},
        "mois": mois,
        "cohm": {g: [moyenne(cohm[g][x]) for x in mois] for g in VRAIS},
        "fix": len(D.b["corscr"]),
    }


def empreinte(exp: str) -> list[int] | None:
    w = re.findall(r"[a-z0-9]+", fold(exp[:2500]))
    return (
        sorted({zlib.crc32(" ".join(w[i : i + 6]).encode()) for i in range(len(w) - 5)})[:32] if len(w) > 45 else None
    )


def source(exp: str) -> str | None:
    """Organisation citée comme source de l'amendement, avec les règles déjà utilisées pour l'Assemblée."""
    m = SRC.search(exp)
    if not m:
        return None
    q = re.split(
        r",| et (?=de|vise|propose|a pour)| qui | vise| afin| pour (?=\w+er\b)| dans | lors | propose| permet| a pour| reprend| en vue",
        m.group(1),
    )[0].strip(" –-'’\"")
    return canon(q) if 3 < len(q) < 100 and ORGA.search(q) and not INTERNE.search(fold(q)) else None


def amendements(bases: dict[str, Tables], S: Senat, D: Dossiers, M: dict[str, dict]) -> dict:
    b = bases["ameli"]
    mat = {r["entid"]: r["mat"] for r in b["sen_ameli"]}
    sign: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for r in b["amdsen"]:
        sign[r["amdid"]].append((int(r["rng"] or 0), mat.get(r["senid"], "")))
    # Les parties du budget n'ont pas de dossier : on les rattache par leur intitulé.
    intitule = {r["int"]: r["doslegsignet"] for r in b["txt_ameli"] if r["doslegsignet"]}
    loi_de = {r["id"]: D.par_signet.get(r["doslegsignet"] or intitule.get(r["int"], ""), "") for r in b["txt_ameli"]}
    lieu = {r["id"]: r for r in b["txt_ameli"]}
    par_loi: dict[str, Counter[int]] = defaultdict(Counter)
    par_loi_g: dict[str, Counter[str]] = defaultdict(Counter)
    sorts_g: dict[str, Counter[int]] = defaultdict(Counter)
    orga: dict[str, Counter[str]] = defaultdict(Counter)
    exemples: dict[str, list] = defaultdict(list)
    croise: dict[tuple[str, str], int] = defaultdict(int)
    paires: Counter[tuple[str, str]] = Counter()
    rows = []
    for a in b["amd"]:
        s = [m for _, m in sorted(sign.get(a["id"], [])) if m in M]
        k = 5 if a["irrid"] else SORT.get(a["sorid"], 6)
        loi = loi_de.get(a["txtid"], "")
        par_loi[loi][k] += 1
        if not s:
            continue
        j = jour(a["datdep"])
        au, g = s[0], S.sigle(s[0], j)
        x = M[au]
        x["sorts"][k] += 1
        par_loi_g[loi][g] += 1
        sorts_g[g][k] += 1
        autres = {m: S.sigle(m, j) for m in s[1:]}
        for h in set(autres.values()) - {g}:
            croise[g, h] += 1
        for m, h in autres.items():
            M[m]["cosign"] += 1
            M[m]["avec"][au] += 1
            x["avec"][m] += 1
            if h != g:
                paires[min(au, m), max(au, m)] += 1
        exp = text(a["obj"]).replace("\u2011", "-")
        src = source(exp)
        if src:
            orga[src][g] += 1
            if len(exemples[src]) < 6:
                exemples[src].append([au, a["num"], j, loi])
        t = lieu[a["txtid"]]
        if k == 0 and t["txttyp"] == "S":
            x["adoptes"].append([j, a["num"], loi, exp[:220]])
        rows.append((a["id"], None, None, a["num"], None, au, None, j, None, None, None, g, loi, empreinte(exp)))
    gr = copies(rows)
    multi = [c for c in gr if len({rows[i][11] for i in c}) > 1]
    serie = sorted(multi, key=lambda c: -len({rows[i][5] for i in c}))[:25]
    print(f"amendements : {len(b['amd'])}, signés par un sénateur : {len(rows)}")
    return {
        "n": len(rows),
        "par_loi": par_loi,
        "par_loi_g": par_loi_g,
        "sorts": {g: [sorts_g[g][i] for i in range(7)] for g in RANG},
        "croise": {f"{a}|{b}": pct(n, sum(sorts_g[a].values())) for (a, b), n in croise.items()},
        "paires": paires,
        "influence": {
            "n": sum(sum(c.values()) for c in orga.values()),
            "orga": [
                [o, sum(c.values()), [[g, c[g]] for g in RANG if c[g]], exemples[o]]
                for o, c in sorted(orga.items(), key=lambda z: -sum(z[1].values()))[:60]
            ],
            "ncopies": len(multi),
            "copies": [
                {
                    "l": rows[c[0]][12],
                    "s": sorted({(rows[i][5], rows[i][11]) for i in c}, key=lambda z: RANG[z[1]]),
                    "num": sorted({rows[i][3] for i in c})[:12],
                }
                for c in serie
            ],
        },
    }


def delais(xs: list[dict]) -> list[float | None]:
    """Nombre de questions, part répondue, part répondue en deux mois, délai médian des réponses."""
    rep = [x["jours"] for x in xs if x["jours"] is not None]
    return [len(xs), pct(len(rep), len(xs)), pct(sum(j <= 62 for j in rep), len(xs)), median(rep) if rep else None]


def questions(bases: dict[str, Tables], S: Senat, M: dict[str, dict]) -> dict:
    q = bases["questions"]["tam_questions"]
    auj = date.today().isoformat()
    minis: dict[str, list[dict]] = defaultdict(list)
    rub: dict[str, Counter[str]] = defaultdict(Counter)
    n: Counter[str] = Counter()
    for r in sorted(q, key=lambda r: r["datejodepot"]):
        j, rep, nat = jour(r["datejodepot"]), jour(r["datejorep1"]), r["natquecod"]
        n[nat] += 1
        cle = {"QE": "qe", "QG": "qag", "QOSD": "qo"}.get(nat)
        if r["matricule"] in M and cle:
            M[r["matricule"]][cle] += 1
            M[r["matricule"]]["quest"].append([j, nat, r["reference"], r["titre"], rep])
            rub[r["rubrique"] or "Autres"][S.sigle(r["matricule"], j)] += 1
        if nat == "QE":
            x = {"jours": (date.fromisoformat(rep) - date.fromisoformat(j)).days if rep else None}
            x["age"] = (date.fromisoformat(auj) - date.fromisoformat(j)).days
            minis[r["mindepotlib"]].append(x)
    # Une question de moins de deux mois est encore dans le délai fixé par le règlement.
    mures = {k: [x for x in xs if x["age"] > 62] for k, xs in minis.items()}
    return {
        "n": dict(n),
        "tout": delais([x for xs in mures.values() for x in xs]),
        "ministeres": [[k, *delais(xs)] for k, xs in sorted(mures.items(), key=lambda z: -len(z[1])) if len(xs) >= 100],
        "rubriques": [
            [k, c.total(), [[g, c[g]] for g in RANG if c[g]]]
            for k, c in sorted(rub.items(), key=lambda z: -z[1].total())[:20]
        ],
    }


def debats(bases: dict[str, Tables], S: Senat, D: Dossiers, M: dict[str, dict]) -> dict:
    """Prises de parole en séance, hors présidence de séance et hors ministres."""
    dates: dict[str, tuple[str, str]] = {}

    def section(cle: str):
        def f(r: Ligne) -> bool:
            if r["datsea"] >= DEBUT:
                dates[cle + r["secdiscle" if cle == "l" else "secdiverscle"]] = (
                    jour(r["datsea"]),
                    r["lecassidt"] if cle == "l" else r["typseccod"],
                )
            return False

        return f

    # Les sections arrivent après les interventions : première lecture pour les dater, seconde pour compter.
    b = bases["debats"]
    for r in b["secdis"]:
        section("l")(r)
    for r in b["secdivers"]:
        section("d")(r)
    anciennes = [int(r["secdiscle"]) for r in b["secdis"] if r["datsea"] >= DEBUT]
    if min(anciennes) <= 2_000_000:
        raise RuntimeError("Sénat, débats : le seuil de lecture écarte des séances de la période")
    mois: dict[str, Counter[str]] = defaultdict(Counter)
    genre: dict[str, Counter[str]] = defaultdict(Counter)
    lois: Counter[str] = Counter()
    n = 0
    for cle, t in (("l", "intpjl"), ("d", "intdivers")):
        for r in b[t]:
            x = dates.get(cle + r["secdiscle" if cle == "l" else "secdiverscle"])
            m = D.mat.get(r["autcod"], "")
            if not x or "sident de s" in r["intfon"] or "sidente de s" in r["intfon"]:
                continue
            if D.qui.get(r["autcod"]) != "1" or m not in M or not S.siege(m, x[0]):
                continue
            g = S.sigle(m, x[0])
            M[m]["int"] += 1
            M[m]["intm"][x[0][:7]] += 1
            mois[x[0][:7]][g] += 1
            n += 1
            if cle == "l":
                loi = D.loi_de(x[1])
                lois[loi] += 1
                genre["Examen des textes"][g] += 1
            else:
                k = {
                    "question_actualite": "Questions d'actualité",
                    "question_orale_SD": "Questions orales",
                    "debats": "Débats",
                    "declaration_gouvernement": "Déclarations du Gouvernement",
                    "rappel_reglement": "Rappels au règlement",
                }.get(x[1], "Autres moments")
                genre[k][g] += 1
                M[m]["rappels"] += x[1] == "rappel_reglement"
    lm = sorted(mois)
    print(f"prises de parole : {n}")
    return {
        "n": n,
        "mois": lm,
        "parmois": {g: [mois[x][g] for x in lm] for g in RANG},
        "genres": [
            [k, sum(c.values()), [[g, c[g]] for g in RANG if c[g]]]
            for k, c in sorted(genre.items(), key=lambda z: -sum(z[1].values()))
        ],
        "lois": lois,
    }


def travaux(D: Dossiers, M: dict[str, dict]) -> dict[str, str]:
    """Rapports et propositions déposés. Renvoie l'auteur sénateur de chaque proposition de loi."""
    rap = {r["rapcod"]: r for r in D.b["rap"] if r["date_depot"] >= DEBUT}
    txt = {r["texcod"]: r for r in D.b["texte"] if r["oritxtcod"] == "1" and r["txtoritxtdat"] >= DEBUT}
    loi_rap = {r["rapcod"]: D.loi_de(r["lecassidt"]) for r in D.b["lecassrap"]}
    noms = {"LEGIS": "loi", "AVISL": "avis", "GENER": "budget", "INFOR": "info", "ENQUE": "enquete"}
    auteurs: dict[str, str] = {}
    vus: set[tuple[str, str]] = set()
    for e in D.b["ecr"]:
        m = D.mat.get(e["autcod"], "")
        if D.qui.get(e["autcod"]) != "1" or m not in M:
            continue
        if e["rapcod"] in rap and (m, "r" + e["rapcod"]) not in vus:
            r = rap[e["rapcod"]]
            k = noms.get(r["coddenrap"])
            if k:
                vus.add((m, "r" + e["rapcod"]))
                M[m]["rap"] += 1
                M[m]["raps"].append(
                    [
                        jour(r["date_depot"]),
                        k,
                        r["raptil"] or r["raptitcou"] or (D.titre(x) if (x := loi_rap.get(e["rapcod"], "")) else ""),
                    ]
                )
        if e["texcod"] in txt:
            loi = D.loi_de(txt[e["texcod"]]["lecassidt"])
            if loi and (m, "t" + loi) not in vus:
                vus.add((m, "t" + loi))
                auteurs.setdefault(loi, m)
                ty = D.genre.get(D.loi[loi]["typloicod"], {})
                if ty.get("groupe") == "ppl":
                    M[m]["ppl"] += 1
                M[m]["props"].append([jour(txt[e["texcod"]]["txtoritxtdat"]), loi, ty.get("typloiabr", "")])
    return auteurs


def textes(D: Dossiers, liste: list[dict], A: dict, deb: dict, auteurs: dict[str, str]) -> list[dict]:
    """Textes examinés au Sénat pendant la période : ceux qui ont reçu un amendement, un scrutin ou un débat."""
    lib = {r["oritxtcod"]: r for r in D.b["oritxt"]}
    etat = {r["etaloicod"]: r["etaloilib"] for r in D.b["etaloi"]}
    nscr = Counter(s["loi"] for s in liste)
    hist: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for t in D.b["texte"]:
        loi, o = D.loi_de(t["lecassidt"]), lib.get(t["oritxtcod"])
        if loi and o and t["txtoritxtdat"]:
            hist[loi].append((jour(t["txtoritxtdat"]), o["oritxtlib"], o["codass"]))
    out = []
    for loi in (set(nscr) | set(A["par_loi"]) | set(deb["lois"])) - {""}:
        r = D.loi[loi]
        ty = D.genre.get(r["typloicod"], {})
        h = sorted(hist[loi])
        vote = [
            x
            for x in h
            if x[2] == "S" and re.match(r"(adopté|modifié|rejeté|devenu)", x[1]) and "commission" not in x[1]
        ]
        if not any(x[0] >= DEBUT for x in h):
            continue
        am = A["par_loi"].get(loi, Counter())
        out.append(
            {
                "id": loi,
                "sig": r["signet"],
                "t": D.titre(loi),
                "ty": ty.get("typloiabr", ""),
                "fam": ty.get("groupe", ""),
                "etat": "loi promulguée" if r["date_loi"] else etat.get(r["etaloicod"], ""),
                "fini": bool(r["date_loi"]),
                "orig": next((x[2] for x in h if x[2] in "AS"), ""),
                "vote": [vote[-1][0], vote[-1][1]] if vote else None,
                "d": max([x[0] for x in h if x[0] <= date.today().isoformat()], default=""),
                "amd": sum(am.values()),
                "ok": am[0],
                "g": [[g, A["par_loi_g"][loi][g]] for g in RANG if A["par_loi_g"].get(loi, {}).get(g)],
                "scr": nscr[loi],
                "int": deb["lois"][loi],
                "au": auteurs.get(loi, ""),
                "th": theme(D.titre(loi)),
            }
        )
    return sorted(out, key=lambda x: x["d"], reverse=True)


def par_groupe(S: Senat, M: dict[str, dict], votes: dict, A: dict) -> list[dict]:
    out = []
    for g, _, nom, _ in GROUPES:
        mb = [(S.fiche[m], M[m]) for m in M if S.fiche[m]["g"] == g and S.fiche[m]["actif"]]
        anciens = [x for f, x in mb if f["mois"] >= MOIS_MIN]
        meds = {}
        for k in ("com", "sea", "gr", "intr", "amdr", "qer"):
            v = [x[k] for x in anciens if x.get(k) is not None]
            meds[k] = round(median(v), 2) if v else None
        so = A["sorts"][g]
        out.append(
            {
                "g": g,
                "n": nom,
                "membres": len(mb),
                "femmes": pct(sum(f["f"] for f, _ in mb), len(mb)),
                "age": median([f["age"] for f, _ in mb if f["age"]]) if mb else None,
                **meds,
                "coh": votes["coh"].get(g),
                "gagne": votes["gagne"].get(g),
                "amdtx": pct(so[0], so[0] + so[1]),
                "sorts": so,
                "cohm": votes["cohm"].get(g),
                "ndis": len(anciens),
            }
        )
    return out


def liens(S: Senat, M: dict[str, dict], A: dict) -> list[list]:
    """Sénateurs de groupes différents qui signent le plus les amendements l'un de l'autre."""
    out = []
    for (a, b), n in A["paires"].items():
        if n < 20 or S.fiche[a]["g"] == S.fiche[b]["g"] or not (S.fiche[a]["actif"] and S.fiche[b]["actif"]):
            continue
        out.append([a, b, n, pct(n, sum(M[a]["sorts"]) + sum(M[b]["sorts"]))])
    return sorted(out, key=lambda z: -z[2])[:60]


def main() -> None:
    if "--local" not in sys.argv:
        telecharger()
    with ProcessPoolExecutor(4) as ex:
        bases = dict(zip(LECTURES, ex.map(lire, LECTURES), strict=True))
    S, D = Senat(bases), Dossiers(bases)
    M: dict[str, dict] = {
        m: {
            **dict.fromkeys(("int", "cosign", "qe", "qag", "qo", "rap", "ppl", "fix", "rappels"), 0),
            "sorts": [0] * 7,
            "avec": Counter(),
            "intm": Counter(),
            **{k: [] for k in ("diss", "adoptes", "quest", "raps", "props")},
        }
        for m in S.ids
    }
    pres = presences(S, M)
    liste, votes = scrutins(S, D, M)
    A = amendements(bases, S, D, M)
    Q = questions(bases, S, M)
    deb = debats(bases, S, D, M)
    auteurs = travaux(D, M)
    for m, x in M.items():
        mois = S.fiche[m]["mois"]
        so = x["sorts"]
        x["amd"], x["amdok"] = sum(so), so[0]
        x["amdtx"] = pct(so[0], so[0] + so[1]) if so[0] + so[1] >= 20 else None
        x["ndiss"] = len(x["diss"])
        for k, src in (("amdr", "amd"), ("cosr", "cosign"), ("qer", "qe"), ("intr", "int")):
            x[k] = round(x[src] / mois, 2) if mois >= 1 else None
    tx = textes(D, liste, A, deb, auteurs)
    connus = {t["id"] for t in tx}
    lois = {t["id"]: t["t"] for t in tx}
    cols = "id n nom prenom f g att actif fin dep ndep reg cm prof age anc mandat role mois".split()
    mes = (
        "nb part loy ndiss fix com comn sea sean gr grn enq dlg int intr amd amdr amdok amdtx cosign cosr qe qer qag qo "
        "rap ppl rappels"
    ).split()
    rows = [[*(S.fiche[m][c] for c in cols), len(S.fiche[m]["loc"]), *(M[m][c] for c in mes)] for m in S.ids]
    ecrire("senateurs.json", {"cols": [*cols, "nloc", *mes], "rows": rows})
    for m in S.ids:
        x = M[m]
        ecrire(
            f"s/{m}.json",
            {
                "loc": S.fiche[m]["loc"],
                "sorts": x["sorts"],
                "diss": x["diss"][-60:][::-1],
                "adoptes": [[a, b, lois.get(c, ""), e] for a, b, c, e in sorted(x["adoptes"], reverse=True)[:25]],
                "quest": x["quest"][::-1][:40],
                "raps": sorted(x["raps"], reverse=True)[:40],
                "props": [
                    [j, D.titre(loi), ty, loi if loi in connus else ""]
                    for j, loi, ty in sorted(x["props"], reverse=True)
                ],
                "avec": [[a, n] for a, n in x["avec"].most_common(10)],
                "intm": [x["intm"][k] for k in deb["mois"]],
            },
        )
    for s in liste:
        if s["loi"] not in connus:
            s["loi"] = ""
    ecrire(
        "scrutins.json",
        {
            "cols": list(liste[0]),
            "rows": [list(s.values()) for s in liste],
            "lois": {s["loi"]: lois[s["loi"]] for s in liste if s["loi"]},
        },
    )
    ecrire("textes.json", tx)
    ecrire(
        "groupes.json",
        {
            "groupes": par_groupe(S, M, votes, A),
            "accords": votes["accords"],
            "mois": votes["mois"],
            "croise": A["croise"],
            "liens": liens(S, M, A),
        },
    )
    for c in A["influence"]["copies"]:
        c["l"] = lois.get(c["l"], "")
    for o in A["influence"]["orga"]:
        o[3] = [[a, n, j, lois.get(loi, "")] for a, n, j, loi in o[3]]
    ecrire("influence.json", A["influence"])
    ecrire("questions.json", Q)
    ecrire("debats.json", {k: v for k, v in deb.items() if k != "lois"})
    ppl = [t for t in tx if t["fam"] == "ppl" and t["orig"] == "S"]
    ecrire(
        "meta.json",
        {
            "debut": DEBUT,
            "maj": date.today().isoformat(),
            "dernier": liste[-1]["d"],
            "groupes": [[s, n, c] for s, _, n, c in GROUPES],
            "commissions": COMMISSIONS,
            "taille": [[s, sum(f["actif"] and f["g"] == s for f in S.fiche.values()), c] for s, _, _, c in GROUPES],
            "moismin": MOIS_MIN,
            "scrutins": len(liste),
            "conformes": votes["conformes"],
            "amendements": A["n"],
            "interventions": deb["n"],
            "questions": sum(Q["n"].values()),
            "qe": Q["tout"],
            "textes": len(tx),
            "serres": sum(abs(s["p"] - s["c"]) <= 10 for s in liste),
            "fix": votes["fix"],
            "ncopies": A["influence"]["ncopies"],
            "pplsenat": [sum(t["fini"] for t in ppl), len(ppl)],
            "presence": pres,
        },
    )
    print(f"{len(S.ids)} sénateurs, {len(tx)} textes, écrits dans {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
