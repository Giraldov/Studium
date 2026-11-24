#!/usr/bin/env python3
"""Lingue di Studium (it · es · en): etichette, alias, OCR e modelli. Solo libreria standard.

Fonte unica: ../modelli/lingue.json. Lingua predefinita: variabile d'ambiente LINGUA_MATERIALE, altrimenti «it».

Uso (da Git Bash, dopo env.sh):
    $PY -B "$M/lingua.py" codice VALORE                    stampa it|es|en (uscita 2 se non si riconosce)
    $PY -B "$M/lingua.py" etichette [--lingua X]           JSON delle etichette di quella lingua
    $PY -B "$M/lingua.py" etichetta CHIAVE [--lingua X] [campo=valore …]
    $PY -B "$M/lingua.py" tutte CHIAVE                     l'etichetta in tutte le lingue (it<TAB>testo)
    $PY -B "$M/lingua.py" info [--lingua X]                JSON {codice, nome, ocr, bibbia}
    $PY -B "$M/lingua.py" modello SORGENTE DESTINAZIONE [--lingua X]
        copia una plantina traducendo solo intestazioni (#…) e titoli di riquadro (> [!tipo] Titolo);
        se DESTINAZIONE esiste non la tocca (uscita 3)
"""
import argparse
import json
import os
import re
import sys

_JSON = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "modelli", "lingue.json")
_dati = None


def dati():
    global _dati
    if _dati is None:
        with open(_JSON, encoding="utf-8") as f:
            _dati = json.load(f)
    return _dati


def codice(valore):
    """Codice (it|es|en) di un codice o alias, senza distinguere maiuscole. Vuoto → None; ignoto → ValueError."""
    if valore is None:
        return None
    v = str(valore).strip().lower()
    if not v:
        return None
    for c, l in dati()["lingue"].items():
        if v == c or v in [a.lower() for a in l["alias"]]:
            return c
    raise ValueError(f"lingua non riconosciuta: {valore!r}")


def _lingua(lingua=None):
    c = codice(lingua)  # un valore esplicito sbagliato è un errore
    if c:
        return c
    try:
        c = codice(os.environ.get("LINGUA_MATERIALE"))
    except ValueError:
        c = None
    return c or dati()["predefinita"]


def etichette(lingua=None):
    return dict(dati()["lingue"][_lingua(lingua)]["etichette"])


def etichetta(chiave, lingua=None, **campi):
    t = etichette(lingua)[chiave]
    for k, v in campi.items():
        t = t.replace("{" + k + "}", str(v))
    return t


def tutte(chiave):
    return [l["etichette"][chiave] for l in dati()["lingue"].values()]


def nome(lingua=None):
    return dati()["lingue"][_lingua(lingua)]["nome"]


def ocr(lingua=None):
    return dati()["lingue"][_lingua(lingua)]["ocr"]


def bibbia(lingua=None):
    return dati()["lingue"][_lingua(lingua)]["bibbia"]


_TITOLI = ["da_verificare", "avvisi", "appunti", "dal_quaderno", "dalla_registrazione", "da_un_compagno", "materia_esame",
           "da_sapere", "domande_studenti", "compiti", "esercizi_presentati", "compito_prossima", "sintesi", "fonte"]


def traduci_titolo(testo, destino):
    """Sostituisce ogni etichetta italiana (intera) contenuta nel titolo con quella della lingua di destinazione."""
    it = dati()["lingue"]["it"]["etichette"]
    dst = dati()["lingue"][destino]["etichette"]
    for k in sorted(_TITOLI, key=lambda k: -len(it[k])):  # le più lunghe prima
        testo = re.sub(r"(?<!\w)" + re.escape(it[k]) + r"(?!\w)", lambda m: dst[k], testo)
    return testo


def modello(sorgente, destinazione, lingua=None):
    """Copia una plantina traducendo intestazioni e titoli di riquadro. 0 = fatto, 3 = destinazione già esistente."""
    dest = _lingua(lingua)
    if os.path.exists(destinazione):
        print("esiste già, non la tocco:", destinazione)
        return 3
    with open(sorgente, encoding="utf-8", newline="") as f:
        t = f.read()
    if dest != "it":
        righe = t.split("\n")
        for i, r in enumerate(righe):
            m = re.match(r"^(#+\s+)(.*)$", r) or re.match(r"^(>\s*\[![\w-]+\][-+]?\s*)(.*)$", r)
            if m:
                righe[i] = m.group(1) + traduci_titolo(m.group(2), dest)
        t = "\n".join(righe)
    os.makedirs(os.path.dirname(os.path.abspath(destinazione)), exist_ok=True)
    with open(destinazione, "w", encoding="utf-8", newline="") as f:
        f.write(t)
    print("creata:", destinazione)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("codice"); p.add_argument("valore")
    p = sp.add_parser("etichette"); p.add_argument("--lingua")
    p = sp.add_parser("etichetta"); p.add_argument("chiave"); p.add_argument("--lingua"); p.add_argument("campi", nargs="*")
    p = sp.add_parser("tutte"); p.add_argument("chiave")
    p = sp.add_parser("info"); p.add_argument("--lingua")
    p = sp.add_parser("modello"); p.add_argument("sorgente"); p.add_argument("destinazione"); p.add_argument("--lingua")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "codice":
            c = codice(a.valore)
            if not c:
                print("lingua non riconosciuta: valore vuoto", file=sys.stderr); return 2
            print(c); return 0
        if a.cmd == "etichette":
            print(json.dumps(etichette(a.lingua), ensure_ascii=False, indent=2)); return 0
        if a.cmd == "etichetta":
            campi = dict(c.split("=", 1) for c in a.campi if "=" in c)
            print(etichetta(a.chiave, a.lingua, **campi)); return 0
        if a.cmd == "tutte":
            for c, l in dati()["lingue"].items():
                print(f"{c}\t{l['etichette'][a.chiave]}")
            return 0
        if a.cmd == "info":
            c = _lingua(a.lingua)
            print(json.dumps({"codice": c, "nome": nome(c), "ocr": ocr(c), "bibbia": bibbia(c)}, ensure_ascii=False, indent=2)); return 0
        if a.cmd == "modello":
            return modello(a.sorgente, a.destinazione, a.lingua)
    except ValueError as e:
        print(e, file=sys.stderr); return 2
    except KeyError as e:
        print(f"chiave sconosciuta: {e}", file=sys.stderr); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
