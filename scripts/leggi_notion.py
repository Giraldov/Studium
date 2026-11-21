"""Legge una pagina Notion (SOLA LETTURA) con l'integrazione dell'utente e la salva come Markdown semplice.

Uso:  $PY -B "$M/leggi_notion.py" PAGE_ID DESTINO.md [--json DESTINO.json]

- Serve ad A6 (controllo dopo la pubblicazione, con `confronta_notion.py`) e a «configura Studium».
- Solo richieste GET (pagina e blocchi figli, ricorsivo). Non modifica nulla in Notion.
- Il token si legge dal Gestore credenziali di Windows (come in inserisci_notion.py) e non si stampa mai.
- Immagini/PDF/file: riga «[tipo: nome | url firmato]» (gli url scadono: scaricare subito se servono).
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.request

API = "https://api.notion.com/v1"; VER = "2022-06-28"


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


def id_pagina(testo):
    """I 32 caratteri esadecimali dell'ID da un URL o da un ID con o senza trattini."""
    coda = testo.rstrip("/").split("/")[-1].split("?")[0]
    esa = re.sub(r"[^0-9a-fA-F]", "", coda if re.fullmatch(r"[0-9a-fA-F-]{32,36}", coda) else coda.split("-")[-1])
    return esa[-32:].lower()


def get(path):
    r = urllib.request.Request(API + path, headers={"Authorization": f"Bearer {tok()}", "Notion-Version": VER})
    for tentativo in range(4):
        try:
            with urllib.request.urlopen(r, timeout=120) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and tentativo < 3:
                time.sleep(2 * (tentativo + 1)); continue
            sys.exit(f"ERRORE Notion {e.code}: {e.read().decode()[:300]}")


def figli(bid):
    out, cur = [], None
    while True:
        d = get(f"/blocks/{bid}/children?page_size=100" + (f"&start_cursor={cur}" if cur else ""))
        out += d["results"]
        if not d.get("has_more"):
            return out
        cur = d["next_cursor"]


def rt(lista):
    s = ""
    for t in lista or []:
        x = t.get("plain_text", "")
        a = t.get("annotations", {})
        if a.get("code"): x = f"`{x}`"
        if a.get("bold"): x = f"**{x}**"
        if a.get("italic"): x = f"_{x}_"
        if t.get("href"): x = f"[{x}]({t['href']})"
        s += x
    return s


PREF = {"heading_1": "# ", "heading_2": "## ", "heading_3": "### ", "bulleted_list_item": "- ",
        "numbered_list_item": "1. ", "to_do": "- [ ] ", "quote": "> ", "toggle": "▸ "}


def blocco(b, liv, out):
    t = b["type"]; x = b.get(t, {}); ind = "  " * liv
    if t in ("paragraph", *PREF):
        out.append(ind + PREF.get(t, "") + rt(x.get("rich_text")))
    elif t == "callout":
        ic = (x.get("icon") or {}).get("emoji", "")
        righe = rt(x.get("rich_text")).split("\n")  # a capo interni: ogni riga resta nel riquadro
        out.append(f"{ind}> [!callout {ic}] " + righe[0])
        out += [f"{ind}> " + r for r in righe[1:]]
    elif t == "code":
        out += [ind + "```" + x.get("language", ""), rt(x.get("rich_text")), ind + "```"]
    elif t in ("image", "pdf", "file", "audio", "video"):
        f = x.get("file") or x.get("external") or {}
        nome = x.get("name") or rt(x.get("caption")) or ""
        out.append(f"{ind}[{t}: {nome} | {f.get('url', '')}]")
    elif t == "divider":
        out.append(ind + "---")
    elif t == "equation":
        out.append(ind + "$$" + x.get("expression", "") + "$$")
    elif t == "table_row":
        out.append(ind + "| " + " | ".join(rt(c) for c in x.get("cells", [])) + " |")
    elif t == "child_page":
        out.append(f"{ind}[sottopagina: {x.get('title', '')} | {b['id']}]")
    elif t in ("bookmark", "embed", "link_preview"):
        out.append(f"{ind}[{t}: {x.get('url', '')}]")
    elif t not in ("column_list", "column", "table", "synced_block"):
        out.append(f"{ind}[blocco {t}]")
    if b.get("has_children") and t != "child_page":
        if t == "column":
            out.append(ind + "<!-- colonna -->")
        b["children"] = figli(b["id"])  # così anche --json contiene i blocchi annidati
        for c in b["children"]:
            blocco(c, liv + (0 if t in ("column_list", "column", "table", "synced_block") else 1), out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("page"); ap.add_argument("destino"); ap.add_argument("--json")
    a = ap.parse_args()
    pid = id_pagina(a.page)
    pag = get(f"/pages/{pid}")
    titolo = "".join(t.get("plain_text", "") for p in pag["properties"].values() if p["type"] == "title" for t in p["title"])
    blocchi = figli(pid); out = [f"<!-- notion {pid} · {pag.get('last_edited_time')} -->", f"# {titolo}", ""]
    for b in blocchi:
        blocco(b, 0, out)
    os.makedirs(os.path.dirname(os.path.abspath(a.destino)), exist_ok=True)
    with open(a.destino, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"page": pag, "blocchi": blocchi}, f, ensure_ascii=False)
    parole = sum(len(r.split()) for r in out)
    print(json.dumps({"page": pid, "titolo": titolo, "blocchi": len(blocchi), "parole": parole, "file": a.destino}, ensure_ascii=False))
