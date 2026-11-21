"""Confronta una nota di Obsidian con la sua pagina di Notion dopo la pubblicazione (SOLA LETTURA in Notion).

Uso (da Git Bash, dopo env.sh):
    $PY -B "$M/confronta_notion.py" NOTA.md PAGE_ID_o_URL [--tolleranza 0.08]

Rigenera il Markdown atteso con `nota_a_notion.py`, legge la pagina con l'integrazione (come `leggi_notion.py`) e
controlla: titoli (stessi e nello stesso ordine), riquadri, righe di tabella, blocchi audio/PDF/immagine/file,
quantità di testo, segnaposto «⟦file: …⟧» o «file non disponibile» rimasti.
Stampa un JSON: {"ok": true|false, "differenze": [...], "misure": {...}}. Codice di uscita 0 se ok, 1 se no.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leggi_notion  # noqa: E402
import nota_a_notion  # noqa: E402


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\\([\[\]<>*_.])", r"\1", s)           # escape del Markdown di Notion
    s = re.sub(r"[*_`]+", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def parole(righe: list[str]) -> int:
    t = " ".join(righe)
    t = re.sub(r"<[^>]+>", " ", t)                      # etichette <callout>, <audio …/>
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"[|#>*_`\\\-]+", " ", t)
    return len(t.split())


def atteso(nota: str) -> dict:
    _, corpo = nota_a_notion.leggi(nota)
    mappa = {nome: "API" for nome, _ in nota_a_notion.incorporati(corpo)}
    md = nota_a_notion.conv(nota, mappa)
    righe = md.split("\n")
    testo = [r for r in righe if not r.startswith("⟦file:")]
    return {
        "titoli": [norm(re.sub(r"^#+\s*", "", r)) for r in righe if re.match(r"^#{1,3}\s", r)],
        "riquadri": sum(1 for r in righe if r.startswith("<callout")),
        "righe_tabella": sum(1 for r in righe if r.startswith("|") and not re.match(r"^\|[\s\-|:]+\|$", r)),
        "media": sum(1 for r in righe if r.startswith("⟦file:")),
        "parole": parole(testo),
    }


def trovato(page: str) -> dict:
    pid = leggi_notion.id_pagina(page)
    out: list[str] = []
    conteggio = {"riquadri": 0, "righe_tabella": 0, "media": 0}
    titoli: list[str] = []

    def visita(b, liv):
        t = b["type"]
        if t == "callout":
            conteggio["riquadri"] += 1
        elif t == "table_row":
            conteggio["righe_tabella"] += 1
        elif t in ("audio", "pdf", "file", "image", "video"):
            conteggio["media"] += 1
        elif t in ("heading_1", "heading_2", "heading_3"):
            titoli.append(norm(leggi_notion.rt(b[t].get("rich_text"))))
        n = len(out)
        figli_prima = b.get("has_children")
        b2 = dict(b, has_children=False)
        leggi_notion.blocco(b2, liv, out)
        if t in ("audio", "pdf", "file", "image", "video"):
            del out[n:]                                   # il nome e l'URL del file non sono testo della nota
        if figli_prima and t != "child_page":
            for c in leggi_notion.figli(b["id"]):
                visita(c, liv + 1)

    for b in leggi_notion.figli(pid):
        visita(b, 0)
    testo = "\n".join(out)
    return {"titoli": titoli, **conteggio, "parole": parole(out),
            "segnaposto": len(re.findall(r"⟦file:", testo)),
            "non_disponibili": len(re.findall(r"file non disponibile", testo))}


def sottosequenza(a: list[str], b: list[str]) -> list[str]:
    """Titoli di `a` che non compaiono in `b` rispettando l'ordine."""
    mancanti, i = [], 0
    for t in a:
        try:
            i = b.index(t, i) + 1
        except ValueError:
            mancanti.append(t)
    return mancanti


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("nota"); ap.add_argument("page"); ap.add_argument("--tolleranza", type=float, default=0.08)
    a = ap.parse_args()
    att, tro = atteso(a.nota), trovato(a.page)
    diff = []
    manc = sottosequenza(att["titoli"], tro["titoli"])
    if manc:
        diff.append(f"titoli mancanti o fuori ordine in Notion: {manc[:8]}" + (" …" if len(manc) > 8 else ""))
    for k, nome in (("riquadri", "riquadri"), ("righe_tabella", "righe di tabella"), ("media", "blocchi audio/PDF/file")):
        if att[k] != tro[k]:
            diff.append(f"{nome}: attesi {att[k]}, in Notion {tro[k]}" + (f" (+{tro['segnaposto']} segnaposto in sospeso)" if k == "media" and tro["segnaposto"] else ""))
    if att["parole"]:
        scarto = (tro["parole"] - att["parole"]) / att["parole"]
        if abs(scarto) > a.tolleranza:
            diff.append(f"testo: attese ~{att['parole']} parole, in Notion {tro['parole']} ({scarto:+.0%})")
    if tro["segnaposto"]:
        diff.append(f"{tro['segnaposto']} segnaposto «⟦file: …⟧» rimasti (file non caricati)")
    if tro["non_disponibili"]:
        diff.append(f"{tro['non_disponibili']} «file non disponibile»")
    print(json.dumps({"ok": not diff, "differenze": diff,
                      "misure": {"attese": {k: v for k, v in att.items() if k != "titoli"} | {"titoli": len(att["titoli"])},
                                 "notion": {k: v for k, v in tro.items() if k != "titoli"} | {"titoli": len(tro["titoli"])}}},
                     ensure_ascii=False, indent=1))
    return 0 if not diff else 1


if __name__ == "__main__":
    sys.exit(main())
