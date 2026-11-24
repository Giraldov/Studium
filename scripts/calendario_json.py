"""Trasforma le risposte crude di `list_events` (Google Calendar) in `calendario.json` per Ariel (A1) e Sofia.

Uso (da Git Bash, dopo env.sh):
    $PY -B "$M/calendario_json.py" RAW.json [RAW2.json …] --out "$L/calendario.json"
        [--da AAAA-MM-GG] [--a AAAA-MM-GG] [--annullata N] [--senza-registrazione N]

RAW: la risposta salvata in un file (anche quello che l'ambiente crea quando la risposta è troppo grande). Forme accettate:
lista di eventi · oggetto con `events` o `items` · involucro MCP con `content[].text` che contiene JSON (anche
annidato come stringa). Eventi di più file e più pagine: unione senza doppioni (per `id`).
Uscita: [{"data","inizio","fine","codice","titolo","colorId","annullata","senza_registrazione","id"}], in ordine.
`codice` = prima riga non vuota di `description` (senza HTML), altrimenti null; `titolo` = `summary`.
Colori: da --annullata/--senza-registrazione, altrimenti dalla riga «Colori del calendario» di $PARAM
(`annullata = colorId 3 · senza registrazione = colorId 11`), altrimenti 3 e 11.
Ore così come arrivano in `dateTime` (HH:MM), senza conversione di fuso: se Google le desse in UTC (`…Z`), data e ore resterebbero in UTC; eventi di tutto il giorno (`date`): inizio e fine null.
Solo libreria standard.
"""
import argparse
import html
import json
import os
import re
import sys


def _eventi(obj, out, profondita=0):
    """Raccoglie ricorsivamente gli eventi da qualunque involucro."""
    if profondita > 6:
        return
    if isinstance(obj, str):
        s = obj.strip()
        if s[:1] in "[{":
            try:
                _eventi(json.loads(s), out, profondita + 1)
            except ValueError:
                pass
        return
    if isinstance(obj, list):
        for x in obj:
            if isinstance(x, dict) and ("start" in x or "summary" in x) and ("id" in x or "summary" in x):
                out.append(x)
            else:
                _eventi(x, out, profondita + 1)
        return
    if isinstance(obj, dict):
        if "start" in obj and ("summary" in obj or "id" in obj) and "content" not in obj:
            out.append(obj)
            return
        for k in ("events", "items", "result", "structuredContent", "content", "text", "data"):
            if k in obj:
                _eventi(obj[k], out, profondita + 1)


def _quando(v):
    """(data, ora|None) da {"dateTime"|"date"} o da una stringa ISO."""
    if isinstance(v, dict):
        if v.get("dateTime"):
            v = v["dateTime"]
        elif v.get("date"):
            return v["date"][:10], None
        else:
            return None, None
    if isinstance(v, str) and v:
        m = re.match(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2}))?", v)
        if m:
            return m.group(1), m.group(2)
    return None, None


def _codice(desc):
    if not desc:
        return None
    t = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>", "\n", desc)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    for riga in t.splitlines():
        riga = riga.strip().replace("\xa0", " ").strip()
        if riga:
            return riga
    return None


def _colori_param():
    ann, sen = 3, 11
    p = os.environ.get("PARAM")
    if p and os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            for riga in f:
                if "Colori del calendario" in riga:
                    m = re.search(r"annullata\s*=\s*colorId\s*(\d+)", riga)
                    if m:
                        ann = int(m.group(1))
                    m = re.search(r"senza registrazione\s*=\s*colorId\s*(\d+)", riga)
                    if m:
                        sen = int(m.group(1))
    return ann, sen


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("raw", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--da")
    ap.add_argument("--a")
    ap.add_argument("--annullata", type=int)
    ap.add_argument("--senza-registrazione", type=int, dest="senza")
    a = ap.parse_args()
    ann, sen = _colori_param()
    ann = a.annullata if a.annullata is not None else ann
    sen = a.senza if a.senza is not None else sen

    grezzi = []
    for p in a.raw:
        try:
            with open(p, encoding="utf-8-sig") as f:
                testo = f.read()
        except OSError as e:
            print(f"ERRORE: {e}", file=sys.stderr)
            return 2
        try:
            dati = json.loads(testo)
        except ValueError as e:
            print(f"ERRORE: {p} non è JSON ({e})", file=sys.stderr)
            return 2
        prima = len(grezzi)
        _eventi(dati, grezzi)
        if len(grezzi) == prima and not (isinstance(dati, list) and not dati):
            print(f"AVVISO: nessun evento riconosciuto in {p}", file=sys.stderr)

    visti, res = set(), []
    for e in grezzi:
        data, ini = _quando(e.get("start"))
        _, fin = _quando(e.get("end"))
        if not data:
            continue
        if a.da and data < a.da:
            continue
        if a.a and data > a.a:
            continue
        eid = e.get("id")
        chiave = eid if eid else (data, ini, e.get("summary"))
        if chiave in visti:
            continue
        visti.add(chiave)
        cid = e.get("colorId", e.get("color_id"))
        cid_s = str(cid) if cid not in (None, "") else None
        tutto_giorno = ini is None
        res.append({
            "data": data,
            "inizio": None if tutto_giorno else ini,
            "fine": None if tutto_giorno else fin,
            "codice": _codice(e.get("description")),
            "titolo": e.get("summary"),
            "colorId": cid_s,
            "annullata": cid_s == str(ann),
            "senza_registrazione": cid_s == str(sen),
            "id": eid,
        })
    res.sort(key=lambda r: (r["data"], r["inizio"] or "", r["titolo"] or "", r["id"] or ""))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in res) + "\n]\n")
    if res:
        print(f"{len(res)} eventi dal {res[0]['data']} al {res[-1]['data']}")
    else:
        print("0 eventi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
