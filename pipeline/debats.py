"""Comptes rendus intégraux de séance : temps de parole, interruptions, réactions, vocabulaire, tonalité."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from lxml import etree

from common import GCODE, GROUPES, fold, read_zip

NS = "{http://schemas.assemblee-nationale.fr/referentiel}"

# Lexiques volontairement courts et lisibles : ils sont publiés tels quels dans la page Méthode.
LEX = {
    "hostile": "honte honteux honteuse scandale scandaleux scandaleuse mensonge mensonges mentez menteur menteurs mepris meprisant meprisez hypocrisie hypocrite hypocrites lamentable indigne indignes ridicule absurde grotesque irresponsable irresponsables irresponsabilite cynisme cynique trahison trahi trahissez demagogie demagogique demagogues caricature caricatural incompetence incompetent incompetents obstruction manipulation insulte insultes insultant ignoble odieux infame deshonneur racisme raciste racistes fasciste fascistes fascisme extremiste extremistes complice complices complicite magouille magouilles tartuffe mascarade".split(),
    "courtois": "merci remercie remercier remerciements salue saluer respect respectueusement bravo felicite feliciter felicitations hommage gratitude reconnaissance consensus consensuel compromis constructif constructive constructifs dialogue ecoute transpartisan transpartisane transpartisans unanimite unanime rassembler ensemble cooperation concorde bienveillance satisfait satisfaite heureux heureuse excellent excellente utile".split(),
    "alarmiste": "catastrophe catastrophique catastrophiques effondrement danger dangers dangereux dangereuse drame dramatique dramatiques crise crises menace menaces grave graves gravite chaos desastre desastreux desastreuse faillite explosion hemorragie peur peurs mort morts destruction detruire detruit ruine asphyxie abandon abandonnes sacrifie sacrifies sacrifier massacre casse demantelement submersion naufrage".split(),
}
LEXSET = {k: frozenset(v) for k, v in LEX.items()}

_TICS = {
    "force est de constater": r"force est de constater",
    "soyons sérieux": r"soyons (?:un peu )?serieux",
    "bon sens": r"\bbon sens\b",
    "les Français nous regardent": r"francais(?:es)? (?:et les francais )?nous (?:regardent|ecoutent)",
    "je serai bref / brève": r"\b(?:tres |plus )?(?:bref|breve)\b(?= ?[.,!;:)]| monsieur| madame|$)",
    "c'est une honte": r"c est (?:une|la) honte",
    "en responsabilité": r"\ben responsabilite\b",
    "raison garder": r"raison garder",
    "de grâce": r"\bde grace\b",
    "en même temps": r"\ben meme temps\b",
    "je vais être très clair": r"(?:etre|soyons|sois) (?:tres |parfaitement |bien )?clairs?\b",
    "les bras m'en tombent": r"bras m en tombent",
    "usine à gaz": r"usines? a gaz",
    "la double peine": r"double peine",
    "marcher sur la tête": r"march\w+ sur la tete",
    "un signal": r"\b(?:envoy\w+|adress\w+) un (?:\w+ )?signal",
    "pognon": r"\bpognon\b",
    "les gens": r"\bles gens\b",
    "ultrariches": r"\bultra ?riches?\b",
    "wokisme": r"\bwok(?:e|isme|iste)s?\b",
    "macronie": r"\bmacronie\b",
    "bla-bla": r"\bbla bla\b",
    "copier-coller": r"copier coller",
}
TICS = {k: re.compile(r) for k, r in _TICS.items()}
VIDE = re.compile(
    r"absenteisme (?:parlementaire|des deputes|dans cet|de nos collegues|de certains (?:deputes|collegues))|hemicycle (?:est |etait |reste |si |presque |quasi(?:ment)? |quasi )*(?:vide|clairseme|desert)|bancs (?:sont |etaient |restent |si |presque |quasi(?:ment)? )*(?:vides|clairsemes|deserts)|ou (?:sont|etaient) (?:donc )?(?:les |vos )?(?:deputes|collegues)"
)

REACT = [
    ("applaudissements", re.compile(r"applaudissements|applaudit|applaudissent|ovation")),
    ("exclamations", re.compile(r"exclamations|protestations|huees|vives reactions|brouhaha")),
    ("rires", re.compile(r"\brires?\b|sourires")),
]
_GR = [
    ("GDR", r"\bGDR\b"),
    ("LFI", r"\bLFI(?:-NFP)?\b"),
    ("ECO", r"\bEcoS\b"),
    ("SOC", r"\bSOC\b"),
    ("LIOT", r"\bLIOT\b"),
    ("DEM", r"\bDem\b"),
    ("EPR", r"\bEPR\b"),
    ("HOR", r"\bHOR\b"),
    ("DR", r"\bDR\b"),
    ("UDR", r"\bUDR\b"),
    ("RN", r"\bRN\b"),
]
GR = [(g, re.compile(r)) for g, r in _GR]
PAREN = re.compile(r"\(([^()]{4,400})\)")
WORD = re.compile(r"[a-zàâäçéèêëîïôöùûüœæ]+(?:-[a-zàâäçéèêëîïôöùûüœæ]+)*", re.I)

STOP = {
    fold(w)
    for w in """a à ai aie ait alors après afin ainsi aucun aucune au aussi autre autres aux avec avez avoir avons avait avaient ayant ans an bien c car ce ceci cela celle celles celui
ces cet cette ceux chaque chers cher chère ci comme comment concernant contre d dans de déjà depuis des dit dire dites deux donc dont du elle elles en encore entre es est et étaient était été être eu eux
faire fait faites faut font fois hui il ils j je jusqu l la là le les leur leurs lors lorsque lui m ma madame mais mme me même mêmes merci mes mieux mm moi moins mon monsieur n ne ni non nos notre nous nouveau on ont
or ou où oui par parce pas pendant peu peut peuvent plus plusieurs plutôt point pour pourquoi pouvez pourrait puis puisque qu quand que quel quelle quelles quels qui quoi rien s sa sans se sera serait seront ses si sic sommes son
sont sous soit soient suis sur ta tant tel telle tels telles tes toi ton tous tout toute toutes très trop tu un une vers via vos votre vous vrai vraiment y aujourd avant cas chose choses certains certaines etc également
ici m mis mise moment nombre notamment part parler pourtant prendre propos question questions quelque quelques selon seulement simplement soir souhaite suite sûr surtout toujours toutefois trois voilà vais vas va veut veux voulez voulons vouloir voir voit
amendement amendements article articles alinéa avis collègue collègues commission défavorable favorable député députée députés gouvernement groupe loi ministre président présidente projet proposition rapporteur rapporteure rapporteurs texte parole vote voter votons adopté séance rejeté scrutin
mes chers premier première second seconde dernière dernier jour jours année années mois hier demain avons serez savez sait allez allons doit doivent devons pouvons peux pense crois dis disent disant demande demandons permet permettre mettre met besoin exemple effet cours lieu fin juste fond sujet
parmi travers malgré auprès dès hors lesquels laquelle lequel desquels duquel ait ailleurs bon bonne grand grande grands grandes petit petite petits petites long haut plein nouvelle nouvelles nouveaux seul seule seuls propre propres certes effectivement évidemment absolument justement
avais aurait auraient aura auront seraient étions êtes fut fus soyez soyons ayons ayez puisse veuille venez vient viennent venir venu dernières derniers mille cent cinq quatre six sept huit neuf dix vingt trente quarante cinquante cents zéro millions milliards million milliard euros pourcent soutenir défendre retirer sous-amendement sous-amendements identique identiques retrait""".split()
}


def extrait(texte: str, rx, taille: int = 270) -> str:
    """Extrait centré sur la phrase où figure l'expression cherchée, coupé entre deux mots."""
    phrases = re.split(r"(?<=[.!?…]) +", texte)
    k = next((i for i, p in enumerate(phrases) if rx.search(re.sub(r"[^a-z0-9 .,!?;:)]", " ", fold(p)))), 0)
    a, b = k, k + 1
    while a > 0 and len(" ".join(phrases[a - 1 : b])) <= taille * 0.8:
        a -= 1
    while b < len(phrases) and len(" ".join(phrases[a : b + 1])) <= taille:
        b += 1
    out = " ".join(phrases[a:b]).strip()
    if len(out) > taille * 1.4:  # phrase très longue : fenêtre autour de l'expression
        m = rx.search(re.sub(r"[^a-z0-9 .,!?;:)]", " ", fold(out)))
        c = m.start() if m else 0
        x, y = max(0, c - taille // 2), min(len(out), c + taille // 2)
        if x:
            x = out.find(" ", x) + 1
        if y < len(out):
            y = out.rfind(" ", 0, y)
        return ("… " if x or a else "") + out[x:y].strip() + (" …" if y < len(out) else "")
    return ("… " if a else "") + out


def _parse(args):
    name, raw = args
    root = etree.fromstring(raw)
    md = root.find(f"{NS}metadonnees")
    if md is None or md.findtext(f"{NS}typeAssemblee") != "AN":
        return None
    ds = md.findtext(f"{NS}dateSeance")
    if not ds:
        raise ValueError(f"{name} : date de séance absente")
    day = f"{ds[:4]}-{ds[4:6]}-{ds[6:8]}"
    rows = []
    titre = ""
    for p in root.iter(f"{NS}point", f"{NS}paragraphe"):
        if p.tag == f"{NS}point":
            t = p.find(f"{NS}texte")
            if t is not None:
                x = " ".join("".join(t.itertext()).split())
                if p.get("nivpoint") == "1" and x:
                    titre = x
            continue
        t = p.find(f"{NS}texte")
        if t is None:
            continue
        s = re.sub(r"\s+", " ", "".join(t.itertext())).strip()
        o = p.find(f"{NS}orateurs/{NS}orateur")
        nom = (o.findtext(f"{NS}nom") or "") if o is not None else ""
        q = (o.findtext(f"{NS}qualite") or "") if o is not None else ""
        try:
            st = float((t.get("stime") or "").replace(",", ".") or 0)
        except ValueError:
            st = 0.0
        rows.append(
            (
                int(p.get("ordre_absolu_seance") or 0),
                p.get("id_acteur") or "",
                nom,
                q,
                p.get("code_grammaire") or "",
                s,
                st,
                titre,
            )
        )
    rows.sort(key=lambda r: r[0])
    return md.findtext(f"{NS}uid") or root.findtext(f"{NS}uid"), root.findtext(f"{NS}seanceRef"), day, rows


def didascalies(s: str, prev):
    out = []
    for m in PAREN.finditer(s):
        x = m.group(1)
        f = fold(x)
        if "memes mouvements" in f or f.startswith("meme mouvement"):
            out += prev
            continue
        kinds = [k for k, rx in REACT if rx.search(f)]
        if not kinds:
            continue
        # « Applaudissements sur les bancs du groupe RN. – Exclamations sur ceux du groupe LFI »
        got = []
        for part in re.split(r"\s[–—-]\s|\.\s", x):
            fp = fold(part)
            ks = [k for k, rx in REACT if rx.search(fp)]
            gs = [g for g, rx in GR if rx.search(part)]
            got.extend((k, tuple(gs)) for k in ks)
        out += got
        prev = got
    return out, prev


def run(deps, today):
    from ref import group_on, seated

    files = list(read_zip("debats.zip", r"\.xml$"))
    ng = len(GROUPES)
    per = {}
    for u in deps:
        per[u] = {
            "mots": 0,
            "sec": 0.0,
            "prises": 0,
            "inter": 0,
            "subies": 0,
            "appl": 0,
            "appl_autres": Counter(),
            "excl": 0,
            "rires": 0,
            "rappels": 0,
            "lex": Counter(),
            "tics": Counter(),
            "words": Counter(),
            "jours": set(),
            "long": [0, None, None],
            "mots_inter": Counter(),
        }
    applaud = np.zeros((ng, ng), int)  # [qui applaudit][orateur]
    exclam = np.zeros((ng, ng), int)
    inter_g = np.zeros((ng, ng), int)  # [qui interrompt][orateur coupé]
    inter_pair = Counter()
    gwords = [Counter() for _ in GROUPES]
    mwords = defaultdict(Counter)
    mlex = defaultdict(Counter)
    glex = [Counter() for _ in GROUPES]
    gmot = np.zeros(ng, int)
    surface = Counter()
    vides, perles = [], []
    seances = []
    with ProcessPoolExecutor() as ex:
        parsed = [x for x in ex.map(_parse, files, chunksize=8) if x]
    parsed.sort(key=lambda x: (x[2], x[0]))
    del files
    for uid, sref, day, rows in parsed:
        month = day[:7]
        cur = None  # orateur principal (député)
        curany = None  # orateur principal, ministre compris
        run_words, prev = 0, []
        st = Counter()
        for k, (_, aid, nom, q, code, s, stime, titre) in enumerate(rows):
            preside = fold(nom).endswith((" president", " presidente"))
            u = aid if aid in deps and seated(deps[aid], day) and "ministre" not in fold(q) and not preside else None
            react, prev = didascalies(s, prev)
            clean = PAREN.sub(" ", s)
            words = WORD.findall(clean)
            inter = code.startswith("INTERRUPTION")
            if inter:
                st["inter"] += 1
                if u:
                    x = per[u]
                    x["inter"] += 1
                    x["jours"].add(day)
                    if 0 < len(words) <= 6:
                        x["mots_inter"][clean.strip()] += 1
                    if curany and curany != u:
                        g1 = GCODE[group_on(deps[u], day)]
                        if curany in deps and seated(deps[curany], day) and curany == cur:
                            per[curany]["subies"] += 1
                            inter_g[g1, GCODE[group_on(deps[curany], day)]] += 1
                            inter_pair[u, curany] += 1
                target = cur
            elif not preside and aid:
                if curany != aid:
                    run_words = 0
                    if u:
                        per[u]["prises"] += 1
                        if code.startswith("RAP_REGLEMENT"):
                            per[u]["rappels"] += 1
                            st["rappels"] += 1
                curany, cur = aid, u
                target = u
                if u:
                    x = per[u]
                    x["jours"].add(day)
                    run_words += len(words)
                    if run_words > x["long"][0]:
                        x["long"] = [run_words, day, titre[:120]]
                    x["mots"] += len(words)
                    st["mots"] += len(words)
                    nxt = next((r[6] for r in rows[k + 1 : k + 4] if r[6] > stime), None)
                    if stime and nxt:
                        x["sec"] += min(nxt - stime, len(words) * 0.8 + 5)
                    g = GCODE[group_on(deps[u], day)]
                    gmot[g] += len(words)
                    mlex[month]["mots"] += len(words)
                    folded = [fold(w) for w in words]
                    for w, f in zip(words, folded, strict=True):
                        if len(f) > 2 and f not in STOP:
                            x["words"][f] += 1
                            gwords[g][f] += 1
                            mwords[month][f] += 1
                            surface[f, w.lower()] += 1
                        for kk, ss in LEXSET.items():
                            if f in ss:
                                x["lex"][kk] += 1
                                glex[g][kk] += 1
                                mlex[month][kk] += 1
                    fs = re.sub(r"[^a-z0-9 .,!?;:)]", " ", fold(clean))
                    for t, rx in TICS.items():
                        c = len(rx.findall(fs))
                        if c:
                            x["tics"][t] += c
                    if VIDE.search(fs):
                        vides.append((u, day, extrait(clean, VIDE), uid))
            else:
                target = cur
            for kind, gs in react:
                st[kind] += 1
                if target:
                    x = per[target]
                    g2 = GCODE[group_on(deps[target], day)]
                    if kind == "applaudissements":
                        x["appl"] += 1
                        for gg in gs:
                            applaud[GCODE[gg], g2] += 1
                            if GCODE[gg] != g2:
                                x["appl_autres"][gg] += 1
                    elif kind == "exclamations":
                        x["excl"] += 1
                        for gg in gs:
                            exclam[GCODE[gg], g2] += 1
                    else:
                        x["rires"] += 1
                        if 6 <= len(words) <= 45 and s.rstrip().endswith(")"):
                            perles.append((target if not inter else u, day, clean.strip(), uid))
        seances.append({"d": day, "uid": uid, "s": sref, **st})
    disp = {}
    for (f, w), c in surface.items():
        if f not in disp or c > disp[f][1]:
            disp[f] = (w, c)
    disp = {f: w for f, (w, _) in disp.items()}
    return {
        "per": per,
        "applaud": applaud,
        "exclam": exclam,
        "inter_g": inter_g,
        "inter_pair": inter_pair,
        "gwords": gwords,
        "mwords": mwords,
        "mlex": mlex,
        "glex": glex,
        "gmot": gmot,
        "disp": disp,
        "vides": vides,
        "perles": perles,
        "seances": seances,
    }


def distinctive(a: Counter, rest: Counter, k: int = 20, mini: int = 8, prior: float = 0.02, total: bool = False):
    """Log-odds pondéré (Monroe et al. 2008) : les mots sur-employés par rapport aux autres."""
    na, nr = sum(a.values()), sum(rest.values())
    if total:  # « rest » contient aussi a : on le retranche à la volée, sans recopier le compteur
        nr -= na
    if not na or not nr:
        return []
    out = []
    for w, c in a.items():
        if c < mini:
            continue
        r = rest.get(w, 0) - (c if total else 0)
        pr = prior * (c + r) + 0.01
        p0 = prior * (na + nr)
        lo = np.log((c + pr) / (na + p0 - c - pr)) - np.log((r + pr) / (nr + p0 - r - pr))
        out.append((lo / np.sqrt(1 / (c + pr) + 1 / (r + pr)), w, c))
    out.sort(reverse=True)
    return [(w, c) for _, w, c in out[:k]]
