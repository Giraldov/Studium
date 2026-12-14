"""Stato delle note di lezione del vault e, con i dati di Notion, elenco di quelle da (ri)pubblicare (A7).

Uso (da Git Bash, dopo env.sh):
    $PY -B "$M/stato_note.py"                                  elenco JSON di tutte le note (frontmatter e data di modifica)
    $PY -B "$M/stato_note.py" --notion notion.json --out ripubblicare.json

notion.json: lista di pagine del data source, una per pagina con `Origen Obsidian` non vuoto:
    [{"nombre": "HIS101 - 06", "revision": "Borrador", "ultima_edicion": "2026-11-20T18:02:00.000Z",
      "url": "https://…", "origen": "HIS101 - Storia della Chiesa 1 / HIS101 - 06"}]

Regole (A7): va ripubblicata la nota con Estado ≠ Revisión; oppure modificata più di 15 minuti dopo l'ultima
pubblicazione (`Publicado:` del frontmatter se c'è, altrimenti `ultima_edicion` di Notion); oppure con Estado ma senza
`Notion:` (mai pubblicata). Le materie private non si pubblicano. Non scrive nulla nel vault.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

MARGINE = dt.timedelta(minutes=15)
VECCHI = {"raw": "borrador", "publicado": "revisado"}
ORDINE = ["borrador", "revisado", "verificado"]


def frontmatter(p: Path) -> dict:
    """Sottoinsieme di YAML: `chiave: valore` e liste `  - voce`. I valori restano testo."""
    try:
        t = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    if not t.startswith("---"):
        return {}
    fine = t.find("\n---", 3)
    if fine < 0:
        return {}
    out, chiave = {}, None
    for riga in t[3:fine].splitlines():
        m = re.match(r"^([A-Za-zÀ-ÿ_][\wÀ-ÿ ]*):\s*(.*)$", riga)
        if m:
            chiave, v = m.group(1).strip(), m.group(2).strip()
            if v.startswith("[") and v.endswith("]"):
                out[chiave] = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
            else:
                out[chiave] = v.strip("\"'")
            continue
        m = re.match(r"^\s+-\s+(.*)$", riga)
        if m and chiave:
            if not isinstance(out.get(chiave), list):
                out[chiave] = [] if not out.get(chiave) else [out[chiave]]
            out[chiave].append(m.group(1).strip().strip("\"'"))
    return out


def lista(v) -> list[str]:
    if v is None or v == "":
        return []
    return [x for x in (v if isinstance(v, list) else [v]) if x]


def note_del_vault(vault: Path, private: list[str]) -> list[dict]:
    cartelle = [p for p in (vault / "1 - Raw Notes" / "Materias").glob("*") if p.is_dir()]
    cartelle += [p for p in (vault / "2 - Indexes").glob("*/*/*") if p.is_dir()]
    out = []
    for c in sorted(cartelle):
        if " - " not in c.name:
            continue
        codice = c.name.split(" - ")[0]
        if any(x and (x == codice or x.lower() in c.name.lower()) for x in private):
            continue
        for f in sorted(c.glob(f"{codice} - *.md")):
            resto = f.stem[len(codice) + 3:]
            if not (re.fullmatch(r"\d{2,3}", resto) or resto.startswith("Esame")):
                continue
            fm = frontmatter(f)
            stati = [VECCHI.get(s.lower(), s.lower()) for s in lista(fm.get("Estado"))]
            out.append({
                "nota": f.stem, "materia": c.name, "percorso": f.as_posix(),
                "estado_originale": lista(fm.get("Estado")),
                "estado": max(stati, key=lambda s: ORDINE.index(s) if s in ORDINE else -1) if stati else "",
                "notion": (fm.get("Notion") or "") if not isinstance(fm.get("Notion"), list) else (fm["Notion"][0] if fm["Notion"] else ""),
                "publicado": fm.get("Publicado") or "",
                "modificata": dt.datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
            })
    return out


def _quando(testo: str) -> dt.datetime | None:
    """Data-ora locale (senza fuso) da `AAAA-MM-GG HH:MM` o da un ISO di Notion (UTC)."""
    if not testo:
        return None
    testo = str(testo).strip()
    try:
        if "T" in testo:
            d = dt.datetime.fromisoformat(testo.replace("Z", "+00:00"))
            return d.astimezone().replace(tzinfo=None) if d.tzinfo else d
        return dt.datetime.strptime(testo[:16], "%Y-%m-%d %H:%M")
    except ValueError:
        try:
            return dt.datetime.strptime(testo[:10], "%Y-%m-%d")
        except ValueError:
            return None


def ripubblicare(note: list[dict], pagine: list[dict]) -> dict:
    per_origine = {(p.get("origen") or "").strip(): p for p in pagine if p.get("origen")}
    per_url = {re.sub(r"[^0-9a-f]", "", (p.get("url") or "").split("/")[-1].split("?")[0].lower())[-32:]: p for p in pagine if p.get("url")}
    rip, normalizzare, avvisi = [], [], []
    for n in note:
        orig = n["estado_originale"]
        if len(orig) > 1 or any(s.lower() in VECCHI for s in orig):
            normalizzare.append({"nota": n["nota"], "percorso": n["percorso"], "prima": orig, "dopo": n["estado"]})
        if not n["estado"]:
            continue
        pag = None
        if n["notion"]:
            pag = per_url.get(re.sub(r"[^0-9a-f]", "", n["notion"].split("/")[-1].split("?")[0].lower())[-32:])
        if pag is None:
            pag = per_origine.get(f'{n["materia"]} / {n["nota"]}')
        voce = {"nota": n["nota"], "materia": n["materia"], "url": n["notion"] or (pag or {}).get("url", ""),
                "estado": n["estado"], "nuova": False}
        if not n["notion"]:
            if pag:   # la pagina esiste già (stesso Origen Obsidian): non è nuova, manca solo l'URL nella nota
                rip.append(dict(voce, motivo="pagina esistente, campo Notion vuoto nella nota"))
            else:
                rip.append(dict(voce, motivo="mai pubblicata", nuova=True))
            continue
        if pag is None:
            avvisi.append(f'{n["nota"]}: ha `Notion:` ma la pagina non è nel data source (controllare a mano)')
            continue
        if (pag.get("revision") or "").strip().lower() != n["estado"]:
            rip.append(dict(voce, motivo="Estado cambiato"))
            continue
        rif = _quando(n["publicado"]) or _quando(pag.get("ultima_edicion"))
        mod = _quando(n["modificata"])
        if rif and mod and mod > rif + MARGINE:
            rip.append(dict(voce, motivo="modificata dopo la pubblicazione"))
    return {"ripubblicare": rip, "da_normalizzare": normalizzare, "avvisi": avvisi}


def _norma(p: str) -> str:
    """Percorso confrontabile: barre `/`, forma Git Bash `/c/…` come `c:/…`, senza barra finale; minuscolo solo su Windows."""
    p = str(p or "").replace("\\", "/").rstrip("/")
    m = re.match(r"^/([a-zA-Z])(/.*)?$", p)
    if m:
        p = m.group(1) + ":" + (m.group(2) or "")
    return p.lower() if os.name == "nt" else p


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--notion", type=Path)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    v = os.environ.get("VW")
    if not v:
        raise SystemExit('manca la variabile VW: carica prima env.sh (. "<plugin>/scripts/env.sh")')
    private = [x.strip() for x in os.environ.get("MATERIE_PRIVATE", "").split(",") if x.strip()]
    note = note_del_vault(Path(v), private)
    if not a.notion:
        print(json.dumps(note, ensure_ascii=False, indent=1))
        return
    pagine = json.loads(a.notion.read_text(encoding="utf-8"))
    ris = ripubblicare(note, pagine)
    # file rimasti in sospeso in un'esecuzione precedente (li scrive A6)
    sospesi = Path(os.environ.get("LAVORO", "")) / "ariel" / "in_sospeso.json"
    if os.environ.get("LAVORO") and sospesi.is_file():
        try:
            voci = json.loads(sospesi.read_text(encoding="utf-8"))
            if not isinstance(voci, list):
                voci = [voci]
            # solo le voci di questo vault (env V) o senza campo «vault» (1.3.x); le altre restano nel file
            mio = {_norma(os.environ.get("V")), _norma(v)} - {""}   # forma Git Bash (V) e forma Windows (VW)
            ris["in_sospeso"] = [x for x in voci if not isinstance(x, dict) or not x.get("vault") or _norma(x["vault"]) in mio]
        except ValueError:
            ris["avvisi"].append(f"in_sospeso.json illeggibile: {sospesi.as_posix()}")
    if a.out:
        a.out.write_text(json.dumps(ris["ripubblicare"], ensure_ascii=False, indent=1), encoding="utf-8")
    conteggio = {}
    for r in ris["ripubblicare"]:
        conteggio[r["motivo"]] = conteggio.get(r["motivo"], 0) + 1
    print(json.dumps({"note_lette": len(note), "pagine_notion": len(pagine), "per_motivo": conteggio,
                      "ripubblicare": [f'{r["nota"]} ({r["motivo"]})' for r in ris["ripubblicare"]],
                      "da_normalizzare": ris["da_normalizzare"], "in_sospeso": ris.get("in_sospeso", []),
                      "avvisi": ris["avvisi"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
