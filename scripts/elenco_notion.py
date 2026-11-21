"""Elenco delle pagine del data source degli appunti in Notion (SOLA LETTURA, per API) → notion.json per A7.

Uso (da Git Bash, dopo env.sh):  $PY -B "$M/elenco_notion.py" "$LW/notion.json"

Interroga il data source `$NOTION_DS` con l'integrazione dell'utente (token dal Gestore credenziali, mai stampato),
tutte le pagine (100 per volta, con cursore), e scrive la lista che `stato_note.py --notion` si aspetta:
    [{"nombre", "revision", "ultima_edicion", "url", "origen"}]   (solo le pagine con «Origen Obsidian» non vuoto)
Stampa un JSON con i conteggi. Senza credenziale esce con un messaggio chiaro (codice 1): allora A7 usa il connettore.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leggi_notion  # noqa: E402  (per il token)

API = "https://api.notion.com/v1"; VER = "2025-09-03"


def post(path, body):
    dati = json.dumps(body).encode()
    for tentativo in range(4):
        r = urllib.request.Request(API + path, data=dati, method="POST", headers={
            "Authorization": f"Bearer {leggi_notion.tok()}", "Notion-Version": VER, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=120) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and tentativo < 3:
                time.sleep(3 * (tentativo + 1)); continue
            sys.exit(f"ERRORE Notion {e.code}: {e.read().decode()[:300]}")
        except (urllib.error.URLError, OSError) as e:
            if tentativo < 3:
                time.sleep(3 * (tentativo + 1)); continue
            sys.exit(f"ERRORE di rete: {str(e)[:200]}")


def testo(p):
    t = p.get("type")
    v = p.get(t)
    if t in ("title", "rich_text"):
        return "".join(x.get("plain_text", "") for x in v or [])
    if t in ("select", "status"):
        return (v or {}).get("name", "")
    return ""


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__); return 2
    ds = (os.environ.get("NOTION_DS") or "").strip()
    if not ds:
        sys.exit("ERRORE: NOTION_DS vuoto in Parametri.md")
    righe, tutte, cur = [], 0, None
    while True:
        d = post(f"/data_sources/{ds}/query", {"page_size": 100, **({"start_cursor": cur} if cur else {})})
        for pag in d.get("results", []):
            tutte += 1
            pr = pag.get("properties", {})
            origen = testo(pr.get("Origen Obsidian", {})).strip()
            if not origen:
                continue
            nombre = next((testo(p) for p in pr.values() if p.get("type") == "title"), "")
            righe.append({"nombre": nombre, "revision": testo(pr.get("Revisión", {})),
                          "ultima_edicion": pag.get("last_edited_time", ""), "url": pag.get("url", ""), "origen": origen})
        if not d.get("has_more"):
            break
        cur = d.get("next_cursor")
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(righe, f, ensure_ascii=False, indent=1)
    print(json.dumps({"pagine_totali": tutte, "con_origen_obsidian": len(righe), "file": sys.argv[1]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
