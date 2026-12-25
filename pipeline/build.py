"""Assemble tous les indicateurs et écrit les JSON servis par le site statique."""

from __future__ import annotations

import re
import time
from collections import Counter, defaultdict
from datetime import UTC, date, datetime

import numpy as np

import activite
import amendements
import debats
import dossiers
import hatvp
import projections
import ref
import votes
from common import GCODE, GROUPES, THEMES, fold, pct, write

T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:5.0f}s]", *a, flush=True)


def main():
    today = date.today()
    organes = ref.load_organes()
    deps, noms = ref.load_deputes(organes, today)
    deports = ref.load_deports()
    ids, ix, S, V, D, G, fix = votes.load(deps)
    N, M = V.shape
    votes.verify(S, V)
    P, C = votes.group_positions(V, G)
    NI = GCODE["NI"]
    actif = np.array([deps[u]["actif"] for u in ids])
    log("scrutins", V.shape)

    # ---------- dossiers & amendements
    dos, props = dossiers.load()
    am = amendements.load()
    log("amendements", len(am))
    A = {u: Counter() for u in ids}
    irr = Counter()
    src_n, src_g, src_ex, src_dep = Counter(), defaultdict(Counter), defaultdict(list), defaultdict(set)
    dep_src = defaultdict(Counter)
    by_key, by_day = defaultdict(list), defaultdict(list)
    am_dos = defaultdict(Counter)
    g_sort = np.zeros((len(GROUPES), len(amendements.SORTS)), int)
    mois_am = Counter()
    for r in am:
        uid, dd, seance, num, _typ, aut, co, depot, dsort, sort, why, src, _exp, _ = r
        if seance and num:
            nn = re.sub(r"\D", "", num)
            by_key[dd, nn].append(r)
            by_day[dsort, nn].append(r)
        if depot:
            mois_am[depot[:7]] += 1
        am_dos[dd]["n"] += 1
        am_dos[dd][sort] += 1
        for c in co:
            if c in A:
                A[c]["cosign"] += 1
        if aut in A:
            a = A[aut]
            a["n"] += 1
            a[sort] += 1
            g = ref.group_on(deps[aut], depot or "2024-07-20")
            g_sort[GCODE[g], amendements.SORTS.index(sort)] += 1
            am_dos[dd]["g:" + g] += 1
            if why:
                irr[why] += 1
            k = amendements.canon(src) if src else None
            if k:
                src_n[k] += 1
                src_g[k][g] += 1
                src_dep[k].add(aut)
                dep_src[aut][k] += 1
                if len(src_ex[k]) < 6:
                    src_ex[k].append([aut, uid, src[:110], sort])

    # Même organisation écrite avec des majuscules différentes : on garde la graphie la plus fréquente
    forme = {}
    for k, _ in src_n.most_common():
        b = forme.setdefault(fold(k), k)
        if b != k:
            src_n[b] += src_n.pop(k)
            src_g[b] += src_g.pop(k)
            src_dep[b] |= src_dep.pop(k)
            src_ex[b] += src_ex.pop(k)
            for c in dep_src.values():
                if k in c:
                    c[b] += c.pop(k)

    # Rattache chaque scrutin d'amendement à son texte pour connaître auteur et cosignataires
    lien = {}
    for j, s in enumerate(S):
        s["kk"] = {
            "sous-amendement": "amendement",
            "amendement": "amendement",
            "article": "article",
            "ensemble": "ensemble",
        }.get(s["k"], "autre")
        s["aut"] = None
        if s["kk"] == "amendement":
            m = re.search(r"n°\s*(?:de )?(\d+)", s["t"])
            if m:
                # Le dossier manque dans près d'un scrutin sur deux : on retombe sur date + numéro + nom de l'auteur.
                cand = [r for r in by_key.get((s["dos"], m.group(1)), []) if not r[8] or r[8] == s["d"]] or by_day.get(
                    (s["d"], m.group(1)), []
                )
                f = fold(s["t"])
                cand = [
                    r
                    for r in cand
                    if (r[5] in noms and fold(noms[r[5]].split(" ", 1)[1]).split(" ")[-1] in f)
                    or (r[4] == "Gouvernement" and "gouvernement" in f)
                ]
                if len(cand) >= 1:
                    lien[j] = cand[0]
                    s["am"] = cand[0][0]
                    if not s["dos"] and cand[0][1] in dos:
                        s["dos"] = cand[0][1]
                        s["texte"] = dos[s["dos"]]["t"]
            if re.search(r"du Gouvernement", s["t"][:90]):
                s["aut"] = "GOUV"
            elif j in lien and lien[j][5] in deps:
                s["aut"] = ref.group_on(deps[lien[j][5]], s["d"])
                s["ad"] = ix[lien[j][5]]
        elif s["kk"] in ("article", "ensemble"):
            if re.search(r"projet de (loi|r)", s["t"]):
                s["aut"] = "GOUV"
            elif s["dos"] in dos:
                ini = [u for u in dos[s["dos"]]["ini"] if u in deps]
                if ini:
                    s["aut"] = ref.group_on(deps[ini[0]], s["d"])
    log("scrutins rattachés à un amendement", len(lien), "auteur connu", sum(1 for s in S if s["aut"]))

    # Contradictions : signer un amendement, puis voter contre
    contra, abs_own, own_total = defaultdict(list), Counter(), Counter()
    for j, r in lien.items():
        for u in [r[5]] + r[6]:
            i = ix.get(u)
            if i is None or V[i, j] == 0:
                continue
            if V[i, j] == votes.CONTRE:
                contra[u].append([S[j]["n"], u == r[5]])
            if u == r[5]:
                own_total[u] += 1
                abs_own[u] += V[i, j] == votes.ABS

    # ---------- réseau de cosignatures (amendements + propositions)
    sets = [([ix[u] for u in {r[5], *r[6]} if u in ix], r[7]) for r in am]
    sets += [([ix[u] for u in {*p["aut"], *p["co"]} if u in ix], p["d"]) for p in props]
    sets = [s for s in sets if len(s[0]) > 1 and s[1]]
    CO = np.zeros((N, N), np.float32)
    # CX : cosignatures entre groupes différents AU MOMENT de la signature. Sans cela, un député
    # qui change de groupe passerait pour le grand complice de ses anciens collègues.
    CX = np.zeros((N, N), np.float32)
    cog = np.zeros((len(GROUPES), len(GROUPES)), np.int64)
    gday = {}

    def groups_on(day):
        if day not in gday:
            gday[day] = np.array([GCODE[ref.group_on(deps[u], day)] for u in ids])
        return gday[day]

    for k in range(0, len(sets), 4000):
        part = sets[k : k + 4000]
        B = np.zeros((N, len(part)), np.float32)
        W = np.full((N, len(part)), -1, np.int8)
        for c, (s, day) in enumerate(part):
            B[s, c] = 1
            W[s, c] = groups_on(day)[s]
        prod = B @ B.T
        CO += prod
        CX += prod
        cnt = np.stack([(W == g).sum(0) for g in range(len(GROUPES))])
        cog += cnt @ cnt.T
        for g in range(len(GROUPES)):
            Bg = (W == g).astype(np.float32)
            CX -= Bg @ Bg.T
    np.fill_diagonal(CO, 0)
    np.fill_diagonal(CX, 0)
    del sets
    log("réseau de cosignatures")

    # ---------- indicateurs de vote
    dates = np.array([s["d"] for s in S])
    ty = np.array([s["ty"] for s in S])
    kk = np.array([s["k"] for s in S])
    ok = np.array([s["ok"] for s in S])
    seat = V > 0
    # « non-votant » = préside la séance, membre du Gouvernement : ni présent ni absent, on neutralise.
    base = (V >= 1) & (V <= 4)
    expr = (V >= 2) & (V <= 4)
    sol = (ty == "SPS") | (kk == "ensemble")
    line = P[G, np.arange(M)[None, :]]
    follow = expr & (line > 0) & (G != NI)
    diss = follow & (V != line)
    gagne = ((V == 2) & ok) | ((V == 3) & ~ok)
    SIM, common = votes.similarity(V)
    xy, var = votes.pca(V, G, actif)
    XY = np.full((N, 2), np.nan)
    XY[actif] = xy
    log("similarités")

    com, _com_mois, com_org, jours_com, _seances = activite.commissions(deps, organes)
    q_per, q_th, minis, rub, q_copies, q_list = activite.questions(deps, today)
    log("questions", len(q_copies), "copies")
    DB = debats.run(deps, today)
    dper = DB["per"]
    log("débats", len(DB["seances"]))
    HV = hatvp.load()
    st_hatvp = hatvp.statuts()
    log("hatvp", len(HV))

    # Appariement HATVP : nom + prénom, sinon date de naissance + un mot du nom en commun
    hidx = {(fold(x["nom"]), fold(x["prenom"])): x for k, x in HV.items() if k[0] == "depute"}
    hborn = defaultdict(list)
    for k, x in HV.items():
        if k[0] == "depute":
            hborn[x["ne"]].append(x)

    def find_h(p, idx, born):
        x = idx.get((fold(p["nom"]), fold(p["prenom"])))
        if x and (not p["ne"] or not x["ne"] or x["ne"] == p["ne"]):
            return x
        toks = set(fold(p["nom"]).split()) | set(fold(p["prenom"]).split())
        for y in born.get(p["ne"], []):
            if len((set(fold(y["nom"]).split()) | set(fold(y["prenom"]).split())) & toks) >= 1:
                return y
        return x if x and not p["ne"] else None

    # ---------- jours d'activité : au moins une trace physique (vote sans délégation, parole, commission)
    udays = sorted(set(dates))
    dix = {x: k for k, x in enumerate(udays)}
    dj = np.array([dix[x] for x in dates])
    phys = expr & ~D
    act_day = np.zeros((N, len(udays)), bool)
    for k in range(len(udays)):
        act_day[:, k] = phys[:, dj == k].any(1)
    seat_day = np.zeros_like(act_day)
    for k in range(len(udays)):
        seat_day[:, k] = seat[:, dj == k].any(1)
    for i, u in enumerate(ids):
        for x in dper[u]["jours"] | jours_com.get(u, set()):
            if x in dix:
                act_day[i, dix[x]] = True
    act_day &= seat_day

    prop_a, prop_c = Counter(), Counter()
    prop_l = defaultdict(list)
    for p in props:
        for u in p["aut"]:
            prop_a[u] += 1
            prop_l[u].append(p)
        for u in p["co"]:
            prop_c[u] += 1
    promu = Counter(u for x in dos.values() if x["promu"] for u in x["ini"])

    fx = Counter(i for i, *_ in fix)
    months = sorted({x[:7] for x in udays})
    mcol = np.array([months.index(x[:7]) for x in dates])

    # ---------- table principale
    rows = []
    for i, u in enumerate(ids):
        x = deps[u]
        b, e = base[i], expr[i]
        nb = int(b.sum())
        ne = int(e.sum())
        sb = b & sol
        a, q, dd = A[u], q_per[u], dper[u]
        c = com[u]
        nc = c["p"] + c["a"] + c["e"]
        lex = dd["lex"]
        k1000 = dd["mots"] / 1000
        h = find_h(x, hidx, hborn)
        rows.append(
            {
                "id": u,
                "i": i,
                "n": x["n"],
                "nom": x["nom"],
                "civ": x["civ"],
                "g": x["g"],
                "actif": x["actif"],
                "dep": x["dep"],
                "ndep": x["ndep"],
                "circo": x["circo"],
                "region": x["region"],
                "age": x["age"],
                "csp": x["csp"],
                "prof": x["prof"],
                "legs": len(x["legs"]),
                "anc": x["anciennete"],
                "du": x["du"],
                "au": x["au"],
                "nb": nb,
                "ne": ne,
                "part": pct(ne, nb),
                "sol": pct(int((e & sol).sum()), int(sb.sum())),
                "nsol": int(sb.sum()),
                "deleg": pct(int((D[i] & e).sum()), ne),
                "abst": pct(int((V[i] == 4).sum()), ne),
                "pour": pct(int((V[i] == 2).sum()), ne),
                "loy": pct(int(follow[i].sum() - diss[i].sum()), int(follow[i].sum()))
                if follow[i].sum() >= 50
                else None,
                "ndiss": int(diss[i].sum()),
                "gagne": pct(int(gagne[i].sum()), int(((V[i] == 2) | (V[i] == 3)).sum())),
                "jours": pct(int(act_day[i].sum()), int(seat_day[i].sum())),
                "nj": int(seat_day[i].sum()),
                "com": pct(c["p"], nc),
                "comexc": pct(c["e"], nc),
                "nc": nc,
                "fix": fx[i],
                "mots": dd["mots"],
                "min": round(dd["sec"] / 60),
                "prises": dd["prises"],
                "inter": dd["inter"],
                "subies": dd["subies"],
                "appl": dd["appl"],
                "applx": sum(dd["appl_autres"].values()),
                "rires": dd["rires"],
                "excl": dd["excl"],
                "rappels": dd["rappels"],
                "long": dd["long"][0],
                "host": round(lex["hostile"] / k1000, 2) if k1000 >= 3 else None,
                "court": round(lex["courtois"] / k1000, 2) if k1000 >= 3 else None,
                "alarm": round(lex["alarmiste"] / k1000, 2) if k1000 >= 3 else None,
                "amd": a["n"],
                "amdok": a["adopte"],
                "amdtx": pct(a["adopte"], a["adopte"] + a["rejete"]) if a["adopte"] + a["rejete"] >= 10 else None,
                "nonsout": a["nonsoutenu"],
                "irrec": a["irrecevable"],
                "cosign": a["cosign"],
                "qe": q["qe"],
                "qag": q["qag"],
                "qosd": q["qosd"],
                "ppl": prop_a[u],
                "pplc": prop_c[u],
                "promu": promu[u],
                "contra": len(contra[u]),
                "absown": abs_own[u],
                "own": own_total[u],
                "parts": h["total_parts"] if h else None,
                "nparts": len(h["parts"]) if h else None,
                "rev": (h["rev"].get(str(today.year - 1)) or h["rev"].get(str(today.year - 2)) or 0) if h else None,
                "hat": bool(h),
                "ncote": len(h["cote"]) if h else None,
                "x": None if np.isnan(XY[i, 0]) else round(float(XY[i, 0]), 3),
                "y": None if np.isnan(XY[i, 1]) else round(float(XY[i, 1]), 3),
                "role": role(x),
                "ngr": len({g["g"] for g in x["groupes"] if g["g"] != "NI"}),
                "place": x["place"],
            }
        )
    R = {r["id"]: r for r in rows}
    write("deputes.json", {"cols": list(rows[0]), "rows": [list(r.values()) for r in rows]})
    log("table des députés")

    # ---------- liens entre groupes
    ng = len(GROUPES)

    def accord(mask):
        out = []
        for a in range(ng):
            line_ = []
            for b in range(ng):
                m = mask & (P[a] > 0) & (P[b] > 0)
                line_.append([pct(int((P[a, m] == P[b, m]).sum()), int(m.sum())), int(m.sum())])
            out.append(line_)
        return out

    th = np.array([s["th"] for s in S])
    accords = {"tout": accord(np.ones(M, bool)), "ensemble": accord(kk == "ensemble")}
    for t, _ in THEMES:
        if (th == t).sum() >= 60:
            accords[t] = accord(th == t)
    amois = {
        m: [[c[0] for c in ligne] for ligne in accord(mcol == k)]
        for k, m in enumerate(months)
        if (mcol == k).sum() >= 25
    }
    gstat = []
    dem_n, dem_abs = Counter(), defaultdict(list)
    for j, s in enumerate(S):
        if len(s["dem"]) == 1:
            g = s["dem"][0]
            tot = C[GCODE[g], j, 1:5].sum()
            if tot:
                dem_n[g] += 1
                dem_abs[g].append(C[GCODE[g], j, 2:5].sum() / tot)
    # Défaites évitables : le groupe aurait renversé le résultat à lui seul en étant au complet
    p_, c_ = np.array([s["p"] for s in S]), np.array([s["c"] for s in S])
    rate = defaultdict(list)
    for g in range(ng - 1):
        absn = C[g, :, 1]
        lost_for = (P[g] == 2) & ~ok & (p_ + absn > c_) & (kk != "censure") & (kk != "ensemble")
        lost_con = (P[g] == 3) & ok & (c_ + absn >= p_) & (kk != "censure") & (kk != "ensemble")
        rate[g] = np.nonzero(lost_for | lost_con)[0].tolist()
    apar = {"appl": DB["applaud"], "excl": DB["exclam"], "inter": DB["inter_g"]}
    tot_words = sum(DB["gwords"], Counter())
    propres = (
        {w for x in deps.values() for w in fold(x["nom"]).split() + fold(x["prenom"]).split()}
        | {fold(noms[u]).split()[-1] for u in noms}
        | {
            "gdr",
            "lfi",
            "ecos",
            "soc",
            "liot",
            "dem",
            "epr",
            "hor",
            "udr",
            "nfp",
            "rassemblement",
            "national",
            "horizons",
            "independants",
            "socialistes",
            "socialiste",
            "apparentes",
            "democrates",
            "democrate",
            "republicaine",
            "republicain",
            "ecologiste",
            "ecologistes",
            "ensemble",
            "republique",
            "insoumise",
            "insoumis",
            "droites",
            "votera",
            "social",
            "communistes",
            "jean",
            "luc",
            "examine",
            "titre",
            "personnel",
        }
    )
    for g in range(ng):
        gi = [r for r in rows if r["g"] == GROUPES[g][0] and r["actif"]]
        e = C[g, :, 2:5].sum(1)
        coh = np.where(e >= 3, C[g, :, 2:5].max(1) / np.maximum(e, 1), np.nan)
        cm = [
            None
            if (mcol == k).sum() < 25 or np.isnan(coh[mcol == k]).all()
            else round(100 * float(np.nanmean(coh[mcol == k])), 1)
            for k in range(len(months))
        ]
        tot = C[g, :, 1:5].sum(1)
        pm = [pct(int(e[mcol == k].sum()), int(tot[mcol == k].sum())) for k in range(len(months))]
        gm = max(1, DB["gmot"][g])
        gd = {
            "g": GROUPES[g][0],
            "n": GROUPES[g][1],
            "c": GROUPES[g][2],
            "membres": len(gi),
            "femmes": pct(sum(r["civ"] == "Mme" for r in gi), len(gi)),
            "age": mediane(gi, "age"),
            "anc": mediane(gi, "anc"),
            "part": pct(int(e.sum()), int(tot.sum())),
            "partsol": pct(int(e[sol].sum()), int(tot[sol].sum())),
            "jours": mediane(gi, "jours"),
            "com": mediane(gi, "com"),
            "coh": round(100 * float(np.nanmean(coh)), 1),
            "cohm": cm,
            "partm": pm,
            "deleg": pct(int(((G == g) & D & expr).sum()), int(((G == g) & expr).sum())),
            "abst": pct(int(((G == g) & (V == 4)).sum()), int(((G == g) & expr).sum())),
            "gagne": pct(int((((P[g] == 2) & ok) | ((P[g] == 3) & ~ok)).sum()), int(((P[g] == 2) | (P[g] == 3)).sum())),
            "sorts": g_sort[g].tolist(),
            "demn": dem_n[GROUPES[g][0]],
            "dempart": round(100 * float(np.mean(dem_abs[GROUPES[g][0]])), 1) if dem_abs[GROUPES[g][0]] else None,
            "rate": len(rate[g]),
            "rateex": [S[j]["n"] for j in rate[g] if S[j]["k"] in ("article", "motion", "amendement")][-8:],
            "mots": int(DB["gmot"][g]),
            "lex": {k: round(1000 * v / gm, 2) for k, v in DB["glex"][g].items()},
            "voc": [
                [DB["disp"][w], c]
                for w, c in debats.distinctive(DB["gwords"][g], tot_words - DB["gwords"][g], 60, 40)
                if w not in propres
            ][:18],
            "patri": mediane(gi, "parts"),
            "nhat": sum(1 for r in gi if r["hat"]),
            "actionnaires": sum(1 for r in gi if (r["nparts"] or 0) > 0),
        }
        gstat.append(gd)
    write(
        "groupes.json",
        {
            "groupes": gstat,
            "mois": months,
            "accords": accords,
            "accordsMois": amois,
            "appl": apar["appl"].tolist(),
            "excl": apar["excl"].tolist(),
            "inter": apar["inter"].tolist(),
            "sorts": amendements.SORTS,
        },
    )
    log("groupes")

    # ---------- paires de députés : jumeaux de vote, copinages transpartisans
    act = np.nonzero(actif)[0]
    gcur = np.array([GCODE[deps[u]["g"]] for u in ids])
    sims = SIM[np.ix_(act, act)]
    # Accord attendu entre deux groupes, pour mesurer ce qui dépasse la simple proximité politique
    exp_g = np.full((ng, ng), np.nan)
    for a in range(ng):
        for b in range(ng):
            m = sims[np.ix_(gcur[act] == a, gcur[act] == b)]
            if m.size and not np.isnan(m).all():
                exp_g[a, b] = np.nanmean(m)
    pairs = []
    exp_co = np.zeros((ng, ng))
    for a in range(ng):
        for b in range(ng):
            m = CX[np.ix_(act[gcur[act] == a], act[gcur[act] == b])]
            exp_co[a, b] = m.mean() if m.size else 0
    for x_ in range(len(act)):
        for y_ in range(x_ + 1, len(act)):
            i, j = act[x_], act[y_]
            if gcur[i] != gcur[j] and CX[i, j] >= 25:
                pairs.append((float(CX[i, j] / (exp_co[gcur[i], gcur[j]] + 8)), i, j))
    pairs.sort(reverse=True)

    def pair(i, j, **k):
        s = SIM[i, j]
        return {
            "a": ids[i],
            "b": ids[j],
            "co": int(CX[i, j] if gcur[i] != gcur[j] else CO[i, j]),
            "sim": None if np.isnan(s) else round(100 * float(s), 1),
            "nc": int(common[i, j]),
            **k,
        }

    vol = sorted(((float(CX[i, j]), i, j) for _, i, j in pairs), reverse=True)
    surprise = []
    stable = np.array([len({g["g"] for g in deps[u]["groupes"] if g["g"] != "NI"}) == 1 for u in ids])
    for x_ in range(len(act)):
        for y_ in range(x_ + 1, len(act)):
            i, j = act[x_], act[y_]
            if gcur[i] != gcur[j] and NI not in (gcur[i], gcur[j]) and common[i, j] >= 1000 and stable[i] and stable[j]:
                surprise.append((float(SIM[i, j] - exp_g[gcur[i], gcur[j]]), i, j))
    surprise.sort(reverse=True)
    jumeaux, brouille = [], []
    for x_ in range(len(act)):
        for y_ in range(x_ + 1, len(act)):
            i, j = act[x_], act[y_]
            if common[i, j] >= 1500 and gcur[i] == gcur[j] and gcur[i] != NI and stable[i] and stable[j]:
                jumeaux.append((float(SIM[i, j]), int(common[i, j]), i, j))
    jumeaux.sort(reverse=True)
    brouille = sorted(z for z in jumeaux if z[1] >= 800)[:40]

    def uniq(it, k, cap=2):
        seen, out = Counter(), []
        for *z, i, j in it:
            if seen[i] < cap and seen[j] < cap:
                seen[i] += 1
                seen[j] += 1
                out.append((z, i, j))
            if len(out) == k:
                break
        return out

    edges = {}
    for _, i, j in uniq(pairs, 170, 6) + uniq(vol, 120, 6):
        edges[i, j] = 1
    write(
        "reseau.json",
        {
            "liens": [[ids[i], ids[j], int(CX[i, j])] for i, j in edges],
            "copains": [pair(i, j, lift=round(z[0], 1)) for z, i, j in uniq(pairs, 40, 3)],
            "volume": [pair(i, j) for z, i, j in uniq(vol, 40, 3)],
            "surprise": [
                pair(i, j, plus=round(100 * z[0], 1), att=round(100 * float(exp_g[gcur[i], gcur[j]]), 1))
                for z, i, j in uniq(surprise, 40, 2)
            ],
            "jumeaux": [pair(i, j) for z, i, j in uniq(jumeaux, 25, 1)],
            "brouilles": [pair(i, j) for z, i, j in uniq(brouille, 25, 2)],
            "cog": cog.tolist(),
            "duels": [[a, b, c] for (a, b), c in DB["inter_pair"].most_common(400) if R[a]["g"] != R[b]["g"]][:40],
        },
    )
    log("réseau")

    # ---------- scrutins
    pos = ["".join(str(int(P[g, j])) for g in range(ng)) for j in range(M)]
    write(
        "scrutins.json",
        {
            "textes": (tx := sorted({s["texte"] for s in S})),
            "themes": (tl := [t for t, _ in THEMES] + ["Autres"]),
            "kinds": (kl := ["amendement", "sous-amendement", "article", "ensemble", "motion", "censure", "autre"]),
            "rows": [
                [
                    s["n"],
                    s["d"],
                    court(s),
                    kl.index(s["k"]),
                    txi[s["texte"]],
                    tl.index(s["th"]),
                    s["p"],
                    s["c"],
                    s["a"],
                    int(s["ok"]),
                    pos[j],
                    s["ty"],
                    s["aut"] or "",
                    s.get("ad", -1),
                    "".join(s["dem"][:1]) if s["dem"] else "",
                    s.get("am", ""),
                ]
                for txi in [{t: k for k, t in enumerate(tx)}]
                for j, s in enumerate(S)
            ],
        },
    )
    for k in range(0, M, 100):
        write(f"votes/{k // 100}.json", {str(S[j]["n"]): "".join(map(str, V[:, j])) for j in range(k, min(k + 100, M))})
    write("votes/groupes.json", {"ids": ids, "g": [deps[u]["g"] for u in ids]})
    log("scrutins écrits")

    # ---------- fiches
    fixd = defaultdict(list)
    for i, j, code in fix:
        fixd[i].append([S[j]["n"], int(V[i, j]), code])
    allw = tot_words
    copq = Counter()
    for c in q_copies:
        for x in {x[0] for x in c}:
            copq[x] += 1
    ranks = ranking(rows)
    coupe, coupepar = defaultdict(list), defaultdict(list)
    for (a, b), c in DB["inter_pair"].most_common():
        coupe[a].append([b, c])
        coupepar[b].append([a, c])
    for i, u in enumerate(ids):
        x, r, dd = deps[u], R[u], dper[u]
        h = find_h(x, hidx, hborn)
        s = SIM[i].copy()
        s[~actif] = np.nan
        same = gcur == gcur[i]
        dispo = ~np.isnan(s)

        def near(mask, rev, k, s=s, dispo=dispo, i=i):
            ordre = sorted(np.nonzero(mask & dispo)[0], key=lambda j: -s[j] if rev else s[j])
            return [[ids[j], round(100 * float(s[j]), 1), int(common[i, j])] for j in ordre[:k]]

        cox = CX[i].copy()
        cox[~actif] = 0
        cross = [[ids[j], int(cox[j])] for j in np.argsort(-np.where(same, 0, cox))[:6] if cox[j] >= 5 and not same[j]]
        bym = [
            [pct(int(expr[i, mcol == k].sum()), int(base[i, mcol == k].sum())), int(base[i, mcol == k].sum())]
            for k in range(len(months))
        ]
        dj_ = np.nonzero(diss[i])[0]
        dimp = sorted(dj_, key=lambda j: (-(S[j]["ty"] == "SPS") - (S[j]["k"] == "ensemble"), -j))[:12]
        byth = []
        for t, _ in THEMES:
            m = th == t
            nn = int(expr[i, m].sum())
            if nn >= 15:
                byth.append(
                    [
                        t,
                        pct(nn, int(base[i, m].sum())),
                        pct(int((V[i, m] == 2).sum()), nn),
                        pct(int((follow[i, m] & ~diss[i, m]).sum()), int(follow[i, m].sum())),
                    ]
                )
        voc = (
            [DB["disp"][w] for w, c in debats.distinctive(dd["words"], allw, 40, 6, total=True) if w not in propres][
                :16
            ]
            if dd["mots"] > 2500
            else []
        )
        st = []
        for k in ((fold(x["nom"]), fold(x["prenom"])),):
            st = [
                [z["type_document"], z["statut_publication"], z["date_depot"]] for z in st_hatvp.get(("depute", *k), [])
            ]
        write(
            f"depute/{u}.json",
            {
                "groupes": x["groupes"],
                "commissions": x["commissions"],
                "fonctions": x["fonctions"],
                "amities": x["amities"],
                "gouv": x["gouv"],
                "organismes": x["organismes"],
                "legs": x["legs"],
                "cause": x["cause_fin"],
                "hatvp_url": x["hatvp_url"] or (st_url(st_hatvp, x)),
                "ne": x["ne"],
                "periods": x["periods"],
                "mois": bym,
                "jours": "".join(
                    "0" if not seat_day[i, k] else "2" if act_day[i, k] else "1" for k in range(len(udays))
                ),
                "votes": "".join(map(str, V[i])),
                "deleg": int((D[i] & expr[i]).sum()),
                "themes": byth,
                "rangs": ranks[u],
                "diss": [[S[j]["n"], int(V[i, j]), int(line[i, j])] for j in dimp],
                "fix": sorted(fixd[i], reverse=True)[:12],
                "contra": sorted(contra[u], reverse=True)[:12],
                "proches": near(same, True, 4),
                "loin": near(same, False, 3),
                "ailleurs": near(~same & (gcur != NI), True, 5),
                "opposes": near(~same, False, 3),
                "cosign": cross,
                "am": {k: A[u][k] for k in amendements.SORTS},
                "sources": dep_src[u].most_common(8),
                "ppl": [
                    [p["t"], p["d"], (dos.get(p["dos"]) or {}).get("url"), bool((dos.get(p["dos"]) or {}).get("promu"))]
                    for p in sorted(prop_l[u], key=lambda p: p["d"] or "", reverse=True)[:12]
                ],
                "q": sorted(q_list[u], key=lambda z: z[2], reverse=True)[:12],
                "qth": q_th[u].most_common(8),
                "qcop": copq[u],
                "voc": voc,
                "tics": dd["tics"].most_common(5),
                "bancs": [z for z in dd["mots_inter"].most_common(6) if z[1] > 1],
                "long": dd["long"],
                "applx": dd["appl_autres"].most_common(6),
                "lex": {k: dd["lex"][k] for k in debats.LEX},
                "coupe": coupe[u][:4],
                "coupepar": coupepar[u][:4],
                "hatvp": pub(h) if h else None,
                "hstat": st,
                "deports": deports.get(u, []),
            },
        )
    log("fiches")

    # ---------- débats
    wl = [w for w, c in tot_words.most_common(6000) if len(w) > 3 and w not in propres][:3500]
    mlist = sorted(DB["mwords"])
    mois_mots = {}
    for m in mlist:
        rest = tot_words - DB["mwords"][m]
        mois_mots[m] = [
            [DB["disp"][w], c] for w, c in debats.distinctive(DB["mwords"][m], rest, 30, 25) if w not in propres
        ][:8]
    inv = defaultdict(list)
    for u in ids:
        for w, c in dper[u]["words"].items():
            inv[w].append((c, u))
    write(
        "mots.json",
        {
            "mois": mlist,
            "totm": [DB["mlex"][m]["mots"] for m in mlist],
            "totg": DB["gmot"].tolist(),
            "mots": [
                [
                    DB["disp"][w],
                    [DB["gwords"][g][w] for g in range(ng)],
                    [DB["mwords"][m][w] for m in mlist],
                    [[u, c] for c, u in sorted(inv[w], reverse=True)[:5]],
                ]
                for w in wl
            ],
        },
    )
    tics = Counter()
    ticw = defaultdict(list)
    for u in ids:
        for t, c in dper[u]["tics"].items():
            tics[t] += c
            ticw[t].append((c, u))
    vides = []
    for u, day, s, uid in DB["vides"]:
        if R[u]["part"] is not None:
            vides.append([u, day, s, R[u]["part"], R[u]["jours"], uid])
    write(
        "debats.json",
        {
            "mois": mlist,
            "ton": [{k: round(1000 * DB["mlex"][m][k] / DB["mlex"][m]["mots"], 2) for k in debats.LEX} for m in mlist],
            "motsMois": mois_mots,
            "tics": [[t, c, [[u, n] for n, u in sorted(ticw[t], reverse=True)[:5]]] for t, c in tics.most_common()],
            "vides": vides[::-1][:40],
            "seances": [
                [
                    s["d"],
                    s.get("mots", 0),
                    s.get("inter", 0),
                    s.get("applaudissements", 0),
                    s.get("exclamations", 0),
                    s.get("rires", 0),
                    s.get("rappels", 0),
                ]
                for s in DB["seances"]
            ],
            "perles": [[u, day, s, uid] for u, day, s, uid in DB["perles"] if u][-600:],
            "lex": debats.LEX,
        },
    )
    log("vocabulaire")

    # ---------- amendements : influence et copier-coller
    cl = amendements.copies(am)
    cop, gcop = [], Counter()
    for c in cl:
        gs = Counter(ref.group_on(deps[am[i][5]], am[i][7] or "2024-07-20") for i in c if am[i][5] in deps)
        auts = {am[i][5] for i in c}
        for a in gs:
            for b in gs:
                if a < b:
                    gcop[a, b] += 1
        if len(gs) >= 3:
            c.sort(key=lambda i: am[i][7] or "")
            cop.append(
                {
                    "n": len(c),
                    "a": len(auts),
                    "g": gs.most_common(),
                    "d": am[c[0]][7],
                    "dos": (dos.get(am[c[0]][1]) or {}).get("t"),
                    "e": am[c[0]][12],
                    "src": next((am[i][11] for i in c if am[i][11]), None),
                    "ex": [[am[i][5], am[i][0], am[i][9]] for i in c[:12]],
                    "ok": sum(am[i][9] == "adopte" for i in c),
                }
            )
    cop.sort(key=lambda z: (-len(z["g"]), -z["a"]))
    write(
        "influence.json",
        {
            "sources": [
                {"n": k, "c": c, "g": src_g[k].most_common(), "nd": len(src_dep[k]), "ex": src_ex[k]}
                for k, c in src_n.most_common(160)
                if len(src_dep[k]) >= 3
            ],
            "nsrc": sum(src_n.values()),
            "copies": cop[:80],
            "ncop": len(cl),
            "ncop3": len(cop),
            "gcop": [[a, b, c] for (a, b), c in gcop.most_common()],
            "questions": [
                {
                    "n": len(c),
                    "a": len({z[0] for z in c}),
                    "g": Counter(z[5] for z in {(z[0], z[5]): z for z in c}.values()).most_common(),
                    "t": c[0][3],
                    "m": c[0][4],
                    "d": [c[0][2], c[-1][2]],
                    "ex": [[z[0], z[1]] for z in c[:30]],
                }
                for c in q_copies[:60]
            ],
            "nq": len(q_copies),
            "irr": irr.most_common(8),
            "nam": len(am),
            "sorts": Counter(r[9] for r in am),
            "mois": sorted(mois_am.items()),
        },
    )
    log("copies", len(cl), len(cop))
    write(
        "ministeres.json",
        [
            {
                "n": k,
                "q": m["n"],
                "rep": m["rep"],
                "med": int(np.median(m["delais"])) if m["delais"] else None,
                "tard": pct(sum(x > 61 for x in m["delais"]), len(m["delais"])),
                "att": len(m["attente"]),
                "attmax": max(m["attente"], default=None),
            }
            for k, m in sorted(minis.items(), key=lambda z: -z[1]["n"])
            if m["n"] >= 25
        ],
    )
    write("commissions.json", [[k, *v] for k, v in sorted(com_org.items(), key=lambda z: -z[1][3]) if v[3] >= 5])

    # ---------- textes
    sd = defaultdict(list)
    for s in S:
        if s["dos"]:
            sd[s["dos"]].append(s["n"])
    tx_ = []
    for k, x in dos.items():
        a = am_dos.get(k, {})
        if a.get("n", 0) >= 5 or sd.get(k):
            fin = [s for s in S if s["dos"] == k and s["k"] == "ensemble"]
            tx_.append(
                [
                    k,
                    x["t"],
                    x["url"],
                    x["proc"],
                    x["th"],
                    x["du"],
                    x["au"],
                    x["promu"],
                    a.get("n", 0),
                    a.get("adopte", 0),
                    a.get("rejete", 0),
                    len(sd.get(k, [])),
                    x["ini"][0] if x["ini"] and x["ini"][0] in deps else None,
                    [[g, a.get("g:" + g, 0)] for g, *_ in GROUPES if a.get("g:" + g)],
                    fin[-1]["n"] if fin else None,
                ]
            )
    tx_.sort(key=lambda z: -z[8])
    write("textes.json", tx_)

    # ---------- HATVP (députés + sénateurs)
    sen = hatvp.senateurs()
    sidx = {(fold(x["nom"]), fold(x["prenom"])): x for k, x in HV.items() if k[0] == "senateur"}
    sborn = defaultdict(list)
    for k, x in HV.items():
        if k[0] == "senateur":
            sborn[x["ne"]].append(x)
    parl = []
    cote = defaultdict(list)
    for r in rows:
        if r["actif"]:
            h = find_h(deps[r["id"]], hidx, hborn)
            if h:
                parl.append(carte(h, r["id"], r["n"], r["g"], "D"))
                for c in h["cote"]:
                    cote[c].append([r["id"], r["n"], r["g"]])
    so = []
    for p in sen:
        h = find_h(p, sidx, sborn)
        n = f"{p['prenom']} {p['nom']}"
        so.append([p["id"], n, p["g"], p["dep"], p["com"], p["prof"], bool(h)])
        if h:
            parl.append(carte(h, "S" + p["id"], n, p["g"], "S"))
            write(f"senateur/{p['id']}.json", {**p, "hatvp": pub(h)})
            for c in h["cote"]:
                cote[c].append(["S" + p["id"], n, p["g"]])
    write("hatvp.json", {"parl": parl, "cote": sorted(cote.items(), key=lambda z: -len(z[1])), "senateurs": so})
    log("hatvp", len(parl))

    # ---------- projections
    proj = projections.run(S, P, C)
    last = [j for j, s in enumerate(S) if s["k"] != "censure"]
    tir = {}
    for name, mask in (("ensemble", sol), ("courant", ~sol)):
        js = [j for j in last if mask[j]][-300:]
        tir[name] = [
            [
                [
                    int(C[g, j, 1:5].sum() and round(100 * C[g, j, 2:5].sum() / C[g, j, 1:5].sum())),
                    int(C[g, j, 2:5].max() / max(1, C[g, j, 2:5].sum()) * 100),
                ]
                for g in range(ng)
            ]
            for j in js
        ]
    proj["tirages"] = tir
    proj["sieges"] = [int((actif & (gcur == g)).sum()) for g in range(ng)]
    write("projections.json", proj)
    log("projections", proj["global"])

    # ---------- méta
    now = datetime.now(UTC).isoformat(timespec="minutes")
    serre = sum(1 for s in S if s["k"] != "censure" and abs(s["p"] - s["c"]) <= 3)
    a_, b_ = GCODE["LFI"], GCODE["RN"]
    m_ = (P[a_] > 0) & (P[b_] > 0)
    write(
        "meta.json",
        {
            "maj": now,
            "dernier": S[-1]["d"],
            "legislature": 17,
            "groupes": [[g, n, c, int((actif & (gcur == k)).sum())] for k, (g, n, c) in enumerate(GROUPES)],
            "scrutins": M,
            "deputes": int(actif.sum()),
            "vus": N,
            "amendements": len(am),
            "seances": len(DB["seances"]),
            "mots": int(DB["gmot"].sum()),
            "questions": sum(rub.values()),
            "votes": int(expr.sum()),
            "part": pct(int(expr.sum()), int(base.sum())),
            "partsol": pct(int((expr & sol).sum()), int((base & sol).sum())),
            "deleg": pct(int((D & expr).sum()), int(expr.sum())),
            "fix": len(fix),
            "serres": serre,
            "adoptes": int(ok.sum()),
            "jours": udays,
            "mois": months,
            "scrMois": np.bincount(mcol, minlength=len(months)).tolist(),
            "partMois": [pct(int(expr[:, mcol == k].sum()), int(base[:, mcol == k].sum())) for k in range(len(months))],
            "pca": [round(100 * float(v), 1) for v in var],
            "lfirn": pct(int((P[a_, m_] == P[b_, m_]).sum()), int(m_.sum())),
            "contra": sum(len(v) for v in contra.values()),
            "interj": sum(s.get("inter", 0) for s in DB["seances"]),
            "ndeclar": len(parl),
            "med": {
                k: round(float(np.median([r[k] for r in rows if r["actif"] and r[k] is not None])), 1)
                for k in (
                    "part",
                    "sol",
                    "jours",
                    "com",
                    "loy",
                    "abst",
                    "deleg",
                    "mots",
                    "inter",
                    "amd",
                    "qe",
                    "host",
                    "court",
                    "gagne",
                )
            },
        },
    )
    log("terminé")


def mediane(lignes, k):
    """Médiane d'un indicateur, sans les valeurs manquantes."""
    v = [r[k] for r in lignes if r[k] is not None]
    return round(float(np.median(v)), 1) if v else None


def court(s):
    """Titre abrégé : le nom du texte est affiché à part."""
    t = re.sub(r"\s*\((?:première|deuxième|nouvelle|troisième|texte|lecture)[^)]*\)\.?$", "", s["t"])
    if s["texte"] and s["k"] != "censure":
        t = re.split(r" (?:de la|du|de l')? ?(?:proposition|projet) de (?:loi|résolution)", t)[0]
    return t.strip(" .")


ROLES = re.compile(r"résident", re.I)


def role(x):
    """Fonction qui explique structurellement une moindre participation."""
    for f in x["fonctions"]:
        if (f["n"] or "").lower().startswith("bureau") and re.match(r"Président", f["q"] or ""):
            return "Présidence de l'Assemblée"
    for g in x["groupes"]:
        if not g["au"] and g["q"] and ROLES.search(g["q"]) and "ice" not in g["q"]:
            return "Présidence de groupe"
    for c in x["commissions"]:
        if c["q"] == "Président":
            return "Présidence de commission"
    if any(m["q"].startswith(("Ministre", "Secr", "Premier")) and (m["au"] or "9") >= "2024-09-05" for m in x["gouv"]):
        return "Passage au Gouvernement"
    return None


def st_url(st, x):
    z = st.get(("depute", fold(x["nom"]), fold(x["prenom"])))
    return "https://www.hatvp.fr" + z[0]["url_dossier"] if z and z[0]["url_dossier"] else None


def pub(h):
    return {
        k: h[k]
        for k in (
            "depot",
            "decl",
            "pro",
            "conseil",
            "dirigeant",
            "parts",
            "mandats",
            "benevole",
            "ncollab",
            "ndecl",
            "total_parts",
            "rev",
            "cote",
        )
    }


def carte(h, uid, n, g, ch):
    top = h["parts"][0]["n"] if h["parts"] else None
    y = sorted(h["rev"])
    last = next((k for k in reversed(y) if h["rev"][k]), None)
    return [
        uid,
        n,
        g,
        ch,
        h["total_parts"],
        len(h["parts"]),
        top,
        h["rev"].get(last, 0) if last else 0,
        last,
        len(h["mandats"]),
        len(h["dirigeant"]),
        len(h["conseil"]),
        len(h["benevole"]),
        h["ncollab"],
        h["depot"],
        len(h["cote"]),
    ]


def ranking(rows):
    keys = (
        "part",
        "sol",
        "jours",
        "com",
        "loy",
        "abst",
        "mots",
        "inter",
        "amd",
        "amdtx",
        "qe",
        "host",
        "court",
        "gagne",
        "deleg",
        "fix",
    )
    out = {r["id"]: {} for r in rows}
    for k in keys:
        v = sorted((r for r in rows if r["actif"] and r[k] is not None and r["nb"] >= 500), key=lambda r: -r[k])
        for n, r in enumerate(v):
            out[r["id"]][k] = [n + 1, len(v)]
    return out


if __name__ == "__main__":
    main()
