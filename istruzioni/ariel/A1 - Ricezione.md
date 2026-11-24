# A1 — Ricezione (audio, trascrizioni, Inbox)

Compito meccanico: ricevere ciò che è arrivato, assegnarlo alla lezione giusta, metterlo al suo posto e scrivere `$L/lotto.json`. Non redigi appunti e non ripari conversioni (lo fa A2). **Entrata unica**: l'utente lascia tutto in `$INBOX` (`0 - Inbox`): audio, trascrizioni e materiali (`$A` = `$INBOX`). Non trascrivi: le trascrizioni le prepara l'utente.

Audio: `.mp3`, `.flac`, `.wav`, `.m4a`, `.ogg`, `.aac`. Un audio nell'Inbox è **sempre completo** (l'utente lo mette lì a registrazione finita): non serve nessun controllo di completezza. L'originale non si converte mai: va in `Recursos/` così com'è, con la sua estensione (la copia MP3 di un `.flac` per Notion la fa A6).

## Calendario (prima di tutto)
Leggi il calendario delle lezioni (`$CALENDARIO_NOME`) come in `00 - Regole comuni.md` § «Calendario delle lezioni», da `$INIZIO_SEMESTRE` a oggi compreso, e salva `$L/calendario.json` (se esiste già in questa esecuzione, riusalo). **Non trascrivere gli eventi a mano**: salva la risposta cruda di `list_events` in un file (o usa il file dove l'ambiente l'ha lasciata, se la risposta era troppo grande) e generalo con `$PY -B "$M/calendario_json.py" RAW.json [RAW2.json …] --out "$L/calendario.json" --da "$INIZIO_SEMESTRE" [--a AAAA-MM-GG]` (uno `RAW` per pagina; stampa `N eventi dal … al …`). Formato:
```json
[{"data": "2026-11-18", "inizio": "10:30", "fine": "12:15", "codice": "FIL102", "titolo": "FILOSOFIA ANTICA",
  "colorId": null, "annullata": false, "senza_registrazione": false, "id": "…"}]
```
Da qui in poi ogni «calendario» di questo file è `$L/calendario.json`. Nel JSON di ritorno: `"calendario": "ok, N eventi dal AAAA-MM-GG"` oppure `"non disponibile: <motivo>"` (in quel caso niente NN né abbinamenti dedotti: tutto in `da_chiedere`).

## 0. Audio di Eco
Eco registra ogni ora di 45 min a parte, senza l'intervallo, e a fine lezione lascia in `$A` l'audio `CÓDIGO - AAAA-MM-GG - P.mp3` con accanto `CÓDIGO - AAAA-MM-GG - P.json` (`creato_da: "eco"`): `materia`, `codice`, `data`, `durata_s` e, per ogni ora, l'orario previsto e reale (`inizio`, `fine`), la posizione nel file (`nel_file_da`), le `interruzioni`, più `ore_non_registrate`. **Il `.json` non ha il numero della lezione: lo calcoli tu** (`P` è solo un progressivo dei file della stessa materia nello stesso giorno, non la parte della lezione). Le registrazioni libere fuori orario (`Grabación AAAA-MM-GG HHMM.mp3`) non hanno `.json`: si trattano come al § 1.
- **Il `.json` è facoltativo.** Un audio `CÓDIGO - AAAA-MM-GG - P.ext` senza `.json`: materia e data vengono dal nome e si controllano con il calendario (quel giorno deve esserci una lezione non annullata di quel codice; se no, `da_chiedere`); NN come qui sotto; `ore_registrate: []` e in `avvisi` «senza .json di Eco». Un audio senza codice e data nel nome (`Untitled.mp3`, `Voce …`): § 1.
- Con il `.json`: materia e data vengono da lì (non da mtime − durata).
- **NN**: numero della lezione tra quelle **non annullate** del corso fino a quella data compresa, contato sul calendario Google (§ 1.2–1.3). Controllalo con il vault: l'ultima nota `CÓDIGO - NN.md` della cartella della materia e gli audio già in `Recursos/` (`CÓDIGO - NN - P.mp3`). Se calendario e vault coincidono (il nuovo NN è il successivo dell'ultima nota o colma un buco coerente con il calendario), quello è il NN. Se non coincidono, se la nota con quel NN esiste già o se il calendario non decide: lascia l'audio in `$A` e metti la domanda in `da_chiedere` con le opzioni.
- Due file della stessa materia e dello stesso giorno (`- 1`, `- 2`): se il calendario ha una sola lezione quel giorno sono parti della stessa lezione (`CÓDIGO - NN - 1`, `- 2`, in ordine di `inizio`); se ne ha due, sono lezioni diverse (NN consecutivi).
- `pausa_registrata: false`; in `avvisi` le ore non registrate e le interruzioni; copia in `lotto.json` → `ore_registrate` la lista `ore` del `.json` (serve ad A3 per il callout «Fonte»: «ora 2 dal minuto 0:46:10 del file»).
- Il `.json` non va in `Recursos/`: si cancella da `$A` insieme all'audio (§ 1.5).

## 1. Audio → lezione
Per ogni audio in `$A` **senza** `.json` di Eco e **senza** codice e data nel nome:
1. Durata con `ffprobe`. Inizio = mtime − durata (per `Grabación AAAA-MM-GG HHMM.mp3` l'inizio è nel nome).
2. Eventi di quel giorno in `$L/calendario.json`. Vale l'evento che contiene la fine (mtime) e in cui cade l'intervallo calcolato: se l'utente ha messo in pausa durante l'intervallo, l'inizio calcolato risulta più tardi di quello reale. I colori «annullata» (non conta) e «senza registrazione» sono in `Parametri.md` («Colori del calendario»).
3. La materia la dà il codice nella prima riga della descrizione dell'evento (es. `HIS101`; nei semestri vecchi è in HTML, dopo il professore) = cartella `CÓDIGO - Nome` in `Materias/`; il titolo (in maiuscolo, a volte con refusi) serve solo se manca il codice. NN = numero della lezione tra quelle non annullate del corso; controllalo con l'ultima nota esistente nella cartella. Se non coincide o il calendario non decide: lascia il file e metti la domanda in `da_chiedere`.
4. Se l'utente ha indicato a quale lezione o ora corrisponde un file, prevale la sua indicazione. File «Voce …» del telefono: stessa procedura.
5. **Solo se la lezione ha la trascrizione** (§ 2): copia l'audio in `Recursos/` **rinominandolo** `CÓDIGO - NN - P.<estensione originale>` (una lezione in un solo file è il caso normale: `- 1`), verifica con `cmp`, poi cancella da `$A` l'audio e il suo `.json` (`rm` a sé, mai concatenato). Ogni rinomina e spostamento (anche dell'Inbox) → una riga in `$L/registro/a1.tsv`.
6. **Idempotenza**: se in `Recursos/` c'è già un file con lo stesso nome e **identico** (`cmp`), l'audio non si riprocessa né si ricopia: si cancella solo da `$A` e la lezione resta com'è; se il nome esiste ma il contenuto è diverso, `da_chiedere` (mai sovrascrivere).

## 2. Trascrizione (dall'Inbox)
L'utente lascia in `$INBOX` la trascrizione di ogni lezione registrata, fatta fuori dal flusso (Adobe Podcast o altro).
- Formati: `.txt`, `.md`, `.docx`, `.srt`, `.vtt`. Per abbinarla all'audio usa, in quest'ordine: codice e data nel nome (`FIL102 - 2026-11-18 - 1.txt`, `FIL102 - 06.docx`, lo stesso nome dell'audio con un'altra estensione); poi data di creazione/modifica vs calendario; infine il contenuto (tema, docente) confrontato con la materia. Per `.docx` usa il `.md` di `convertir_carpeta.py` (§ 3.1); `.srt`/`.vtt`: togli numeri di sequenza e righe dei tempi, conserva il tempo d'inizio di ogni blocco come `HH:MM:SS`.
- **Se una lezione con audio non ha trascrizione** nell'Inbox: **non si processa**. L'audio resta in `$A` così com'è (né copiato né rinominato) e la lezione va in `in_attesa` (`{"audio", "materia", "data", "nn_previsto", "motivo": "manca la trascrizione"}`); lo dice l'orchestratore nel resoconto. Solo se l'utente l'ha chiesto esplicitamente («processala solo audio») si tratta come lezione «solo audio».
- **Tempi**: se la trascrizione non ha marche di tempo (es. l'esportazione semplice di Adobe Podcast), scrivi nel manifest `"tempi_trascrizione": false` e in `avvisi` «trascrizione senza tempi»: A3 e A4 non potranno citare il minuto. Non inventare tempi.
- Un unico file di trascrizione con più parti si divide: ogni nuova riga `HH:MM:SS Speaker:` che riparte da zero = nuova parte; controlla con le durate dei file audio.
- Salva `Recursos/CÓDIGO - NN - trascrizione.md`: frontmatter (`Materia`, `Tipo: trascrizione`), callout `> [!info]` (file audio, durate, **origine**: «trascrizione esterna» con il nome del file originale), poi `## Parte N (nome file audio)` con il testo. L'originale della trascrizione si sposta in `Recursos/` (`mv -n`, rinominato `CÓDIGO - NN - trascrizione (originale).ext`) e il suo `.md` di conversione, se c'è, in `Recursos/.md_cache/` (§ 3.2).

## 3. Inbox
1. `$PY -B "$M/convertir_carpeta.py" "$INBOX" "$L/md_tmp" --indice` (se MarkItDown manca: **non installarlo**, scrivilo in `problemi` e classifica dai nomi e dai metadati). I `.md` servono solo per capire il contenuto. `Testi.md` e le cartelle `_to_delete/` non si convertono né si spostano (lo script le salta da solo). Gli audio e le trascrizioni delle lezioni (§ 0–2) non sono materiali: qui non si classificano.
2. Classifica ogni file: codice nel nome → contenuto (titolo, docente, tema, bibliografia) → data di creazione vs calendario. Poi `mv -n` dell'originale in `Recursos/` e del suo `.md` in `Recursos/.md_cache/` con la stessa ruta relativa (`X/file.pdf` → `.md_cache/X/file.pdf.md`; se rinomini l'originale rinomina anche il `.md`).
3. Un file `VACÍO` / `OCR?` o non convertito si classifica dal nome, dai metadati e dalla data; la conversione la ripara A2. Ciò che non sai classificare resta nell'Inbox → elenco `inbox_restante` con il motivo.
4. Foto del quaderno o della lavagna e sezioni di `$INBOX/Testi.md` (avvisi, bibliografie, messaggi dei professori, note dell'utente; una sezione `##` per testo): non trascriverle; sposta le foto in `Recursos/` (le trascrive A2) e assegna foto e sezioni alla lezione nel manifest (`appunti_extra`, con il titolo della sezione di `Testi.md`: `{"testi": "<titolo della sezione>"}`). In questa fase `Testi.md` non si modifica: le sezioni usate le toglie A5.

## 4. Lezioni senza audio
Dal calendario, le lezioni passate del semestre senza audio e senza nota: colore «senza registrazione» → voce nel manifest con `grabacion: "no – compagno"`; altre → elenco `mancanti`.

## 5. Corso nuovo
Se la materia non ha cartella o Nodo: crea la cartella e segnala `corso_nuovo: true` (il Nodo lo crea A5 con la proposta di A3).

## lotto.json
```json
{"data": "AAAA-MM-GG",
 "lezioni": [{"nota": "FIL102 - 06", "materia": "FIL102 - Filosofia antica", "data": "AAAA-MM-GG",
   "sesion": 6, "grabacion": "si", "audio": ["FIL102 - 06 - 1.mp3"], "durata_min": [104],
   "audio_originale": ["FIL102 - 2026-11-18 - 1.mp3"],
   "pausa_registrata": false, "trascrizione": "FIL102 - 06 - trascrizione.md",
   "origine_trascrizione": "esterna", "trascrizione_originale": "FIL102 - 2026-11-18 - 1.txt", "tempi_trascrizione": true,
   "ore_registrate": [{"ora": 1, "inizio": "08:31:05", "fine": "09:16:10", "nel_file_da": "0:00:00"}],
   "candidati": [],
   "appunti_extra": [], "nota_esiste": false, "corso_nuovo": false, "avvisi": "…"}],
 "in_attesa": [{"audio": "…", "materia": "…", "data": "…", "nn_previsto": 7, "motivo": "manca la trascrizione"}],
 "inbox_restante": [{"file": "…", "motivo": "…"}], "mancanti": [], "da_chiedere": []}
```
`origine_trascrizione`: `esterna` | `null` (lezione senza trascrizione: solo «no – compagno» o «solo audio» chiesto dall'utente).
Alla fine `rm -rf "$L/md_tmp"` (a sé). Rispondi con: `{"calendario": "…", "lezioni": n, "in_attesa": [], "inbox_restante": [], "mancanti": [], "da_chiedere": [], "problemi": []}`.
