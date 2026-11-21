"""
Abbina il materiale già scaricato in Recursos/ di una materia con una lezione.

Uso:
    python abbina_recursos.py CARTELLA_MATERIA LEZIONE [opzioni]

    CARTELLA_MATERIA  es. ".../Materias/ETI201 - Etica 1"
    LEZIONE           numero di sessione (es. 3) oppure percorso di un file di testo
                      (trascrizione .md/.txt). Con un numero si usa
                      Recursos/<CÓDIGO> - NN - trascrizione.md, se esiste.

Opzioni:
    --testo FILE      testo della lezione da usare (trascrizione), se diverso
    --top N           quanti candidati mostrare (default 5)
    --no-converti     non aggiornare la cache .md (usa solo quella esistente)
    --json            stampa il risultato anche in JSON

Che cosa fa:
1. Aggiorna la cache Markdown della materia, Recursos/.md_cache/ (cartella nascosta:
   Obsidian non la mostra), con convertir_carpeta.py: converte solo i file nuovi o
   modificati e mantiene l'indice _indice.json.
2. Estrae dal testo della lezione i termini distintivi (nomi propri, citazioni
   bibliche, parole rare) e li cerca in ogni documento convertito (punteggio tipo BM25).
3. Aggiunge segnali espliciti: numero della lezione nel nome/titolo, data di creazione
   vicina alla data della lezione (dal frontmatter della nota).
4. Segnala i documenti già incorporati (![[...]]) in altre note della materia.
5. Per i PDF candidati indica le pagine più pertinenti (numerazione del PDF, non quella
   stampata: utile per incorporare #page=N).

Il risultato è un ordinamento di candidati con le ragioni: la decisione finale si prende
leggendo il candidato.
"""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

QUI = Path(__file__).resolve().parent
CONVERTITORE = QUI / "convertir_carpeta_v2.py"
if not CONVERTITORE.exists():          # se la v2 è stata rinominata
    CONVERTITORE = QUI / "convertir_carpeta.py"
CACHE = ".md_cache"

STOP = set("""
a ad al alla alle allo ai agli all anche ancora che chi ci come con cosa cui da dal dalla dalle
dallo dai dagli de del della delle dello dei degli di dove e ed era essere fa fra gli ha hanno
il in io la le lei li lo lui ma me mi ne nel nella nelle nello nei negli no noi non o ok per perché
più poi può quale quando quanto quella quelle quello quelli questa queste questo questi qui se
sempre si sia siamo sono su sua sue suo suoi sul sulla tra tu tutti tutto un una uno vi voi già
anzi cioè così diciamo dunque ecco infatti insomma magari molto ora però proprio quindi soltanto
tanto troppo vabbè va bene dice detto dire fare fatto essere stato stata modo cosa cose punto
parte volta volte esempio prima dopo adesso oggi ogni altro altra altri altre stesso stessa
the and of to in is that for on with as by this be are from at or an it not which
vedete vediamo vedere pensiamo pensate troviamo trovare andando andiamo andare ovviamente allora
pero percio cosi gia piu perche avro avere abbiamo avete hanno tante tanti tanta sei due tre
quattro cinque prima seconda secondo terzo penso credo sapete dico dicevo dicevamo diceva parliamo
parlare leggiamo leggere capito capire certo forse bisogna possiamo potete potrebbe sarebbe
qualcosa qualcuno nessuno niente tutte tutta grazie domanda domande scusate scusa insomma
benissimo ecc eccetera ancora sempre spesso volta siete stiamo state stati fatta fatte fanno
""".split())
STOP = {"".join(c for c in unicodedata.normalize("NFKD", w) if not unicodedata.combining(c)) for w in STOP}

RE_BIBBIA = re.compile(
    r"\b(Gn|Es|Lv|Nm|Dt|Gs|Gdc|Rt|Sam|Re|Cr|Esd|Ne|Tb|Gdt|Est|Mac|Gb|Sal|Pr|Qo|Ct|Sap|Sir|Is|Ger|"
    r"Lam|Bar|Ez|Dn|Os|Gl|Am|Abd|Gn|Mi|Na|Ab|Sof|Ag|Zc|Ml|Mt|Mc|Lc|Gv|At|Rm|Cor|Gal|Ef|Fil|Col|"
    r"Ts|Tm|Tt|Fm|Eb|Gc|Pt|Gd|Ap)\s?(\d{1,3})", re.I)


def normalizza(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def parole(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-zà-ÿα-ω]{3,}", normalizza(t)) if w not in STOP]


def termini_distintivi(testo: str, corpus_df: Counter, n_doc: int, k: int = 60) -> dict:
    """Termini del testo della lezione pesati tf-idf rispetto ai documenti della materia."""
    tf = Counter(parole(testo))
    propri = {normalizza(m) for m in re.findall(r"\b[A-ZÀ-Ý][a-zà-ÿ]{3,}", testo)}
    pesi = {}
    for w, f in tf.items():
        if f < 2 and w not in propri:   # parole citate una sola volta: rumore
            continue
        df = corpus_df.get(w, 0)
        if df == 0:            # termine assente da tutti i documenti: inutile per abbinare
            continue
        idf = math.log((n_doc + 1) / (df + 0.5))
        if idf <= 0.2:         # troppo comune nella materia
            continue
        pesi[w] = (1 + math.log(f)) * idf
    # nomi propri (maiuscola nel testo originale) pesano di più
    for w in list(pesi):
        if w in propri:
            pesi[w] *= 1.5
    return dict(sorted(pesi.items(), key=lambda x: -x[1])[:k])


def vettore(tf: Counter, idf: dict) -> dict:
    v = {w: (1 + math.log(f)) * idf.get(w, 0) for w, f in tf.items() if idf.get(w, 0) > 0}
    norma = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {w: x / norma for w, x in v.items()}


def coseno(a: dict, b: dict) -> tuple[float, list[str]]:
    comuni = sorted(((a[w] * b[w], w) for w in a.keys() & b.keys()), reverse=True)
    return sum(x for x, _ in comuni), [w for _, w in comuni[:10]]


def pagine_pdf(pdf: Path) -> list[str]:
    """Testo pagina per pagina (pdftotext se c'è, altrimenti pdfminer)."""
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True)
        return out.stdout.decode("utf-8", "ignore").split("\f")
    try:
        from pdfminer.high_level import extract_text
        return extract_text(str(pdf)).split("\f")
    except Exception:
        return []


def pagine_migliori(pdf: Path, termini: dict, max_pag: int = 6) -> list[int]:
    pagine = pagine_pdf(pdf)
    punteggi = []
    for i, p in enumerate(pagine, 1):
        tf = Counter(parole(p))
        s = sum(peso * min(tf.get(w, 0), 3) for w, peso in termini.items())
        if s > 0:
            punteggi.append((s, i))
    if not punteggi:
        return []
    soglia = max(s for s, _ in punteggi) * 0.35
    return sorted(i for s, i in sorted(punteggi, reverse=True)[:max_pag] if s >= soglia)


def intervalli(nums: list[int]) -> str:
    if not nums:
        return ""
    out, a, b = [], nums[0], nums[0]
    for n in nums[1:]:
        if n == b + 1:
            b = n
        else:
            out.append(f"{a}-{b}" if a != b else str(a)); a = b = n
    out.append(f"{a}-{b}" if a != b else str(a))
    return ", ".join(out)


def frontmatter(nota: Path) -> dict:
    if not nota.exists():
        return {}
    t = nota.read_text(encoding="utf-8", errors="ignore")
    m = re.match(r"---\n(.*?)\n---", t, re.S)
    if not m:
        return {}
    return {k.strip(): v.strip() for k, v in
            (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l and not l.startswith(" "))}


def incorporazioni(materia: Path) -> dict[str, list[str]]:
    """Nome file -> note che lo incorporano."""
    usi = {}
    for nota in materia.glob("*.md"):
        for nome in re.findall(r"!\[\[([^\]|#]+)", nota.read_text(encoding="utf-8", errors="ignore")):
            usi.setdefault(nome.strip(), []).append(nota.stem)
    return usi


def main():
    ap = argparse.ArgumentParser(description="Abbina il materiale di Recursos/ a una lezione.")
    ap.add_argument("materia", type=Path)
    ap.add_argument("lezione")
    ap.add_argument("--testo", type=Path)
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--no-converti", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    materia = a.materia.resolve()
    recursos = materia / "Recursos"
    cache = recursos / CACHE
    codice = materia.name.split(" - ")[0]

    # Lezione: numero o file
    if a.lezione.isdigit():
        nn = int(a.lezione)
        nota = materia / f"{codice} - {nn:02d}.md"
        testo_file = a.testo or recursos / f"{codice} - {nn:02d} - trascrizione.md"
    else:
        nn, nota = None, None
        testo_file = Path(a.lezione)
    if not testo_file or not Path(testo_file).exists():
        sys.exit(f"Testo della lezione non trovato: {testo_file}")
    testo = Path(testo_file).read_text(encoding="utf-8", errors="ignore")
    fm = frontmatter(nota) if nota else {}
    data_lezione = None
    if fm.get("Date"):
        try:
            data_lezione = datetime.strptime(fm["Date"][:10], "%Y-%m-%d")
        except ValueError:
            pass

    # 1. Cache aggiornata
    if not a.no_converti:
        subprocess.run([sys.executable, str(CONVERTITORE), str(recursos), str(cache), "--indice",
                        "--hilos", "4"], check=False, stdout=subprocess.DEVNULL)
    indice = {}
    if (cache / "_indice.json").exists():
        indice = {r["rel"]: r for r in json.loads((cache / "_indice.json").read_text(encoding="utf-8"))
                  .get("archivos", []) if r.get("rel")}

    # 2. Corpus
    docs = {}
    for md in cache.rglob("*.md"):
        if md.name.startswith("_"):
            continue
        rel = md.relative_to(cache).as_posix()[:-3]
        if "trascrizione" in rel.lower():
            continue
        if not (recursos / rel).exists():   # .md orfano: l'originale è stato spostato/eliminato
            continue
        docs[rel] = Counter(parole(md.read_text(encoding="utf-8", errors="ignore")))
    if not docs:
        sys.exit("Nessun documento convertito in Recursos/.md_cache")
    df = Counter()
    for tf in docs.values():
        df.update(tf.keys())
    n = len(docs)
    idf = {w: math.log((n + 1) / (d + 0.5)) for w, d in df.items()}
    termini = termini_distintivi(testo, df, n)
    citazioni = {f"{m.group(1).lower()} {m.group(2)}" for m in RE_BIBBIA.finditer(testo)}
    usi = incorporazioni(materia)
    v_lezione = vettore(Counter(parole(testo)), idf)

    # 3. Punteggi: similarità coseno tf-idf + segnali espliciti
    risultati = []
    for rel, tf in docs.items():
        s, trovati = coseno(v_lezione, vettore(tf, idf))
        ragioni = []
        if trovati:
            ragioni.append("termini comuni: " + ", ".join(trovati))
        meta = indice.get(rel, {})
        nome = Path(rel).name
        titolo = meta.get("titolo") or ""
        if nn is not None:
            pat = re.compile(rf"(?:lezione|schema|lez\.?|sessione|^)\s*0?{nn}(?:\b|[._ -])", re.I)
            if pat.search(nome) or pat.search(titolo):
                s *= 1.4; ragioni.append(f"numero {nn} nel nome/titolo")
        if data_lezione and meta.get("creado"):
            try:
                d = datetime.strptime(meta["creado"][:10], "%Y-%m-%d")
                giorni = (data_lezione - d).days
                if 0 <= giorni <= 10:
                    s *= 1.2; ragioni.append(f"creato {giorni} giorni prima della lezione")
            except ValueError:
                pass
        if nome in usi:
            ragioni.append("già incorporato in: " + ", ".join(sorted(usi[nome])))
        if meta.get("estado") in {"VACÍO", "OCR?"}:
            ragioni.append(f"stato {meta['estado']}: serve OCR")
        risultati.append({"file": rel, "punteggio": round(s, 3), "ragioni": ragioni})
    risultati.sort(key=lambda r: -r["punteggio"])
    top = [r for r in risultati[: a.top] if r["punteggio"] > 0]
    massimo = top[0]["punteggio"] if top else 1
    for r in top:
        r["relativo"] = round(r["punteggio"] / massimo, 2)
        if r["file"].lower().endswith(".pdf") and r["relativo"] >= 0.3:
            r["pagine"] = intervalli(pagine_migliori(recursos / r["file"], termini))

    # 4. Materiale non assegnato a nessuna nota
    non_assegnati = sorted(rel for rel in docs if Path(rel).name not in usi)

    print(f"Lezione: {codice} - {nn:02d}" if nn else f"Testo: {testo_file}")
    if data_lezione:
        print(f"Data: {data_lezione:%Y-%m-%d}")
    print(f"Documenti nella cache: {n}; termini distintivi: {', '.join(list(termini)[:15])}")
    if citazioni:
        print(f"Citazioni bibliche nel testo: {', '.join(sorted(citazioni)[:15])}")
    print("\nCandidati:")
    for i, r in enumerate(top, 1):
        pag = f"  pagine: {r['pagine']}" if r.get("pagine") else ""
        print(f"{i}. [{r['relativo']:.2f}] {r['file']}{pag}")
        for g in r["ragioni"]:
            print(f"     - {g}")
    print(f"\nNon incorporati in nessuna nota ({len(non_assegnati)}): "
          + ("; ".join(non_assegnati[:20]) + (" …" if len(non_assegnati) > 20 else "")))
    if a.json:
        print(json.dumps({"candidati": top, "non_assegnati": non_assegnati}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
