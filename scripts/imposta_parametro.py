"""Scrive un valore in `3 - Estructura/Parametri.md` (lo usa solo «configura Studium»).

Uso (da Git Bash, dopo env.sh):
    $PY -B "$M/imposta_parametro.py" NOME "valore"            cambia la terza colonna della riga con `NOME` nella seconda
    $PY -B "$M/imposta_parametro.py" --crea "C:/…/vault"      crea Parametri.md dal modello del plugin, se non esiste

Cambia solo quella cella; il resto del file resta com'è. Un valore vuoto si scrive «—». Mai segreti: il token di
Notion non si scrive qui (sta nel Gestore credenziali di Windows).
"""
import os
import re
import shutil
import sys


def main() -> int:
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--crea":
        dest = os.path.join(a[1], "3 - Estructura", "Parametri.md")
        if os.path.exists(dest):
            print("esiste già:", dest); return 0
        modello = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modelli", "Parametri.modello.md")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(modello, dest)
        print("creato:", dest); return 0
    if len(a) != 2 or not re.fullmatch(r"[A-Z][A-Z0-9_]*", a[0]):
        print(__doc__); return 2
    nome, valore = a[0], a[1].strip().replace("|", "/").replace("\n", " ") or "—"
    if re.search(r"(secret_|ntn_)[A-Za-z0-9]{20,}", valore):
        sys.exit("ERRORE: sembra un token: i segreti non si scrivono in Parametri.md")
    param = os.environ.get("PARAM")
    if not param or not os.path.isfile(param):
        sys.exit("ERRORE: Parametri.md non trovato (carica prima env.sh dentro il vault)")
    if os.name == "nt" and re.match(r"^/[a-zA-Z]/", param):
        param = param[1].upper() + ":" + param[2:]
    with open(param, encoding="utf-8", newline="") as f:
        t = f.read()
    nl = "\r\n" if "\r\n" in t else "\n"
    righe, fatto = t.split(nl), False
    for i, r in enumerate(righe):
        c = r.split("|")
        if len(c) == 5 and c[2].strip().strip("`") == nome:
            c[3] = f" {valore} "
            righe[i] = "|".join(c); fatto = True
            break
    if not fatto:
        sys.exit(f"ERRORE: in Parametri.md non c'è la riga `{nome}` (confronta con modelli/Parametri.modello.md del plugin)")
    with open(param, "w", encoding="utf-8", newline="") as f:
        f.write(nl.join(righe))
    print(f"OK {nome} = {valore}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
