"""Référentiel : organes, acteurs, mandats de la législature en cours."""

from __future__ import annotations

from datetime import date

from common import LEG, L, age, d, gcode, nil, read_json, text


def load_organes():
    return {o["organe"]["uid"]: o["organe"] for o in read_json("acteurs.zip", r"/organe/")}


def load_deputes(organes, today: date):
    """Tous ceux qui ont siégé pendant la législature (y compris démissionnaires et suppléants)."""
    deps, others = {}, {}
    for raw in read_json("acteurs.zip", r"/acteur/"):
        a = raw["acteur"]
        uid = a["uid"]["#text"]
        idt = a["etatCivil"]["ident"]
        mandats = L(a["mandats"]["mandat"]) if a.get("mandats") else []
        name = f"{idt['prenom']} {idt['nom']}"
        others[uid] = name
        sieges = [m for m in mandats if m["typeOrgane"] == "ASSEMBLEE"]
        cur = [
            m
            for m in sieges
            if m["legislature"] == LEG and (m.get("mandature") or {}).get("datePriseFonction", 1) is not None
        ]
        if not cur:
            continue

        # Piège : pour un suppléant (ou un ministre qui revient), dateDebut est la date d'élection
        # du titulaire. Seule datePriseFonction dit quand la personne a réellement siégé.
        def prise(m):
            return max((m.get("mandature") or {}).get("datePriseFonction") or m["dateDebut"], m["dateDebut"])

        cur.sort(key=prise)
        last = cur[-1]
        lieu = (last.get("election") or {}).get("lieu") or {}
        periods = [(prise(m), nil(m["dateFin"]) or "9999-12-31") for m in cur]
        actif = periods[-1][1] == "9999-12-31"

        def org(m):
            return organes.get(L(m["organes"]["organeRef"])[0], {})

        groupes, commissions, fonctions, amities, gouv, organismes = [], [], [], [], [], []
        for m in mandats:
            t, o, end = m["typeOrgane"], org(m), nil(m["dateFin"])
            q = m["infosQualite"].get("codeQualite") or ""
            if t == "GP" and m["legislature"] == LEG:
                groupes.append({"g": gcode(o.get("libelleAbrev")), "du": m["dateDebut"], "au": end, "q": q})
            elif (
                t in ("COMPER", "CNPE", "CNPS", "DELEG", "DELEGBUREAU", "MISINFO", "BUREAU")
                and m["legislature"] == LEG
                and not end
            ):
                (commissions if t == "COMPER" else fonctions).append(
                    {"n": o.get("libelleAbrege") or o.get("libelle"), "q": q}
                )
            elif t in ("GA", "GEVI") and m["legislature"] == LEG and not end:
                amities.append({"n": o.get("libelle"), "q": q})
            elif t in ("MINISTERE", "GOUVERNEMENT") and q and q != "Membre":
                gouv.append({"q": q, "n": o.get("libelle"), "du": m["dateDebut"], "au": end})
            elif t == "ORGEXTPARL" and not end:
                organismes.append({"n": o.get("libelle"), "q": q})

        def dedup(items):
            """Un même organe peut porter plusieurs mandats (membre puis président) : on garde le titre le plus élevé."""
            out = {}
            for it in items:
                if it["n"] not in out or out[it["n"]]["q"] in ("Membre", ""):
                    out[it["n"]] = it
            return list(out.values())

        commissions, fonctions, amities, organismes = map(dedup, (commissions, fonctions, amities, organismes))
        # Les mandats « apparenté » et « membre » se chevauchent parfois : on trie par date.
        groupes.sort(key=lambda g: g["du"])
        entree = periods[0][0]
        groupes = [g for g in groupes if not (g["au"] and g["au"] < entree)] or groupes
        merged = []
        for g in groupes:
            if merged and merged[-1]["g"] == g["g"]:
                merged[-1]["au"] = g["au"]
                if g["q"] != "Membre":
                    merged[-1]["q"] = g["q"]
            else:
                merged.append(dict(g))
        # Durée cumulée de tous les mandats de député
        jours = 0
        for m in sieges:
            fin = nil(m["dateFin"]) or today.isoformat()
            jours += max(0, (date.fromisoformat(fin) - date.fromisoformat(prise(m))).days)
        born = a["etatCivil"]["infoNaissance"]["dateNais"]
        born = born if isinstance(born, str) else None
        prof = a.get("profession") or {}
        soc = prof.get("socProcINSEE") or {}
        tw = [
            x.get("valElec") for x in L((a.get("adresses") or {}).get("adresse")) if x.get("typeLibelle") == "Twitter"
        ]
        deps[uid] = {
            "id": uid,
            "civ": idt["civ"],
            "prenom": idt["prenom"],
            "nom": idt["nom"],
            "n": name,
            "g": merged[-1]["g"] if merged else "NI",
            "groupes": merged,
            "actif": actif,
            "periods": periods,
            "du": periods[0][0],
            "au": None if actif else periods[-1][1],
            "cause_fin": (last.get("mandature") or {}).get("causeFin"),
            "dep": lieu.get("departement"),
            "ndep": lieu.get("numDepartement"),
            "circo": lieu.get("numCirco"),
            "region": lieu.get("region"),
            "place": (last.get("mandature") or {}).get("placeHemicycle"),
            "age": age(born, today) if born else None,
            "ne": born,
            "prof": text(nil(prof.get("libelleCourant"))) or None,
            "csp": nil(soc.get("famSocPro")),
            "legs": sorted({int(m["legislature"]) for m in sieges if m["legislature"]}),
            "anciennete": round(jours / 365.25, 1),
            "commissions": commissions,
            "fonctions": fonctions,
            "amities": amities,
            "gouv": gouv,
            "organismes": organismes,
            "nmandats": len(mandats),
            "hatvp_url": nil(a.get("uri_hatvp")),
            "twitter": tw[0] if tw else None,
            "ncollab": len(L((last.get("collaborateurs") or {}).get("collaborateur"))),
        }
    return deps, others


def group_on(dep, day: str) -> str:
    for g in reversed(dep["groupes"]):
        if g["du"] <= day:
            return g["g"]
    return dep["groupes"][0]["g"] if dep["groupes"] else "NI"


def seated(dep, day: str) -> bool:
    return any(a <= day <= b for a, b in dep["periods"])


def load_deports():
    out = {}
    for r in read_json("acteurs.zip", r"/deport/"):
        x = r["deport"]
        if x["legislature"] == LEG:
            out.setdefault(x["refActeur"], []).append(
                {
                    "le": d(x["datePublication"]),
                    "portee": x["portee"]["libelle"],
                    "cible": text((x.get("cible") or {}).get("referenceTextuelle")),
                    "motif": text(x.get("explication")),
                }
            )
    return out
