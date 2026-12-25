"""Commissions (présences pointées) et questions au gouvernement / écrites / orales."""

from __future__ import annotations

import re
import zlib
from collections import Counter, defaultdict
from datetime import date
from itertools import pairwise

from common import L, d, fold, gcode, nil, read_json, text
from ref import seated


def commissions(deps, organes):
    per = {u: {"p": 0, "a": 0, "e": 0} for u in deps}
    mois = defaultdict(lambda: [0, 0, 0])
    par_org = defaultdict(lambda: [0, 0, 0, 0])
    jours = defaultdict(set)  # député → jours où il est pointé présent
    seances = {}
    for r in read_json("agenda.zip"):
        r = r["reunion"]
        t, etat = r["@xsi:type"], r["cycleDeVie"]["etat"]
        day = d(r["timeStampDebut"])
        if t == "seance_type":
            if etat == "Confirmé":
                seances[r["uid"]] = day
            continue
        if etat in ("Annulé", "Supprimé"):
            continue
        parts = L(((r.get("participants") or {}).get("participantsInternes") or {}).get("participantInterne"))
        if not parts or not day:
            continue
        o = organes.get(r.get("organeReuniRef") or "", {})
        permanent = o.get("codeType") == "COMPER"
        po = par_org[o.get("libelleAbrege") or o.get("libelle") or "?"]
        po[3] += 1
        for x in parts:
            u = x["acteurRef"]
            if u not in deps or not seated(deps[u], day):
                continue
            k = {"présent": 0, "absent": 1, "excusé": 2}[x["presence"]]
            if k == 0:
                jours[u].add(day)
            if permanent:
                per[u]["pae"[k]] += 1
                mois[day[:7]][k] += 1
            po[k] += 1
    return per, mois, par_org, jours, seances


def shingles(t: str, k: int = 7):
    w = re.findall(r"[a-z0-9]+", fold(t))
    return {zlib.crc32(" ".join(w[i : i + k]).encode()) for i in range(0, max(1, len(w) - k + 1))}


def clusters(docs: dict[str, set], seuil: float = 0.55, sketch: int = 24):
    """Regroupe les textes quasi identiques (Jaccard ≥ seuil sur 7-grammes de mots)."""
    idx = defaultdict(list)
    for k, s in docs.items():
        for h in sorted(s)[:sketch]:
            idx[h].append(k)
    parent = {k: k for k in docs}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    seen = set()
    for ks in idx.values():
        if 1 < len(ks) < 400:
            a = ks[0]
            for prev, b in pairwise(ks):
                for x, y in ((prev, b), (a, b)):
                    if x == y or (x, y) in seen:
                        continue
                    seen.add((x, y))
                    if find(x) != find(y):
                        i = len(docs[x] & docs[y])
                        if i / (len(docs[x]) + len(docs[y]) - i) >= seuil:
                            parent[find(y)] = find(x)
    out = defaultdict(list)
    for k in docs:
        out[find(k)].append(k)
    return [v for v in out.values() if len(v) > 1]


def questions(deps, today: date):
    per = {u: {"qe": 0, "qag": 0, "qosd": 0, "rep": 0} for u in deps}
    themes = {u: Counter() for u in deps}
    minis = defaultdict(lambda: {"n": 0, "rep": 0, "delais": [], "attente": []})
    rubriques = Counter()
    docs, info, listes = {}, {}, defaultdict(list)
    for key, f in (("qe", "qe.zip"), ("qag", "qag.zip"), ("qosd", "qosd.zip")):
        for r in read_json(f):
            q = r["question"]
            u = q["auteur"]["identite"]["acteurRef"]
            if u in per:
                per[u][key] += 1
            rub = ((q.get("indexationAN") or {}).get("rubrique")) or "divers"
            rubriques[rub] += 1
            if u in themes:
                themes[u][rub] += 1
            tq = L((q.get("textesQuestion") or {}).get("texteQuestion"))
            dq = d(((tq[0] if tq else {}).get("infoJO") or {}).get("dateJO"))
            obj = text(
                " ".join(
                    str(x)
                    for x in L(((q.get("indexationAN") or {}).get("analyses") or {}).get("analyse"))
                    if isinstance(x, str)
                )
            )
            rep = L((q.get("textesReponse") or {}).get("texteReponse"))
            dr = d(((rep[0] if rep else {}).get("infoJO") or {}).get("dateJO"))
            if key != "qe" or not dq:
                if u in per and dq:
                    listes[u].append([key, int(q["identifiant"]["numero"]), dq, obj[:140], None])
                continue
            m = minis[(q.get("minInt") or {}).get("abrege") or "?"]
            m["n"] += 1
            delai = None
            if dr:
                delai = (date.fromisoformat(dr) - date.fromisoformat(dq)).days
                m["rep"] += 1
                m["delais"].append(delai)
                if u in per:
                    per[u]["rep"] += 1
            elif not nil((q.get("cloture") or {}).get("codeCloture")):
                m["attente"].append((today - date.fromisoformat(dq)).days)
            if u in per:
                listes[u].append([key, int(q["identifiant"]["numero"]), dq, obj[:140], delai])
            corps = re.sub(r"^.{0,400}?\bsur\b", "", text(tq[0].get("texte")), count=1)
            sh = shingles(corps)
            if len(sh) > 60:
                docs[q["uid"]] = sh
                info[q["uid"]] = (
                    u,
                    int(q["identifiant"]["numero"]),
                    dq,
                    obj[:160],
                    (q.get("minInt") or {}).get("abrege"),
                    gcode((q["auteur"].get("groupe") or {}).get("abrege")),
                )
    copies = []
    for c in clusters(docs):
        aut = {info[k][0] for k in c}
        if len(aut) > 1:
            c.sort(key=lambda k: (info[k][2], info[k][1]))
            copies.append([info[k] for k in c])
    copies.sort(key=lambda c: -len({x[0] for x in c}))
    return per, themes, minis, rubriques, copies, listes
