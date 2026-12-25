"""Dossiers législatifs et propositions de loi."""

from __future__ import annotations

from common import LEG, L, d, read_json, theme


def _actes(a):
    for x in L((a or {}).get("acteLegislatif")):
        yield x
        yield from _actes(x.get("actesLegislatifs"))


def load():
    dos, props = {}, []
    for r in read_json("dossiers.zip", r"/dossierParlementaire/"):
        x = r["dossierParlementaire"]
        if x.get("legislature") != LEG:
            continue
        t = x["titreDossier"]
        actes = list(_actes(x.get("actesLegislatifs")))
        dates = sorted(q for q in (d(a.get("dateActe")) for a in actes) if q)
        ini = [a["acteurRef"] for a in L(((x.get("initiateur") or {}).get("acteurs") or {}).get("acteur"))]
        dos[x["uid"]] = {
            "id": x["uid"],
            "t": t["titre"],
            "url": t.get("titreChemin"),
            "proc": x["procedureParlementaire"]["libelle"],
            "ini": ini,
            "du": dates[0] if dates else None,
            "au": dates[-1] if dates else None,
            "th": theme(t["titre"]),
            "promu": any((a.get("codeActe") or "").startswith("PROM") for a in actes),
        }
    for r in read_json("dossiers.zip", r"/document/(PION|PNRE)AN"):
        x = r["document"]
        if x.get("legislature") != LEG or "BTC" in x["uid"] or "BTA" in x["uid"]:
            continue
        aut = [a["acteur"]["acteurRef"] for a in L((x.get("auteurs") or {}).get("auteur")) if a.get("acteur")]
        co = [
            c["acteur"]["acteurRef"]
            for c in L((x.get("coSignataires") or {}).get("coSignataire"))
            if c.get("acteur") and not isinstance(c.get("dateRetraitCosignature"), str)
        ]
        props.append(
            {
                "uid": x["uid"],
                "t": x["titres"]["titrePrincipalCourt"] or x["titres"]["titrePrincipal"],
                "d": d(x["cycleDeVie"]["chrono"]["dateDepot"]),
                "dos": x.get("dossierRef"),
                "aut": aut,
                "co": co,
                "k": x["classification"]["type"]["code"],
            }
        )
    return dos, props
