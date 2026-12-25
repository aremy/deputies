"""Scrutins publics : matrice député × scrutin et indicateurs dérivés."""

from __future__ import annotations

import re

import numpy as np

from common import GCODE, GROUPES, L, fold, read_json, theme
from ref import group_on, seated

# codes : 0 hors mandat, 1 absent, 2 pour, 3 contre, 4 abstention, 5 non-votant (préside, ministre…)
HORS, ABS, POUR, CONTRE, ABST, NV = range(6)
KEYS = {"pours": POUR, "contres": CONTRE, "abstentions": ABST, "nonVotants": NV, "nonVotantsVolontaires": NV}


def kind(t: str) -> str:
    t = t.lower()
    if "motion de censure" in t:
        return "censure"
    if t.startswith("la motion") or "motion de rejet" in t or "motion de renvoi" in t:
        return "motion"
    if t.startswith(("l'ensemble", "l’ensemble")) or "sur l'ensemble" in t:
        return "ensemble"
    if t.startswith("le sous-amendement") or t.startswith("les sous-amendement"):
        return "sous-amendement"
    if "amendement" in t[:22]:
        return "amendement"
    if t.startswith(("l'article", "l’article", "les articles")):
        return "article"
    return "autre"


def load(deps):
    rows = sorted((r["scrutin"] for r in read_json("scrutins.zip")), key=lambda s: int(s["numero"]))
    ids = sorted(deps, key=lambda u: (fold(deps[u]["nom"]), fold(deps[u]["prenom"])))
    ix = {u: i for i, u in enumerate(ids)}
    n, m = len(ids), len(rows)
    V = np.zeros((n, m), np.uint8)
    D = np.zeros((n, m), bool)  # vote par délégation
    G = np.full((n, m), GCODE["NI"], np.int8)
    fix = []  # mises au point : (député, scrutin, vote déclaré après coup)
    S = []
    dates = [s["dateScrutin"] for s in rows]
    uniq = sorted(set(dates))
    dcol = np.array([uniq.index(x) for x in dates])
    for u, i in ix.items():
        sit = np.array([seated(deps[u], x) for x in uniq])
        grp = np.array([GCODE[group_on(deps[u], x)] for x in uniq], np.int8)
        V[i] = np.where(sit[dcol], ABS, HORS)
        G[i] = grp[dcol]
    for j, s in enumerate(rows):
        t = s["titre"].strip()
        k = kind(t)
        for grp in L(s["ventilationVotes"]["organe"]["groupes"]["groupe"]):
            dn = grp["vote"]["decompteNominatif"] or {}
            for key, code in KEYS.items():
                for q in L(dn.get(key)):
                    for v in L(q.get("votant")) if isinstance(q, dict) else []:
                        i = ix.get(v["acteurRef"])
                        if i is not None:
                            V[i, j] = code
                            D[i, j] = v.get("parDelegation") == "true"
        for key, code in KEYS.items():
            for q in L((s.get("miseAuPoint") or {}).get(key)):
                for v in L(q.get("votant")) if isinstance(q, dict) else []:
                    i = ix.get(v["acteurRef"])
                    if i is not None:
                        fix.append((i, j, code))
        dec = s["syntheseVote"]["decompte"]
        dos = (s.get("objet") or {}).get("dossierLegislatif") or {}
        m_ = re.search(r"(?:de la |du |de l'|d'une |d'un |la |le )?((?:proposition|projet) de .*)$", t)
        texte = dos.get("libelle") or (m_.group(1) if m_ else "")
        S.append(
            {
                "n": int(s["numero"]),
                "d": s["dateScrutin"],
                "t": t[0].upper() + t[1:],
                "k": k,
                "p": int(dec["pour"]),
                "c": int(dec["contre"]),
                "a": int(dec["abstentions"]),
                "req": int(s["syntheseVote"]["nbrSuffragesRequis"] or 0),
                "ok": s["sort"]["code"] == "adopté",
                "dos": dos.get("dossierRef"),
                "texte": texte,
                "th": theme(texte or t),
                "ty": s["typeVote"]["codeTypeVote"],
                "seance": s.get("seanceRef"),
                "dem": sorted({g for a in L((s.get("demandeur") or {}).get("texte")) for g in demandeurs(a)}),
            }
        )
    # Motions de censure : seuls les « pour » sont recensés, ne pas voter n'est pas une absence.
    moc = [j for j, s in enumerate(S) if s["ty"] == "MOC"]
    for j in moc:
        V[(V[:, j] == ABS), j] = NV
    return ids, ix, S, V, D, G, fix


NOMS = [
    ("rassemblement national", "RN"),
    ("france insoumise", "LFI"),
    ("ensemble pour", "EPR"),
    ("socialistes", "SOC"),
    ("droite republicaine", "DR"),
    ("ecologiste", "ECO"),
    ("horizons", "HOR"),
    ("union des droites", "UDR"),
    ('"udr"', "UDR"),
    ("a droite", "UDR"),
    ("libertes, independants", "LIOT"),
    ("les democrates", "DEM"),
    ("gauche democrate", "GDR"),
]


def demandeurs(txt: str):
    f = fold(txt)
    return [g for k, g in NOMS if k in f]


def group_positions(V, G):
    """Position majoritaire (0 aucune, 2/3/4) et comptes par groupe et scrutin."""
    ng, m = len(GROUPES), V.shape[1]
    C = np.zeros((ng, m, 6), np.int32)
    for g in range(ng):
        for c in range(6):
            C[g, :, c] = ((G == g) & (V == c)).sum(0)
    x = C[:, :, 2:5]
    top = x.max(2)
    P = np.where(top > 0, x.argmax(2) + 2, 0)
    tie = (x == top[:, :, None]).sum(2) > 1
    P[tie] = 0
    P[GCODE["NI"]] = 0  # les non-inscrits n'ont pas de ligne commune
    return P, C


def similarity(V, min_common=150):
    """Taux d'accord entre députés sur les scrutins où les deux se sont exprimés."""
    X = [(V == c).astype(np.float32) for c in (2, 3, 4)]
    E = np.sum(X, axis=0)
    common = E @ E.T
    same = np.sum([x @ x.T for x in X], axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        A = np.where(common >= min_common, same / common, np.nan)
    np.fill_diagonal(A, np.nan)
    return A, common


def pca(V, G, keep):
    """Carte des votes : deux premiers axes d'une ACP sur les votes centrés."""
    X = np.where(V == 2, 1.0, np.where(V == 3, -1.0, 0.0))
    M = (V >= 2) & (V <= 4)
    cols = M[keep].sum(0) > 60
    X, M = X[keep][:, cols], M[keep][:, cols]
    mean = (X * M).sum(0) / np.maximum(M.sum(0), 1)
    Z = np.where(M, X - mean, 0)
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    # Les absents sont tirés vers zéro : on compense par le taux d'expression.
    pres = np.maximum(M.mean(1), 0.05)
    xy = U[:, :2] * s[:2] / pres[:, None]
    g = G[keep, -1]
    if xy[g == GCODE["RN"], 0].mean() < xy[g == GCODE["LFI"], 0].mean():
        xy[:, 0] *= -1
    if xy[g == GCODE["EPR"], 1].mean() < 0:
        xy[:, 1] *= -1
    xy /= np.percentile(np.abs(xy), 99, axis=0)
    var = (s**2 / (s**2).sum())[:2]
    return np.clip(xy, -1.15, 1.15), var


def verify(S, V):
    """Garde-fou : nos totaux nominatifs doivent retrouver les totaux officiels de chaque scrutin."""
    diff = 0
    for j, s in enumerate(S):
        n = [int((V[:, j] == c).sum()) for c in (POUR, CONTRE, ABST)]
        if n != [s["p"], s["c"], s["a"]]:
            diff += 1
            if diff <= 5:
                print("   écart avec le total officiel, scrutin", s["n"], s["d"], n, [s["p"], s["c"], s["a"]])
    print(f"   contrôle : {len(S) - diff} scrutins sur {len(S)} conformes aux totaux officiels", flush=True)
    if diff > len(S) * 0.02:
        raise SystemExit("Trop d'écarts avec les totaux officiels : publication interrompue.")
