#!/usr/bin/env python3
"""Converte una nota di lezione (Obsidian) nel Markdown di Notion.

Uso:
  python3 nota_a_notion.py NOTA.md --lista
      elenca i file incorporati (![[...]]) con la ruta trovata in Recursos/
  python3 nota_a_notion.py NOTA.md --map MAP.json [--out FILE]
      genera il Markdown per notion-create-pages / update-page

MAP.json: {"nome file": "<id file-upload> | notion-file-block://… (riuso di un file già in Notion)" | [id parte 1, id parte 2, …] | "API" (file > 20 MiB: segnaposto per inserisci_notion.py)  |  {"id": "...", "titolo": "..."}  |  {"testo": "riga in corsivo"}}
I file non presenti nella mappa diventano «*[file non disponibile: X]*».
--lingua it|es|en: lingua dei testi che inserisce lo script (predefinita: LINGUA_MATERIALE, poi it).
"""
import re, sys, os, json, argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lingua  # noqa: E402

CALL = {"info": ("ℹ️", "blue_bg"), "note": ("📝", "gray_bg"), "important": ("❗", "purple_bg"),
        "warning": ("⚠️", "yellow_bg"), "caution": ("⚠️", "orange_bg"), "todo": ("✅", "green_bg"),
        "quote": ("💬", "gray_bg"), "tip": ("💡", "green_bg"), "danger": ("🚨", "red_bg"),
        "example": ("📋", "gray_bg"), "abstract": ("📄", "gray_bg"), "question": ("❓", "yellow_bg")}
AUD = (".mp3", ".m4a", ".wav", ".ogg", ".aac", ".flac")
IMG = (".png", ".jpg", ".jpeg", ".gif", ".webp")
EMB = re.compile(r"^!\[\[([^\]|#]+)(#[^\]|]*)?(?:\|[^\]]*)?\]\]\s*$")

def leggi(p):
    t = open(p, encoding="utf-8").read()
    parts = t.split("---\n", 2)
    return (parts[1], parts[2]) if t.startswith("---") and len(parts) == 3 else ("", t)

def incorporati(body):
    out = []
    for l in body.split("\n"):
        m = EMB.match(re.sub(r"^(>\s?)+", "", l.strip()))  # anche dentro i riquadri
        if m and m.group(1).strip() not in [x[0] for x in out]:
            out.append((m.group(1).strip(), m.group(2)))
    return out

def trova(nome, nota):
    base = os.path.dirname(os.path.abspath(nota))
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        if nome in files:
            return os.path.join(root, nome)
    return None

def inline(s):
    s = re.sub(r"<(?![a-z/])", r"\\<", s)
    s = re.sub(r"!?\[\[([^\]|#]+?)(?:\.(?:pdf|docx|pptx|md))?(#[^\]|]*)?(?:\|([^\]]+))?\]\]",
               lambda m: "«" + (m.group(3) or m.group(1) + (f" (p. {m.group(2)[6:]})" if (m.group(2) or "").startswith("#page=") else "")) + "»", s)
    s = s.replace("[", "\\[").replace("]", "\\]")
    s = re.sub(r"\bS\.Th\.", "*STh*", s)
    return s

def blocco(nome, anchor, MAP):
    v = MAP.get(nome)
    titolo = os.path.splitext(nome)[0]
    if anchor and anchor.startswith("#page="):
        titolo += f" (p. {anchor[6:]})"
    # una didascalia «01. …» Notion la legge come elenco numerato e rifiuta il blocco
    titolo = re.sub(r"^(\d+)\.", r"\1\\.", titolo)
    if v is None:
        return f"*[file non disponibile: {nome}]*"
    if v == "API":  # file > 20 MiB: segnaposto, poi inserisci_notion.py lo sostituisce
        return f"⟦file: {nome}⟧"
    if isinstance(v, list):  # file diviso in parti (audio lunghi): un blocco per parte
        return "\n\n".join(blocco(nome, anchor, {nome: x}) for x in v)
    if isinstance(v, dict) and "testo" in v:
        return f"*{v['testo']}*"
    if isinstance(v, dict):
        fid, titolo = v["id"], v.get("titolo", titolo)
    else:
        fid = v
    src = fid if fid.startswith("notion-file-block://") else f"file-upload://{fid}"
    ext = os.path.splitext(nome)[1].lower()
    if ext in AUD: return f'<audio source="{src}" />'
    if ext in IMG: return f'<image source="{src}" />'
    if ext == ".pdf": return f'<pdf source="{src}">{titolo}</pdf>'
    return f'<file source="{src}">{titolo}</file>'

def tabella_vuota(l):
    # Notion non accetta celle d'intestazione vuote oltre la prima: le riempie con «—»
    if l.startswith("|") and not re.match(r"^\|[\s\-|:]+\|$", l):
        cells = l.split("|")
        return "|".join(c if (i <= 1 or c.strip() or i == len(cells) - 1) else " — " for i, c in enumerate(cells))
    return l

def riquadro(bl, MAP):
    """Righe dentro un riquadro. Gli incorporati diventano: immagini → blocco (se caricate);
    pagine di PDF e altri file → un rimando in corsivo, con le pagine consecutive dello stesso file unite
    (il PDF intero è già nelle Dispensas)."""
    res = []; rif = None  # rif = [nome, [pagine]]
    def chiudi():
        nonlocal rif
        if rif:
            nome, pp = rif
            t = os.path.splitext(nome)[0]
            if pp: t += (", p. " if len(pp) == 1 else ", pp. ") + ", ".join(pp)
            res.append(f"*→ {inline(t)}*"); rif = None
    for b in bl:
        m = EMB.match(b.strip())
        if m:
            nome, anc = m.group(1).strip(), m.group(2) or ""
            if os.path.splitext(nome)[1].lower() in IMG and nome in MAP:
                chiudi(); res.append(blocco(nome, anc, MAP)); continue
            pg = anc[6:] if anc.startswith("#page=") else None
            if rif and rif[0] == nome:
                if pg: rif[1].append(pg)
            else:
                chiudi(); rif = [nome, [pg] if pg else []]
            continue
        chiudi()
        res.append(inline(b) if b.strip() else "")
    chiudi()
    return res

def conv(nota, MAP, lang=None):
    _, body = leggi(nota)
    lines = body.split("\n"); out = []; i = 0; prev_table = False
    while i < len(lines):
        l = lines[i]
        m = EMB.match(l.strip())
        if m:
            out.append(blocco(m.group(1).strip(), m.group(2), MAP)); i += 1; continue
        m = re.match(r"^>\s*\[!(\w+)\][-+]?\s*(.*)$", l)
        if m:
            icon, col = CALL.get(m.group(1).lower(), ("📌", "gray_bg")); title = m.group(2).strip()
            bl = []; i += 1
            while i < len(lines) and lines[i].startswith(">"):
                bl.append(re.sub(r"^>\s?", "", lines[i])); i += 1
            # riquadro riservato a Obsidian (es. «Soluzioni per l'autocorrezione … solo in Obsidian»): non si pubblica
            # (l'etichetta si riconosce in qualsiasi lingua)
            if any(re.search(re.escape(e), title, re.I) for e in lingua.tutte("solo_obsidian")): continue
            out.append(f'<callout icon="{icon}" color="{col}">')
            out.append(f"**{inline(title)}**" if title else inline(bl.pop(0)) if bl else "")
            if bl:
                out.append("")
                out += riquadro(bl, MAP)
            out.append("</callout>"); continue
        lead = re.match(r"^\t+", l)
        if lead: l = "    " * len(lead.group(0)) + l[len(lead.group(0)):]
        l = re.sub(r"^(\s*)[*+] ", r"\1- ", l)
        if re.match(r"^-{4,}\s*$", l): l = "---"
        is_table = l.startswith("|")
        if is_table and not prev_table: l = tabella_vuota(l)
        prev_table = is_table
        out.append(inline(l) if not l.startswith("<") else l); i += 1
    md = "\n".join(out)
    # trascrizione nelle Fuentes: è solo in Obsidian
    trasc = "- " + lingua.etichetta("trascrizione_automatica", lang, file="\\1")
    md = re.sub(r"^- «([^»]+ - trascrizione)»[^\n]*", lambda m: trasc.replace("\\1", m.group(1)), md, flags=re.M)
    md = re.sub(r"\n#\s*Resumen\s*\n+(?=#|\Z)", "\n", md)
    md = re.sub(r"\n#\s*Fuentes\s*\n*\Z", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    if "## " not in md:
        md += ('\n# Notas\n\n<callout icon="⏳" color="gray_bg">\n**' + lingua.etichetta("appunti_in_preparazione_titolo", lang) + '** — '
               + lingua.etichetta("appunti_in_preparazione_testo", lang) + '\n</callout>\n')
    return md

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("nota"); ap.add_argument("--lista", action="store_true")
    ap.add_argument("--map"); ap.add_argument("--out"); ap.add_argument("--lingua")
    a = ap.parse_args()
    try:
        lang = lingua.codice(a.lingua)
    except ValueError as e:
        sys.exit(f"ERRORE: {e}")
    if a.lista:
        _, body = leggi(a.nota)
        for nome, anc in incorporati(body):
            p = trova(nome, a.nota)
            mb = f"{os.path.getsize(p)/1048576:.1f} MiB" if p else "-"
            print(f"{nome}\t{anc or ''}\t{mb}\t{p or 'NON TROVATO'}")
        sys.exit()
    MAP = json.load(open(a.map, encoding="utf-8")) if a.map else {}
    md = conv(a.nota, MAP, lang)
    if a.out: open(a.out, "w", encoding="utf-8").write(md); print(a.out, len(md))
    else: sys.stdout.write(md)
