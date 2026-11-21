"""Sistema operativo e vault di Obsidian di questo computer (plugin Studium, «configura Studium»).

Uso:
    python sistema.py                       stampa un JSON (non cambia nulla)
    python sistema.py --vault "RUTA"        salva il vault scelto in ~/.studium/vault
    python sistema.py --sistema windows|macos|linux    salva il sistema scelto in ~/.studium/sistema

Il JSON: {"sistema": "windows|macos|linux|sconosciuto", "sistema_scelto": "…|null",
          "obsidian_json": "<ruta>", "obsidian_json_esiste": true,
          "vault": [{"percorso", "nome", "esiste", "aperto", "parametri"}], "vault_scelto": "<ruta>|null"}
`parametri` = il vault ha già `3 - Estructura/Parametri.md` (è già un vault di Studium).

Obsidian tiene l'elenco dei vault in `obsidian.json`:
    Windows  %APPDATA%\\obsidian\\obsidian.json
    macOS    ~/Library/Application Support/obsidian/obsidian.json
    Linux    ~/.config/obsidian/obsidian.json  (anche le varianti Flatpak e Snap)
Solo lettura: questo script non scrive mai in obsidian.json né dentro un vault.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

CASA = Path.home()
STUDIUM = CASA / ".studium"
SISTEMI = ("windows", "macos", "linux")


def sistema() -> str:
    p = sys.platform
    if p.startswith(("win", "cygwin", "msys")):
        return "windows"
    if p == "darwin":
        return "macos"
    if p.startswith("linux"):
        return "linux"
    return "sconosciuto"


def candidati(s: str) -> list[Path]:
    if s == "windows":
        base = os.environ.get("APPDATA") or str(CASA / "AppData" / "Roaming")
        return [Path(base) / "obsidian" / "obsidian.json"]
    if s == "macos":
        return [CASA / "Library" / "Application Support" / "obsidian" / "obsidian.json"]
    xdg = os.environ.get("XDG_CONFIG_HOME") or str(CASA / ".config")
    return [Path(xdg) / "obsidian" / "obsidian.json",
            CASA / ".var" / "app" / "md.obsidian.Obsidian" / "config" / "obsidian" / "obsidian.json",
            CASA / "snap" / "obsidian" / "current" / ".config" / "obsidian" / "obsidian.json"]


def leggi(nome: str) -> str | None:
    try:
        t = (STUDIUM / nome).read_text(encoding="utf-8").strip()
        return t or None
    except OSError:
        return None


def scrivi(nome: str, valore: str) -> None:
    STUDIUM.mkdir(parents=True, exist_ok=True)
    (STUDIUM / nome).write_text(valore + "\n", encoding="utf-8")


def elenco() -> dict:
    s = sistema()
    trovati = [p for p in candidati(s) if p.is_file()]
    fonte = trovati[0] if trovati else candidati(s)[0]
    vault, errore = [], None
    if trovati:
        try:
            dati = json.loads(fonte.read_text(encoding="utf-8"))
            for v in (dati.get("vaults") or {}).values():
                r = v.get("path")
                if not r:
                    continue
                p = Path(r)
                vault.append({"percorso": p.as_posix(), "nome": p.name, "esiste": p.is_dir(),
                              "aperto": bool(v.get("open")),
                              "parametri": (p / "3 - Estructura" / "Parametri.md").is_file(),
                              "_ts": v.get("ts") or 0})
        except (OSError, ValueError) as e:
            errore = f"obsidian.json illeggibile: {str(e)[:120]}"
    vault.sort(key=lambda x: (not x["parametri"], not x["aperto"], -x["_ts"]))
    for v in vault:
        del v["_ts"]
    d = {"sistema": s, "sistema_scelto": leggi("sistema"), "obsidian_json": fonte.as_posix(),
         "obsidian_json_esiste": bool(trovati), "vault": vault, "vault_scelto": leggi("vault")}
    if errore:
        d["errore"] = errore
    return d


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--vault":
        p = Path(a[1]).expanduser()
        if not p.is_dir():
            print(f"ERRORE: la cartella non esiste: {p}"); return 1
        scrivi("vault", p.as_posix()); print(f"OK vault: {p.as_posix()}"); return 0
    if len(a) == 2 and a[0] == "--sistema":
        if a[1] not in SISTEMI:
            print(f"ERRORE: sistema non valido ({', '.join(SISTEMI)})"); return 1
        scrivi("sistema", a[1]); print(f"OK sistema: {a[1]}"); return 0
    if a:
        print(__doc__); return 2
    print(json.dumps(elenco(), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
