#!/usr/bin/env python3
"""Carica un file in Notion con il token dell'utente e lo inserisce nella pagina (audio e file > 20 MiB).

Uso:
  python3 inserisci_notion.py PAGE_ID RUTA [--nome NOME] [--titolo TITOLO] [--segnaposto NOME_NELLA_NOTA]

- Token: Gestore credenziali di Windows (`$CREDENZIALE_NOTION`), letto con `credenziali.py` di questa cartella; nessun file.
- Gli audio si caricano ORIGINALI, senza compressione (decisione del 2026-11-02). Eccezione (2026-11-20): un `.flac`
  resta nel vault e qui si carica la sua copia MP3 a 192 kbps, con `--segnaposto "NOME.flac"` (il nome scritto nella nota).
- ≤ 20 MiB: subida single_part; > 20 MiB: multi_part a pezzi di 10 MiB (limite del piano: 5 GB).
- Il blocco va nel posto del segnaposto «⟦file: NOME⟧» che nota_a_notion.py scrive per i file
  con valore "API" nella mappa; il segnaposto poi si cancella. Senza segnaposto: errore.
- Errori di rete (connessione chiusa, timeout, 429, 5xx): ogni richiesta si ritenta fino a 4 volte con attesa crescente.
"""
import argparse, json, mimetypes, os, sys, time, urllib.error, urllib.request, uuid

API = "https://api.notion.com/v1"; VER = "2022-06-28"; PEZZO = 10 * 1048576
AUD = (".mp3", ".m4a", ".wav", ".ogg", ".aac", ".flac")

def tok():
    """Token dell'integrazione dal Gestore credenziali di Windows (mai da file, mai stampato)."""
    t = None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # credenziali.py sta accanto
        import credenziali
        t = credenziali.leggi(credenziali.NOME_NOTION)
    except (KeyError, ImportError, OSError, AttributeError):
        pass
    if not t:
        sys.exit("ERRORE: nessun token di Notion nel Gestore credenziali di Windows: l'operazione resta in sospeso")
    return t.strip()

def req(metodo, path, body=None, files=None):
    h = {"Authorization": f"Bearer {tok()}", "Notion-Version": VER}
    data = None
    if files is not None:
        b = uuid.uuid4().hex; parti = []
        for k, v in files.items():
            if isinstance(v, tuple):
                nome, cont, ct = v
                parti.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{nome}"\r\nContent-Type: {ct}\r\n\r\n'.encode() + cont + b"\r\n")
            else:
                parti.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        data = b"".join(parti) + f"--{b}--\r\n".encode()
        h["Content-Type"] = f"multipart/form-data; boundary={b}"
    elif body is not None:
        data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
    for tentativo in range(4):
        r = urllib.request.Request(API + path, data=data, headers=h, method=metodo)
        try:
            with urllib.request.urlopen(r, timeout=300) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and tentativo < 3:
                time.sleep(5 * (tentativo + 1)); continue
            sys.exit(f"ERRORE Notion {e.code}: {e.read().decode()[:300]}")
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as e:
            if tentativo < 3:
                print(f"rete: {str(e)[:80]} — nuovo tentativo {tentativo + 2}/4", file=sys.stderr)
                time.sleep(5 * (tentativo + 1)); continue
            sys.exit(f"ERRORE di rete dopo 4 tentativi: {str(e)[:200]}")

def figli(pid):
    out, cur = [], None
    while True:
        d = req("GET", f"/blocks/{pid}/children?page_size=100" + (f"&start_cursor={cur}" if cur else ""))
        out += d["results"]
        if not d.get("has_more"): return out
        cur = d["next_cursor"]

def testo(b):
    x = b.get(b["type"], {})
    return "".join(t.get("plain_text", "") for t in x.get("rich_text", []))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("page"); ap.add_argument("ruta")
    ap.add_argument("--nome"); ap.add_argument("--titolo"); ap.add_argument("--segnaposto")
    a = ap.parse_args()
    nome = a.nome or os.path.basename(a.ruta); f = a.ruta
    ct = mimetypes.guess_type(nome)[0] or "application/octet-stream"
    if nome.lower().endswith(".m4a"): ct = "audio/mp4"
    size = os.path.getsize(f)
    # segnaposto prima di caricare (così un errore non lascia file orfani)
    segn = f"⟦file: {a.segnaposto or a.nome or os.path.basename(a.ruta)}⟧"
    blocchi = figli(a.page.replace("-", ""))
    pb = next((b for b in blocchi if segn in testo(b)), None)
    if not pb: sys.exit(f"ERRORE: segnaposto «{segn}» non trovato nella pagina")
    if size <= 20 * 1048576:
        fu = req("POST", "/file_uploads", {"filename": nome, "content_type": ct})
        with open(f, "rb") as h: req("POST", f"/file_uploads/{fu['id']}/send", files={"file": (nome, h.read(), ct)})
    else:
        n = -(-size // PEZZO)
        fu = req("POST", "/file_uploads", {"mode": "multi_part", "number_of_parts": n, "filename": nome, "content_type": ct})
        with open(f, "rb") as h:
            for i in range(1, n + 1):
                req("POST", f"/file_uploads/{fu['id']}/send", files={"file": (nome, h.read(PEZZO), ct), "part_number": str(i)})
        fu = req("POST", f"/file_uploads/{fu['id']}/complete")
    tipo = "audio" if nome.lower().endswith(AUD) else "pdf" if nome.lower().endswith(".pdf") else "file"
    blk = {"type": tipo, tipo: {"type": "file_upload", "file_upload": {"id": fu["id"]}}}
    if a.titolo and tipo != "audio":
        blk[tipo]["caption"] = [{"type": "text", "text": {"content": a.titolo}}]
    req("PATCH", f"/blocks/{a.page.replace('-', '')}/children", {"after": pb["id"], "children": [blk]})
    req("DELETE", f"/blocks/{pb['id']}")
    print(f"OK {nome}: {size/1048576:.1f} MiB inserito ({tipo})")
