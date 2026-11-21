"""Sofia — testo leggibile di un file di Recursos o della Biblioteca, con cache permanente.

Uso (da Git Bash, dopo env.sh):
    $PY -B "$M/cache_md.py" file "RUTA/del/file.pdf"
    $PY -B "$M/cache_md.py" libro "termine" [--max 15]

file  → stampa il percorso del .md in cache. Se esiste già, non riconverte (una cache vuota o con la
        sola intestazione, sotto i 200 byte, vale come assente e si rifà).
        Recursos/X/f.pdf  → Recursos/.md_cache/X/f.pdf.md
        $B/Autore/Titolo (id)/f.pdf → 3 - Estructura/.md_biblioteca/Autore/Titolo (id)/f.pdf.md
        Converte con MarkItDown; PDF senza testo → pdftotext; se il PDF è
        scansionato non scrive nulla ed esce con codice 3 (serve OCR di pagine scelte).
        Non sovrascrive e non cancella mai niente; non scrive mai dentro la Biblioteca.
libro → cerca nel catalogo Calibre (metadata.db, sola lettura) per titolo o autore
        e stampa id, autore, titolo, formati e percorso dei file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

def _var(nome):
    v = os.environ.get(nome)
    if not v:
        raise SystemExit(f"manca la variabile {nome}: carica prima env.sh (. \"<plugin>/scripts/env.sh\")")
    return Path(v)


V = _var("VW")
B = _var("BW")
CACHE_BIB = V / "3 - Estructura" / ".md_biblioteca"
MIN_CAR_PAGINA = 200  # sotto questa media il PDF si considera scansionato
MIN_BYTE_CACHE = 200  # una cache più piccola è vuota (solo intestazione): vale come assente


def _dest(src: Path) -> Path:
    src = src.resolve()
    try:
        return CACHE_BIB / src.relative_to(B.resolve()).as_posix().__add__(".md")
    except ValueError:
        pass
    parti = src.parts
    if "Recursos" in parti:
        i = len(parti) - 1 - parti[::-1].index("Recursos")
        base = Path(*parti[: i + 1])
        rel = Path(*parti[i + 1 :])
        if rel.parts and rel.parts[0] == ".md_cache":
            raise SystemExit(f"è già un .md di cache: {src}")
        return base / ".md_cache" / (rel.as_posix() + ".md")
    raise SystemExit(f"fuori da Recursos e Biblioteca: {src}")


def _pagine_pdf(src: Path) -> int:
    try:
        out = subprocess.run(["pdfinfo", str(src)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        for riga in out.splitlines():
            if riga.startswith("Pages:"):
                return int(riga.split()[1])
    except (OSError, ValueError):
        pass
    return 0


def _converti(src: Path) -> tuple[str, str]:
    testo, metodo = "", "markitdown"
    try:
        from markitdown import MarkItDown

        testo = MarkItDown().convert(str(src)).text_content or ""
    except Exception as e:  # noqa: BLE001
        print(f"markitdown non riuscito: {e}", file=sys.stderr)
    if src.suffix.lower() == ".pdf":
        pagine = max(_pagine_pdf(src), 1)
        if len(testo.strip()) / pagine < MIN_CAR_PAGINA and shutil.which("pdftotext"):
            r = subprocess.run(["pdftotext", "-layout", str(src), "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            if len(r.stdout.strip()) > len(testo.strip()):
                testo, metodo = r.stdout, "pdftotext -layout"
        if len(testo.strip()) / pagine < MIN_CAR_PAGINA:
            print(f"SCANSIONATO: {src} ({pagine} pp.) — niente testo; servono OCR o lettura a vista delle sole pagine utili.", file=sys.stderr)
            raise SystemExit(3)
    if not testo.strip():
        print(f"VUOTO: nessun testo da {src}", file=sys.stderr)
        raise SystemExit(3)
    return testo, metodo


def cmd_file(ruta: str) -> None:
    src = Path(ruta)
    if not src.is_file():
        raise SystemExit(f"file non trovato: {src}")
    est = src.suffix.lower()
    if est in {".md", ".txt"}:  # già leggibile: si legge l'originale
        print(src.as_posix())
        return
    if est in {".mp3", ".m4a", ".wav", ".ogg", ".mp4", ".aac", ".flac"}:
        raise SystemExit(f"audio: non si converte (trascrizioni = compito di Ariel): {src}")
    dest = _dest(src)
    if dest.is_file() and dest.stat().st_size >= MIN_BYTE_CACHE:
        print(dest.as_posix())
        return
    vuota = dest.is_file()
    testo, metodo = _converti(src)
    oggi = dt.date.today().isoformat()
    testa = f"<!-- preparato da Sofia · metodo: {metodo} · affidabilita: alta · pagine: tutte · {oggi} -->\n"
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dest.parent, prefix=f".{dest.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(testa + testo)
        if dest.exists() and not (vuota and dest.stat().st_size < MIN_BYTE_CACHE):  # creato da altri nel frattempo
            os.unlink(tmp)
        else:
            os.replace(tmp, dest)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    print(dest.as_posix())


def cmd_libro(termine: str, massimo: int) -> None:
    db = (B / "metadata.db").as_posix()
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    like = f"%{termine}%"
    righe = con.execute(
        """SELECT b.id, b.title, b.path,
                  (SELECT group_concat(a.name, '; ') FROM authors a
                     JOIN books_authors_link l ON l.author = a.id WHERE l.book = b.id)
           FROM books b
           WHERE b.title LIKE ? OR b.id IN (
               SELECT l.book FROM books_authors_link l JOIN authors a ON a.id = l.author WHERE a.name LIKE ?)
           ORDER BY b.title LIMIT ?""",
        (like, like, massimo),
    ).fetchall()
    for bid, titolo, path, autori in righe:
        print(f"[{bid}] {autori} — {titolo}")
        for fmt, nome in con.execute("SELECT format, name FROM data WHERE book = ?", (bid,)):
            f = B / path / f"{nome}.{fmt.lower()}"
            cache = CACHE_BIB / path / f"{nome}.{fmt.lower()}.md"
            print(f"    {fmt}: {f.as_posix()}" + ("   (cache: sì)" if cache.is_file() else ""))
    if not righe:
        print("nessun libro trovato")


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    pf = sub.add_parser("file")
    pf.add_argument("ruta")
    pl = sub.add_parser("libro")
    pl.add_argument("termine")
    pl.add_argument("--max", type=int, default=15)
    a = p.parse_args()
    if a.cmd == "file":
        cmd_file(a.ruta)
    else:
        cmd_libro(a.termine, a.max)


if __name__ == "__main__":
    main()
