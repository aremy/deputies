"""Bases ouvertes du Sénat : téléchargement et lecture.

Ce sont des exports PostgreSQL (`COPY table (colonnes) FROM stdin`) compressés. On les lit en continu,
ligne à ligne, sans base de données : seules les tables et les lignes utiles sont gardées en mémoire.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from common import RAW
from fetch import fetch

SOURCES = {
    f"senat_{nom}.zip": f"https://data.senat.fr/data/{chemin}"
    for nom, chemin in {
        "senateurs": "senateurs/export_sens.zip",
        "dosleg": "dosleg/dosleg.zip",
        "debats": "debats/debats.zip",
        "ameli": "ameli/ameli.zip",
        "questions": "questions/questions.zip",
    }.items()
}
Ligne = dict[str, str]  # NULL devient une chaîne vide
ECHAP = re.compile(r"\\([\\nrtbfv])")
CARAC = {"n": " ", "r": " ", "t": " ", "b": "", "f": " ", "v": " ", "\\": "\\"}
# Les textes venus de Windows gardent leurs codes 0x80-0x9f (apostrophes, œ, tirets) : on les rétablit.
# Dans l'export des sénateurs, l'œ est devenu « ¿ ».
CP1252 = {i: bytes([i]).decode("cp1252", "ignore") for i in range(0x80, 0xA0)} | {0xBF: "œ"}


def _texte(brut: bytes) -> str:
    """La base des amendements est en cp1252, les autres en UTF-8."""
    try:
        return brut.decode()
    except UnicodeDecodeError:
        return brut.decode("cp1252", "replace")


def telecharger() -> None:
    """Télécharge ce qui a changé ; une copie précédente est gardée si le Sénat ne répond pas."""
    RAW.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for nom, fut in [(n, ex.submit(fetch, n, u)) for n, u in SOURCES.items()]:
            try:
                r = fut.result()
                print(f"{r['status']:>11}  {r['size'] / 1e6:7.1f} Mo  {nom}", flush=True)
            except RuntimeError as e:
                if not (RAW / nom).exists():
                    raise
                print(f"     ÉCHEC  {nom}: {e} (copie précédente conservée)", flush=True)


def _champ(v: str) -> str:
    if v == "\\N":
        return ""
    if "\\" in v:
        v = ECHAP.sub(lambda m: CARAC[m.group(1)], v)
    return v.translate(CP1252).strip()


def tables(base: str, voulues: dict[str, tuple[str, Callable[[Ligne], bool] | None]]) -> dict[str, list[Ligne]]:
    """Lit une base. voulues : table → (colonnes séparées par des espaces, filtre ou None).

    Le filtre reçoit la ligne réduite à ces colonnes. Les tables arrivent par ordre alphabétique : un filtre
    peut s'appuyer sur ce qu'une table précédente a retenu.
    """
    sortie: dict[str, list[Ligne]] = {t: [] for t in voulues}
    with zipfile.ZipFile(RAW / f"senat_{base}.zip") as z, z.open(z.namelist()[0]) as f:
        pos: list[tuple[str, int]] = []
        liste: list[Ligne] | None = None
        filtre: Callable[[Ligne], bool] | None = None
        for brut in io.BufferedReader(f, 1 << 20):  # pyright: ignore[reportArgumentType] # ZipExtFile est bien un flux brut
            if liste is not None:
                if brut.startswith(b"\\."):
                    liste = None
                    continue
                v = _texte(brut).rstrip("\n").split("\t")
                ligne = {c: _champ(v[i]) for c, i in pos}
                if filtre is None or filtre(ligne):
                    liste.append(ligne)
            elif brut.startswith(b"COPY "):
                tete = brut.decode()
                nom = tete.split()[1].split(".")[-1]
                if nom in voulues:
                    cols = [c.strip(' "') for c in tete[tete.index("(") + 1 : tete.rindex(")")].split(",")]
                    demande, filtre = voulues[nom]
                    pos = [(c, cols.index(c)) for c in demande.split()]
                    liste = sortie[nom]
    vides = [t for t, lignes in sortie.items() if not lignes]
    if vides:
        raise RuntimeError(f"Sénat, base {base} : tables vides ou renommées ({', '.join(vides)})")
    return sortie
