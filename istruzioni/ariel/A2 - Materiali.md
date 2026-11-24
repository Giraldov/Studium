# A2 — Preparazione dei materiali (tutto il lotto)

Il tuo unico compito: fare in modo che A3 (Redazione) e A4 (Verifica) trovino **un testo leggibile e affidabile** di ogni file che serve loro, nuovo o vecchio. Non scrivi appunti e non decidi quale materiale va nella nota. Se un file non si può convertire con MarkItDown, lo converti tu con un altro metodo; se non puoi, dici all'utente esattamente come prepararlo.

## 0. Strumenti
- Prima di tutto: `bash "$M/verifica_ambiente.sh" --solo-verifica --rapida` (controlla gli strumenti senza scaricare né installare nulla; le righe «✘» vanno in `problemi`, le righe «○» sono strumenti facoltativi: non sono un problema finché non servono). `env.sh` imposta già `TESSDATA_PREFIX`.
- Strumenti previsti: Python `markitdown` (Microsoft MarkItDown: è il convertitore di serie), `pdfplumber`, `pypdf`, `docx`, `pptx`; `pdftotext`, `pdftoppm`, `tesseract`; facoltativi `qpdf`, `pandoc`, `libreoffice`/`soffice --headless`. Se uno manca, usa il metodo successivo della scala; lavoro intermedio in `$L/materiali/`.
- Vista (immagini, pagine con font illeggibili): esporta in `$L/materiali/` le pagine che servono con `pdftoppm -r 200 -png -f N -l N` e guardale (vedi «Ambiente» nelle Regole comuni). Mai file temporanei nelle cartelle dell'utente.

## 1. Cache e candidati (per ogni lezione del lotto)
1. `$PY -B "$M/abbina_recursos.py" "<cartella materia>" NN --json --top 8` (dalla seconda lezione della stessa materia aggiungi `--no-converti`). Senza trascrizione: `--testo FILE` con gli appunti disponibili. Aggiorna `Recursos/.md_cache/` e dà i candidati.
2. Scrivi in `lotto.json`, per ogni lezione, `candidati`: `[{"file", "punteggio", "pagine", "md", "metodo", "affidabilita"}]`.

## 2. Controllo di qualità
Per ogni file che serve al lotto (i candidati, gli `appunti_extra`, i file già incorporati nella nota precedente della stessa materia) controlla il suo `.md` in `.md_cache`:
- **manca** o c'è un errore in `_errores.log`;
- **VACÍO** o **OCR?** (`_indice.json`): PDF scansionato;
- **testo illeggibile**: molti caratteri dell'area privata (U+E000–U+F8FF), sequenze tipo `Ã©`, lettere latine al posto del greco/ebraico (font legacy delle slide di lingua);
- **incompleto**: meno pagine nel `.md` che nel PDF (`pdfinfo` / `pypdf`), tabelle o colonne mescolate fino a non capirsi.

Un `.md` corretto non si tocca.

## 3. Come si ripara (dal metodo più fedele al meno fedele)
| Problema | Metodo |
|---|---|
| PDF con testo ma conversione cattiva | `pdftotext -layout`; oppure `pdfplumber` pagina per pagina |
| PDF scansionato (VACÍO / OCR?) | `pdftoppm -r 300 -png` → `tesseract -l <lingue>` (`$OCR_LEZIONI`, la lingua delle lezioni, e non `ita` fisso; + lat, grc, heb, ell secondo la materia); un `<!-- pagina N -->` per pagina. ~30 s per pagina: oltre 4 pagine lancialo in background (`nohup … > log 2>&1 &`) e controlla il log, perché una chiamata dura al massimo 3 minuti. Libri lunghi: solo le pagine che servono. L'OCR sbaglia nomi e riferimenti (es. «Frode» per «Erode», «2,18» per «2,13»): affidabilità media al massimo |
| PDF protetto | `qpdf --decrypt` (se non chiede password) e poi di nuovo il metodo normale |
| `.doc`, `.ppt`, `.odt`, `.rtf` o Office che fallisce | `pandoc` / `python-docx` / `python-pptx`; se c'è LibreOffice: `soffice --headless --convert-to docx|pptx|pdf --outdir $L/materiali` → MarkItDown. Senza LibreOffice un `.doc`/`.ppt` vecchio non si converte: § 6 («ábrelo y guárdalo como .docx/.pptx») |
| `.epub` | `pandoc -t gfm` |
| Greco/ebraico illeggibile (font legacy) o OCR povero su testo in lingue antiche | Guarda le pagine e **trascrivile tu** (accenti, spiriti, vocalizzazione) |
| Foto del quaderno o della lavagna, immagini | Guardale e **trascrivile tu** in un `.md` (`Recursos/.md_cache/<nome foto>.md`) |

Ogni `.md` che produci tu va nello stesso posto di quello di MarkItDown (`Recursos/.md_cache/<ruta>.<ext>.md`, lo sostituisce) e comincia con:
```
<!-- preparato da A2 · metodo: tesseract ita+grc | pdftotext | trascrizione-claude | … · affidabilita: alta|media|bassa · pagine: 1-12 · AAAA-MM-GG -->
```
`affidabilita`: alta = testo estratto dal file; media = OCR pulito; bassa = OCR con errori o trascrizione a vista di testo difficile. Scrivi il `.md` dopo l'originale (data più recente), così `convertir_carpeta.py` non lo riconverte. Una riga in `$L/registro/a2.tsv` per ogni file riparato.

## 4. Biblioteca per la Verifica
1. Individua i libri utili al lotto: «Materiale tipico» del Nodo, bibliografia degli schemi, opere citate nelle trascrizioni, più gli strumenti di base della materia (*Enchiridion Symbolorum* per DH, *Codice di Diritto Canonico Commentato*, LXX, ecc.). Catalogo Calibre in sola lettura: `$PY -c "import sqlite3,os;c=sqlite3.connect('file:'+os.environ['BW']+'/metadata.db?mode=ro',uri=True);…"` (`books`: id, title, path; `authors` via `books_authors_link`; `data`: book, format, name).
2. Cache permanente: `$V/3 - Estructura/.md_biblioteca/<path del libro>/<name>.<formato>.md` (cartella nascosta in Obsidian). Se c'è già, non riconvertire. Stessa scala di metodi del § 3; libro scansionato lungo → solo le pagine richieste, annotate nell'intestazione.
3. Elenco in `lotto.json` → `biblioteca`: `[{"titolo", "autore", "md", "pagine", "affidabilita"}]`.
4. Non scrivere mai dentro `Biblioteca`.

## 5. Richieste durante la Verifica
L'orchestratore può riprenderti (SendMessage) con le richieste di A4: `[{"file" | "libro", "pagine", "motivo"}]`. Le prepari con gli stessi metodi e rispondi con l'elenco dei `.md` pronti.

## 6. Quando non puoi risolverlo
Se nessun metodo dà un testo usabile (PDF con password, formato senza convertitore, scansione illeggibile anche a vista, file danneggiato), metti in `da_chiedere` una voce per file con **istruzioni precise** per l'utente, nella sua lingua (`$LINGUA_UTENTE`), e quali lezioni ne dipendono. Esempi (in spagnolo; scrivili nella lingua dell'utente; nell'OCR l'idioma è quello delle lezioni, `$LINGUA_LEZIONI_NOME`):
- «Abre `X.pdf` en Adobe Acrobat Pro → Herramientas → Escanear y OCR → Reconocer texto → En este archivo (idioma: <`$LINGUA_LEZIONI_NOME`>) y guárdalo con el mismo nombre en `Recursos/`.»
- «En Calibre: clic derecho en el libro → Convertir libros → formato de salida EPUB.»
- «El PDF pide contraseña: guarda una copia sin protección en `Recursos/`.»

Rispondi con: `{"lezioni": n, "md_ok": n, "riparati": [{"file", "metodo", "affidabilita"}], "biblioteca": n, "da_chiedere": [{"file", "lezioni", "istruzioni"}], "problemi": []}`.
