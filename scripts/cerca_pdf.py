"""Cerca testo in un documento convertito da MarkItDown.

Uso:
    python3 -B cerca_pdf.py RUTA PATRON [PATRON ...] [--contesto N]
        [--max N] [--cache DIR] [--testo]
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys
import tempfile
from pathlib import Path


def _configura_stdout() -> None:
    """Forza UTF-8 anche sulle console Windows."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


def _cache_dir(value: str | None) -> Path:
    """Determina la cartella cache secondo la precedenza documentata."""
    selected = value or os.environ.get("CERCA_PDF_CACHE")
    if selected:
        return Path(selected).expanduser()
    return Path(tempfile.gettempdir()) / "cerca_pdf_cache"


def _cache_path(source: Path, cache_dir: Path) -> Path:
    """Crea un nome stabile usando percorso e metadati del file."""
    stat = source.stat()
    identity = f"{source.resolve()}\0{stat.st_size}\0{stat.st_mtime_ns}".encode(
        "utf-8"
    )
    digest = hashlib.sha1(identity).hexdigest()
    return cache_dir / f"{digest}.md"


def _converti(source: Path, destination: Path) -> tuple[Path, bool]:
    """Legge la cache o converte il documento in modo atomico."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_file():
        return destination, True

    try:
        from markitdown import MarkItDown

        text = MarkItDown().convert(str(source)).text_content
    except Exception as error:
        raise RuntimeError(f"conversione fallita: {error}") from error

    temporary_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_name = temporary.name
            temporary.write(text)
        os.replace(temporary_name, destination)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)
    return destination, False


def _argomenti() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Cerca espressioni regolari nel testo convertito da MarkItDown."
    )
    parser.add_argument("ruta", type=Path)
    parser.add_argument("patrones", nargs="+")
    parser.add_argument("--contesto", type=int, default=250)
    parser.add_argument("--max", dest="maximum", type=int, default=15)
    parser.add_argument("--cache")
    parser.add_argument("--testo", action="store_true")
    return parser.parse_args()


def _imprime_resultados(
    text: str,
    patterns: list[str],
    compiled: list[re.Pattern[str]],
    context: int,
    maximum: int,
) -> None:
    """Stampa i risultati di ogni pattern, mantenendo il conteggio completo."""
    for label, expression in zip(patterns, compiled):
        matches = list(expression.finditer(text))
        for match in matches[:maximum]:
            start = max(0, match.start() - context)
            end = min(len(text), match.end() + context)
            excerpt = " ".join(text[start:end].split())
            page = ""
            if "\f" in text:
                page = f" p.{text.count(chr(12), 0, match.start()) + 1}"
            print(f"[{label}]{page} @{match.start()}: …{excerpt}…")
        print(f"[{label}] totale: {len(matches)}")


def main() -> int:
    _configura_stdout()
    args = _argomenti()

    if not args.ruta.is_file():
        print(f"file inesistente: {args.ruta}", file=sys.stderr)
        return 2
    if args.contesto < 0 or args.maximum < 0:
        print("--contesto e --max devono essere >= 0", file=sys.stderr)
        return 2

    compiled: list[re.Pattern[str]] = []
    for pattern in args.patrones:
        try:
            compiled.append(re.compile(pattern, re.IGNORECASE))
        except re.error as error:
            print(f"regex invalida {pattern!r}: {error}", file=sys.stderr)
            return 4

    destination = _cache_path(args.ruta, _cache_dir(args.cache))
    try:
        cache_file, hit = _converti(args.ruta, destination)
    except (OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 3
    print(f"cache: {'hit' if hit else 'miss'}", file=sys.stderr)

    if args.testo:
        print(cache_file)
        return 0

    try:
        text = cache_file.read_text(encoding="utf-8")
    except OSError as error:
        print(f"lettura cache fallita: {error}", file=sys.stderr)
        return 3
    _imprime_resultados(
        text, args.patrones, compiled, args.contesto, args.maximum
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
