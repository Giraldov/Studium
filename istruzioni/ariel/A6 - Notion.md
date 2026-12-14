# A6 — Pubblicazione in Notion (tutto il lotto)

Pubblichi le lezioni nuove del lotto (`lotto.json`, escluse le materie di `$MATERIE_PRIVATE`) e ripubblichi quelle di `ripubblicare.json`. Obsidian è la fonte: in Notion non si scrive nulla che non venga dalla nota. Lavori in `$L/notion/`.

## Riferimenti
- Data source degli appunti: `$NOTION_DS` (`Parametri.md`). Se è vuoto non si pubblica: `problemi` («Notion non configurato: eseguire "configura Studium"»).
- Strumenti del connettore di Notion, per nome corto (`00 - Regole comuni.md` § «Connettori»): `notion-fetch`, `notion-create-pages`, `notion-update-page`, `notion-create-file-upload`, `notion-query-data-sources`.
- Padre (cuaderno) e icona: campi `Notion` e «Icona Notion» del Nodo. «come le pagine precedenti» = icona della sessione precedente della stessa materia (`notion-fetch`); «—» = nessuna icona.
- Script in `$M`: `nota_a_notion.py` (Markdown di Obsidian → Markdown di Notion), `sube_notion.sh` (file ≤ 20 MiB con il file-upload del connettore), `inserisci_notion.py` (audio e file grandi per API), `confronta_notion.py` (controllo), `segna_pubblicata.py` (frontmatter).
- I riquadri il cui titolo contiene «solo in Obsidian» (etichetta `solo_obsidian`, in qualunque lingua; es. «Soluzioni per l'autocorrezione (solo in Obsidian)») **non si pubblicano**: `nota_a_notion.py` li omette. `# Resumen` vuoto e la trascrizione nelle `# Fuentes` restano solo in Obsidian.

## 1. File
Per ogni nota: `$PY -B "$M/nota_a_notion.py" NOTA.md --lista`. Per ogni file:
- **Già in Notion** (stessa pagina che ripubblichi, o un'altra sessione pubblicata che incorpora lo stesso file): riusa l'origine `notion-file-block://…` presa con `notion-fetch` da quella pagina. Niente nuovo caricamento.
- Altrimenti `bash "$M/sube_notion.sh" --serve-api RUTA`:
  - **NO** (PDF e altri file ≤ 20 MiB): `notion-create-file-upload` → `bash "$M/sube_notion.sh" ID TOKEN RUTA` (se lo strumento restituisce anche l'indirizzo di invio, `upload_url`: `bash "$M/sube_notion.sh" --url URL ID TOKEN RUTA`). Ogni file-upload si usa una sola volta. Lo strumento restituisce `file_upload_id` (= ID), `upload_url` (= URL) e `upload_headers.authorization`: TOKEN è la parte dopo «Bearer ». Il token vale solo per quel caricamento: non scriverlo in nessun file, e copialo **esatto**, senza spazi né a capo (un token copiato male dà 401). `sube_notion.sh` esce con codice ≠ 0 se lo stato non è `uploaded`; con HTTP 401 stampa «ERRORE 401: token del file-upload non valido (copiato male?)…»: chiedi **un nuovo** `notion-create-file-upload` e riprova **una** volta (ogni file-upload si usa una sola volta); se fallisce ancora, `problemi`.
  - **SI** (tutti gli audio, e i file > 20 MiB): nella mappa il valore `"API"`; si carica dopo aver creato la pagina (passo 3). Gli audio vanno **originali**, mai compressi né divisi. **Eccezione `.flac`** (Notion non lo riproduce): l'originale resta in `Recursos/` e a Notion va una copia MP3 a 192 kbps fatta in `$L/notion/`: `ffmpeg -n -i ORIGINALE.flac -vn -c:a libmp3lame -b:a 192k "$L/notion/NOME.mp3"` (in background se dura più di 3 min), poi al passo 3 `inserisci_notion.py PAGE_ID "$L/notion/NOME.mp3" --segnaposto "NOME.flac"`.
- `map.json`: `{"nome file": "id" | "notion-file-block://…" | "API" | {"id": "…", "titolo": "titolo leggibile"}}` → `$PY -B "$M/nota_a_notion.py" NOTA.md --map map.json --out NN.md`.

## 2. Pagina
- **Nuova** (`Notion:` vuoto): prima controlla che non esista già una pagina con lo stesso `Origen Obsidian` (mai duplicare; se esiste, è una ripubblicazione: usa quella). `notion-create-pages` nel data source con: `Nombre` = `CÓDIGO - NN`; `Materia` = `CÓDIGO - Nome`; `Tipo de Archivo` = Session; `Estado` = Por estudiar (**solo alla creazione**); `Padre` = URL del cuaderno; `date:Fecha de clase:start` = Date, `date:Fecha de clase:is_datetime` = 0; `Nº sesión`; `Revisión` = Estado della nota (Borrador / Revisado / Verificado); `Origen Obsidian` = `CÓDIGO - Nome / CÓDIGO - NN`; icona; contenuto = il testo di `NN.md`, letto con Read e passato **identico** nel parametro del contenuto (non riscriverlo né riassumerlo: greco, ebraico e segni diacritici devono restare byte per byte; lo controlla il confronto del passo 4).
- **Esistente**: `notion-update-page` sulla stessa pagina: contenuto rigenerato e `Revisión`. Non toccare mai `Estado` (è lo stato di studio dell'utente) né le altre proprietà che l'utente gestisce.

## 3. File grandi (per API)
Per ogni valore `"API"`: `$PY -B "$M/inserisci_notion.py" PAGE_ID RUTA [--titolo T]` (sostituisce il segnaposto «⟦file: NOME⟧»). Un audio di due ore pesa ~120 MiB e supera il tempo massimo di una chiamata: lancialo in background con il log in `$L/notion/log_NOME.txt` e controllalo finché termina.
- **Al massimo due caricamenti alla volta** (con più connessioni in parallelo Notion ne chiude qualcuna). Lo script ritenta da solo gli errori di rete fino a 4 volte.
- Se un caricamento fallisce comunque: rilancialo **una** volta da solo. Se fallisce ancora, o **manca la credenziale** (lo script esce con un messaggio chiaro: non ritentare), lascia il segnaposto «⟦file: NOME⟧», scrivilo in `problemi` e aggiungi la voce a `$LAVORO/ariel/in_sospeso.json` (lista JSON, fuori da `$L`: sopravvive all'esecuzione): `{"nota", "materia", "page_id", "file": "<ruta>", "segnaposto": "<nome nella nota>", "data", "vault": "<$V>"}`.
- **File in sospeso di esecuzioni precedenti**: se `in_sospeso.json` esiste, riprova ogni voce il cui `vault` è uguale a `$V` o che non ha il campo `vault` (voci precedenti; stesso comando, con `--segnaposto`); le voci di altri vault restano nel file, intatte. Quelle riuscite si tolgono dal file (se resta vuoto: `rm` a sé).

## 4. Chiusura (per ogni pagina)
1. **Confronto con la nota**: `$PY -B "$M/confronta_notion.py" NOTA.md PAGE_ID` — **per tutte le pagine, nessuna esclusa**. Controlla titoli, riquadri, righe di tabella, blocchi audio/PDF, quantità di testo e segnaposto rimasti. Se dice `"ok": false`: una differenza di file in sospeso resta com'è (passo 3); per le altre rigenera il contenuto e ripeti `notion-update-page` **una** volta, poi riconfronta; se resta diversa, riporta le `differenze` in `problemi` così come sono.
2. `notion-fetch` della pagina: proprietà e icona corrette, `Revisión` = Estado.
3. Frontmatter: `$PY -B "$M/segna_pubblicata.py" NOTA.md URL` (compila `Notion:` se era vuoto e scrive `Publicado:` con data e ora: è la marca che A7 usa per riconoscere le modifiche successive). Non cambiare nient'altro nella nota.
4. Nel `Registro revisione.md` della materia (direttamente: sei l'ultimo agente) una riga per pagina: `data | CÓDIGO - NN | — → pubblicata/ripubblicata in Notion (Revisión X) | URL`.

Rispondi con: `{"pubblicate": [{"nota", "url", "confronto": "ok" | "<differenze>"}], "ripubblicate": [{"nota", "url", "confronto"}], "file_caricati": n, "riusati": n, "in_sospeso": [], "problemi": []}`.
