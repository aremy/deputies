"""Télécharge les jeux de données open data (AN, HATVP, Sénat) dans .cache/raw.

- HEAD d'abord : un fichier dont la taille et la date n'ont pas changé n'est pas retéléchargé.
- Téléchargement par plages de 8 Mo avec reprise : le serveur de l'AN bride les gros
  fichiers (amendements, ~400 Mo) en flux continu, et se bloque en parallèle.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / ".cache" / "raw"
CHUNK = 8_000_000

AN = "https://data.assemblee-nationale.fr/static/openData/repository/17"
SOURCES = {
    "acteurs.zip": f"{AN}/amo/tous_acteurs_mandats_organes_xi_legislature/AMO30_tous_acteurs_tous_mandats_tous_organes_historique.json.zip",
    "actifs.zip": f"{AN}/amo/deputes_actifs_mandats_actifs_organes/AMO10_deputes_actifs_mandats_actifs_organes.json.zip",
    "scrutins.zip": f"{AN}/loi/scrutins/Scrutins.json.zip",
    "amendements.zip": f"{AN}/loi/amendements_div_legis/Amendements.json.zip",
    "dossiers.zip": f"{AN}/loi/dossiers_legislatifs/Dossiers_Legislatifs.json.zip",
    "agenda.zip": f"{AN}/vp/reunions/Agenda.json.zip",
    "debats.zip": f"{AN}/vp/syceronbrut/syseron.xml.zip",
    "qag.zip": f"{AN}/questions/questions_gouvernement/Questions_gouvernement.json.zip",
    "qe.zip": f"{AN}/questions/questions_ecrites/Questions_ecrites.json.zip",
    "qosd.zip": f"{AN}/questions/questions_orales_sans_debat/Questions_orales_sans_debat.json.zip",
    "hatvp_liste.csv": "https://www.hatvp.fr/livraison/opendata/liste.csv",
    "hatvp.xml": "https://www.hatvp.fr/livraison/merge/declarations.xml",
    "senateurs.csv": "https://data.senat.fr/data/senateurs/ODSEN_GENERAL.csv",
}


def curl(*args: str) -> subprocess.CompletedProcess:
    # Arguments issus de SOURCES seulement, sans shell.
    return subprocess.run(["curl", "-sS", "-L", *args], capture_output=True, text=True, check=False)  # noqa: S603, S607


def head(url: str) -> dict:
    out = curl("-I", "-m", "40", url).stdout.replace("\r", "")
    block = out.strip().split("\n\n")[-1]
    h = {}
    for line in block.splitlines()[1:]:
        k, _, v = line.partition(":")
        h[k.strip().lower()] = v.strip()
    return {"size": int(h.get("content-length") or 0), "modified": h.get("last-modified", "")}


def fetch(name: str, url: str, force: bool = False) -> dict:
    dest, meta = RAW / name, RAW / f"{name}.meta.json"
    info = head(url)
    old = json.loads(meta.read_text()) if meta.exists() else None
    if not force and old == info and dest.exists() and info["size"] in (0, dest.stat().st_size):
        return {"name": name, "status": "inchangé", **info}
    # Un .part n'est repris que s'il provient exactement de la même version du fichier.
    part, pmeta = RAW / f"{name}.part", RAW / f"{name}.part.json"
    if not (part.exists() and pmeta.exists() and json.loads(pmeta.read_text()) == info):
        part.unlink(missing_ok=True)
        pmeta.write_text(json.dumps(info))
    if info["size"] <= CHUNK:
        r = curl("--retry", "4", "--retry-all-errors", "-f", "-m", "120", "-o", str(part), url)
        if r.returncode:
            raise RuntimeError(f"{name}: {r.stderr.strip()}")
    else:
        tmp, fails = RAW / f"{name}.chunk", 0
        pos = part.stat().st_size if part.exists() else 0
        with part.open("ab") as out:
            while pos < info["size"]:
                end = min(pos + CHUNK, info["size"]) - 1
                r = curl(
                    "-f",
                    "--http1.1",
                    "--speed-limit",
                    "50000",
                    "--speed-time",
                    "8",
                    "-m",
                    "45",
                    "-r",
                    f"{pos}-{end}",
                    "-o",
                    str(tmp),
                    url,
                )
                got = tmp.stat().st_size if tmp.exists() else 0
                if r.returncode or got != end - pos + 1:
                    fails += 1
                    if fails > 25:
                        raise RuntimeError(f"{name}: abandon à {pos} octets — {r.stderr.strip()}")
                    time.sleep(min(2 * fails, 20))
                    continue
                out.write(tmp.read_bytes())
                out.flush()
                pos, fails = end + 1, 0
        tmp.unlink(missing_ok=True)
    if info["size"] and part.stat().st_size != info["size"]:
        raise RuntimeError(f"{name}: taille inattendue")
    part.replace(dest)
    pmeta.unlink(missing_ok=True)
    meta.write_text(json.dumps(info))
    return {"name": name, "status": "téléchargé", **info}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("only", nargs="*", help="noms de fichiers à limiter")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    todo = {k: v for k, v in SOURCES.items() if not a.only or k in a.only}
    errors = 0
    with ThreadPoolExecutor(2) as ex:
        for name, fut in [(n, ex.submit(fetch, n, u, a.force)) for n, u in todo.items()]:
            try:
                r = fut.result()
                print(f"{r['status']:>11}  {r['size'] / 1e6:7.1f} Mo  {name}", flush=True)
            except Exception as e:
                stale = (RAW / name).exists()
                errors += not stale
                print(f"     ÉCHEC  {name}: {e}" + (" (copie précédente conservée)" if stale else ""), file=sys.stderr)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
