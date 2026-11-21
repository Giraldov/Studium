"""Segna nel frontmatter di una nota che è stata pubblicata in Notion (lo usa A6 alla chiusura).

Uso (da Git Bash, dopo env.sh):  $PY -B "$M/segna_pubblicata.py" NOTA.md URL_DELLA_PAGINA

- `Notion:` si compila solo se è vuoto (mai sovrascritto: se contiene un altro URL lo script si ferma con un errore).
- `Publicado: "AAAA-MM-GG HH:MM"` (ora locale) si aggiunge sotto `Notion:` o si aggiorna: è la marca con cui A7
  (`stato_note.py`) riconosce le modifiche fatte dopo l'ultima pubblicazione.
- Tocca solo quelle due righe del frontmatter; il resto della nota resta byte per byte com'era.
"""
import datetime as dt
import re
import sys


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__); return 2
    nota, url = sys.argv[1], sys.argv[2].strip()
    with open(nota, encoding="utf-8", newline="") as f:
        t = f.read()
    nl = "\r\n" if "\r\n" in t else "\n"
    if not t.startswith("---"):
        sys.exit("ERRORE: la nota non ha frontmatter")
    fine = t.find(nl + "---", 3)
    if fine < 0:
        sys.exit("ERRORE: frontmatter non chiuso")
    righe = t[:fine].split(nl)
    ora = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    i_notion = next((i for i, r in enumerate(righe) if re.match(r"^Notion:", r)), None)
    if i_notion is None:
        sys.exit("ERRORE: nel frontmatter manca il campo `Notion:`")
    attuale = righe[i_notion][len("Notion:"):].strip().strip("\"'")
    if not attuale:
        righe[i_notion] = f"Notion: {url}"
    elif re.sub(r"[^0-9a-f]", "", attuale.lower())[-32:] != re.sub(r"[^0-9a-f]", "", url.lower())[-32:]:
        sys.exit(f"ERRORE: `Notion:` contiene già un'altra pagina ({attuale}): non si sovrascrive")
    i_pub = next((i for i, r in enumerate(righe) if re.match(r"^Publicado:", r)), None)
    if i_pub is None:
        righe.insert(i_notion + 1, f'Publicado: "{ora}"')
    else:
        righe[i_pub] = f'Publicado: "{ora}"'
    with open(nota, "w", encoding="utf-8", newline="") as f:
        f.write(nl.join(righe) + t[fine:])
    print(f"OK {nota}: Notion {'compilato' if not attuale else 'invariato'}, Publicado {ora}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
