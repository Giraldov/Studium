#!/usr/bin/env python3
"""Crea studium.zip con i file versionati (git ls-files) piu' i nuovi non ignorati
(git ls-files --others --exclude-standard). Esclude studium.zip e la cartella .codex/ (configurazione locale di Codex). Stampa file e dimensione.

Uso: pacchetto.py [--out PERCORSO.zip]   (default: <radice del repo>/studium.zip)"""
import argparse, os, subprocess, sys, zipfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args):
    r = subprocess.run(["git", "-C", RADICE, "-c", "core.quotepath=off", *args, "-z"],
                       capture_output=True, check=True)
    return [p.decode("utf-8") for p in r.stdout.split(b"\0") if p]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(RADICE, "studium.zip"))
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if os.path.isdir(out):                 # una cartella: dentro, con il nome di serie
        out = os.path.join(out, "studium.zip")
    try:
        elenco = git("ls-files") + git("ls-files", "--others", "--exclude-standard")
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"ERRORE: git non disponibile o non e' un repository: {e}", file=sys.stderr)
        return 2
    visti, file = set(), []
    for p in elenco:
        if p in visti or os.path.basename(p) == "studium.zip" or p.startswith(".codex/"):
            continue
        visti.add(p)
        if os.path.isfile(os.path.join(RADICE, p)):  # salta i cancellati non ancora registrati
            file.append(p)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(file):
            z.write(os.path.join(RADICE, p), p)
    os.replace(tmp, out)
    print(f"{len(file)} file, {os.path.getsize(out) / 1048576:.1f} MiB -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
