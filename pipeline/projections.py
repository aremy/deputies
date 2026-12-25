"""Projections : quelle position chaque groupe prendrait-il, et le texte passerait-il ?

Modèle volontairement simple et vérifiable : fréquences passées des positions de chaque groupe selon
(qui propose, thème, nature du vote), lissées des plus précises vers les plus générales. Il est évalué
« à l'aveugle » : pour chaque mois testé, on n'apprend que sur les mois précédents.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np

from common import GROUPES

NG = len(GROUPES) - 1  # sans les non-inscrits


class Freq:
    def __init__(self):
        self.t = defaultdict(lambda: np.zeros(3))

    def add(self, s, P):
        for g in range(NG):
            p = P[g]
            if p:
                for key in ((g,), (g, s["aut"]), (g, s["aut"], s["kk"]), (g, s["aut"], s["kk"], s["th"])):
                    self.t[key][p - 2] += 1

    def proba(self, g, aut, kk, th=None):
        p = np.full(3, 1 / 3)
        for key, w in (((g,), 5), ((g, aut), 6), ((g, aut, kk), 8), ((g, aut, kk, th), 14)):
            c = self.t.get(key)
            if c is not None:
                p = (c + w * p) / (c.sum() + w)
        return p


def run(S, P, C):
    months = sorted({s["d"][:7] for s in S})
    usable = [j for j, s in enumerate(S) if s["aut"] and s["k"] != "censure"]
    test_months = months[-6:]
    ok, base, n = np.zeros(NG), np.zeros(NG), np.zeros(NG)
    calib = np.zeros((10, 2))
    res = [0, 0, 0]
    for mth in test_months:
        f = Freq()
        for j in usable:
            if S[j]["d"][:7] < mth:
                f.add(S[j], P[:, j])
        maj = [int(np.argmax(f.t[(g,)])) for g in range(NG)]
        for j in usable:
            s = S[j]
            if s["d"][:7] != mth:
                continue
            tot = np.zeros(3)
            for g in range(NG):
                pr = f.proba(g, s["aut"], s["kk"], s["th"])
                tot += pr * C[g, j, 2:5].sum()
                if P[g, j]:
                    n[g] += 1
                    ok[g] += np.argmax(pr) == P[g, j] - 2
                    base[g] += maj[g] == P[g, j] - 2
                    b = min(9, int(pr.max() * 10))
                    calib[b] += (np.argmax(pr) == P[g, j] - 2, 1)
            res[0] += (tot[0] > tot[1]) == s["ok"]
            res[1] += not s["ok"]
            res[2] += 1
    full = Freq()
    for j in usable:
        full.add(S[j], P[:, j])
    auts = sorted({S[j]["aut"] for j in usable})
    table = {}
    for a in auts:
        for kk in ("amendement", "article", "ensemble"):
            k_ = sum(1 for j in usable if S[j]["aut"] == a and S[j]["kk"] == kk)
            if k_ >= 4:
                table[f"{a}|{kk}"] = {
                    "n": k_,
                    "p": [[round(float(x), 3) for x in full.proba(g, a, kk)] for g in range(NG)],
                }
    themes = sorted({s["th"] for s in S})
    fine = {}
    for j in usable:
        key = f"{S[j]['aut']}|{S[j]['kk']}|{S[j]['th']}"
        fine[key] = fine.get(key, 0) + 1
    fine = {
        k: {"n": v, "p": [[round(float(x), 3) for x in full.proba(g, *k.split("|"))] for g in range(NG)]}
        for k, v in fine.items()
        if v >= 12
    }
    return {
        "test": test_months,
        "table": table,
        "fine": fine,
        "themes": themes,
        "scores": [
            {
                "g": GROUPES[g][0],
                "ok": round(100 * ok[g] / max(n[g], 1), 1),
                "base": round(100 * base[g] / max(n[g], 1), 1),
                "n": int(n[g]),
            }
            for g in range(NG)
        ],
        "global": {
            "ok": round(100 * ok.sum() / n.sum(), 1),
            "base": round(100 * base.sum() / n.sum(), 1),
            "n": int(n.sum()),
            "res": round(100 * res[0] / max(res[2], 1), 1),
            "resbase": round(100 * max(res[1], res[2] - res[1]) / max(res[2], 1), 1),
            "nres": res[2],
        },
        "calib": [[i * 10, round(100 * a / b, 1), int(b)] for i, (a, b) in enumerate(calib) if b >= 20],
    }
