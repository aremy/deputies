"""Après chaque modification d'un fichier Python par Claude : ruff corrige et formate, pyright contrôle les types.

Code de sortie 2 : les erreurs restantes sont renvoyées à Claude, qui doit les corriger.
"""

import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]


def lance(*args: str) -> str:
    r = subprocess.run(["uv", "run", *args], cwd=RACINE, capture_output=True, text=True, check=False)  # noqa: S603, S607
    return (r.stdout + r.stderr) if r.returncode else ""


def main() -> int:
    fichier = Path(json.load(sys.stdin).get("tool_input", {}).get("file_path") or "").resolve()
    if fichier.suffix != ".py" or not fichier.is_file() or not fichier.is_relative_to(RACINE):
        return 0
    erreurs = lance("ruff", "check", "--fix", "--force-exclude", str(fichier))
    erreurs += lance("ruff", "format", "--force-exclude", str(fichier))
    if fichier.is_relative_to(RACINE / "pipeline"):
        erreurs += lance("pyright")
    if erreurs:
        print(erreurs, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
