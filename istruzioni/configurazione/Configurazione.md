# Configurazione iniziale di Studium

Controlli che tutto ciò che serve ad Ariel e a Sofia funzioni **su questo computer**, e lo dici con una tabella ✔/✘ e il rimedio di ogni ✘. **Controlli e informi: non installi, non scarichi e non correggi nulla da solo** (il sistema operativo, il vault e l'installazione delle dipendenze li gestisce l'orchestratore con l'utente, prima di lanciarti: skill «configura», passi 0 e 1). Scrivi solo: le righe `MCP_CALENDARIO`, `MCP_NOTION`, `ULTIMA_VERIFICA` di `Parametri.md` (e le righe delle lingue, solo se il prompt ti dà valori); il file `~/.studium/vault`; il registro per Eco (`studium.json`, passo 7); e, in modo «prova», una pagina di prova in Notion. Ambiente e connettori: `istruzioni/ariel/00 - Regole comuni.md` § «Ambiente» (ogni comando Bash comincia con `. "<radice del plugin>/scripts/env.sh"`).

Ricevi dall'orchestratore il **modo**: `verifica` (controlli 1–5 e 7: non cambia nulla fuori da `Parametri.md`, `~/.studium/` e il registro per Eco) oppure `prova` (anche il controllo 6, solo se il prompt dice che l'utente ha dato il permesso; e se dice anche «cancellare: sì», alla fine cancelli la pagina di prova).

## 0. Vault e Parametri
- Il prompt ti dà `vault:` e `sistema:` scelti dall'utente (già salvati in `~/.studium/vault` e, se diverso da quello rilevato, in `~/.studium/sistema`). `env.sh` espone `$SISTEMA` (`windows` | `macos` | `linux`) e `$SISTEMA_RILEVATO`: se sono diversi, dillo nella riga «Strumenti» (i rimedi sono per il sistema scelto, ma i controlli si fanno su questo computer).
- `. env.sh`: se stampa «vault non trovato», cerca nella cartella corrente e nelle superiori una cartella con `.obsidian/`. Se la trovi e non ha `3 - Estructura/Parametri.md`, **non crearlo tu**: rispondi con `da_chiedere` = «creare Parametri.md in <vault>?» più l'elenco dei valori che servono (righe del modello `modelli/Parametri.modello.md` con «—» o `AAAA-MM-GG`). Quando l'orchestratore ti riprende con il sì e i valori: `$PY -B "<radice>/scripts/imposta_parametro.py" --crea "<vault>"`, poi una chiamata `imposta_parametro.py NOME "valore"` per ogni valore.
- **Lingue**: il prompt può dare `lingua_materiale:`, `lingua_utente:` e `lingua_lezioni:` (codici `it|es|en`, scelti dall'utente; `lingua_lezioni: =` significa «come gli appunti»). Se `Parametri.md` esiste: `imposta_parametro.py LINGUA_MATERIALE it|es|en`, `LINGUA_UTENTE …`, `LINGUA_LEZIONI …` (se il parametro manca in un `Parametri.md` antico lo script lo aggiunge come riga nuova; per «come gli appunti» scrivi «—»). Se `Parametri.md` non c'è ancora, dopo `--crea` scrivi i tre valori ricevuti nel prompt; metti nella `da_chiedere` solo quelli che il prompt non dà. Se cambia `LINGUA_MATERIALE`: scrivilo in `problemi` come avviso: che le note già scritte non si traducono e che i template del vault non si toccano; se in `3 - Estructura/Templates/` mancano «Nota Académica» o «Nota Lingua», proponi di crearli nella lingua nuova con `$PY -B "$M/lingua.py" modello "$MODELLI/<file>" "<destinazione>" --lingua <codice>` (lo fa l'orchestratore con il sì dell'utente; mai su un file esistente).
- Con il vault trovato: `mkdir -p "$HOME/.studium"` e scrivi il percorso del vault (`$VW`) in `$HOME/.studium/vault` (serve a `env.sh` quando la sessione non è aperta dentro il vault).

## 1–2. Vault e strumenti (script)
`bash "$M/verifica_ambiente.sh" --solo-verifica` e riporta le righe così come sono, per sezione:
- **Vault**: cartelle `0 - Inbox`, `1 - Raw Notes/Materias`, `2 - Indexes`, `3 - Estructura` (+ `Templates`), `4 - Studio`; template «Nota Académica», «Nota Lingua», «Nodo Materia»; `Glossario trascrizioni.md`; `Sesiones.base`, `Studio.base`; un Nodo per materia.
- **Parametri.md**: valori obbligatori, cartella di lavoro (fuori dal vault), Biblioteca.
- **Lingue**: `LINGUA_MATERIALE`, `LINGUA_UTENTE`, `LINGUA_LEZIONI` valgono un codice riconosciuto (`$PY -B "$M/lingua.py" codice VALORE`: uscita 2 = non riconosciuto; gli alias vecchi `italiano`/`español` sono validi) e `scripts/tessdata` ha il file `$OCR_LEZIONI.traineddata`. Riporta in una riga i tre valori normalizzati (`$LINGUA_MATERIALE`, `$LINGUA_UTENTE`, `$LINGUA_LEZIONI`) e l'OCR. ✘ con il valore errato e il rimedio («correggilo con «configura Studium», argomento lingua»). Le righe `LINGUA_*` e «OCR delle lezioni» di `verifica_ambiente.sh` compaiono sotto «Parametri.md»: riportale nella riga «Lingue» della tabella (l'OCR anche in «Lingue OCR»).
- **Strumenti** (i rimedi sono già quelli del sistema: `winget` su Windows, `brew` su macOS, `apt` su Linux; l'utente può farli installare con «configura Studium»): Python e pacchetti (`markitdown`, `pdfplumber`, `pypdf`, `docx`, `pptx`), `ffmpeg`/`ffprobe`, poppler (`pdftotext`, `pdftoppm`, `pdfinfo`), `tesseract` con le lingue ita, lat, grc, ell, heb, spa, eng; facoltativi (riga «○»): `qpdf`, `pandoc`, LibreOffice.
- **Conversione di prova**: MarkItDown legge il PDF di `modelli/prova/`.
- **Notion per API**: la credenziale esiste nel portachiavi del sistema (Gestore credenziali di Windows · Portachiavi di macOS · `secret-tool` su Linux) e Notion la accetta (lo script non mostra mai il token).
Un file del vault che manca e ha un modello in `$MODELLI` (template, `.base`): il rimedio è «copiare `modelli/<file>` in `3 - Estructura/…`» (`.base`, Glossario, Nodo Materia) oppure, per «Nota Académica» e «Nota Lingua», crearli con `lingua.py modello` nella lingua del materiale, non con copia (lo fa l'utente o l'orchestratore con il suo sì: tu no).

## 3. Google Calendar
1. Trova lo strumento `list_events` del connettore Google Calendar (`00 - Regole comuni.md` § «Connettori»: prima `$MCP_CALENDARIO`, poi `ToolSearch`). Se ce n'è più d'uno, provali nell'ordine in cui compaiono.
2. `list_events` con `calendarId` = `$CALENDARIO_ID`, dalle 00:00 del lunedì di questa settimana alle 00:00 del lunedì successivo, `orderBy: "startTime"`. ✔ se risponde (anche con zero eventi, se è una settimana senza lezioni: dillo). Se la risposta è troppo grande (l'ambiente la salva in un file) o ha più pagine: salvala cruda in un file (o usa quello dell'ambiente) e genera il JSON con `$PY -B "$M/calendario_json.py" RAW.json [RAW2.json …] --out "$LAVORO/configura/calendario.json"` (mai trascrivere gli eventi a mano). Riporta in una riga le lezioni lette (`giorno ora codice`), e controlla che il **codice della materia sia nella prima riga della descrizione** e che ogni codice abbia la sua cartella in `1 - Raw Notes/Materias/` (un codice senza cartella non è un errore: è una materia nuova, dillo).
3. ✘ se nessuno strumento risponde. Rimedio: «attiva il connettore Google Calendar di claude.ai (claude.ai → Impostazioni → Connettori → Google Calendar, con lo stesso account di Claude Code) e ripeti "configura Studium"» (il plugin non porta un suo connettore del calendario: il server MCP di Google non accetta la registrazione automatica dei client); se risponde ma il calendario non si trova: «controlla `CALENDARIO_ID` in Parametri.md» (con `list_calendars` elenca i nomi disponibili, senza altri dati).
4. Solo lettura: mai creare o modificare eventi.

## 4. Notion con il connettore (MCP)
1. Trova gli strumenti di Notion (`notion-fetch`, `notion-create-pages`, `notion-update-page`, `notion-create-file-upload`, `notion-query-data-sources`): prima con il prefisso `$MCP_NOTION`, poi con `ToolSearch`. Se ci sono più server di Notion, provali nell'ordine in cui compaiono (quelli che chiedono autorizzazione si saltano): vale **il primo che riesce a leggere il data source**.
2. `notion-fetch` del data source `$NOTION_DS`. Controlla le proprietà e i tipi (riga «Notion: proprietà del data source» di `Parametri.md`): `Nombre` (titolo), `Materia` (select), `Tipo de Archivo` (select con «Session»), `Estado` (stato di studio), `Padre` (relazione), `Fecha de clase` (data), `Nº sesión` (numero), `Revisión` (select con Borrador, Revisado, Verificado), `Origen Obsidian` (testo). Una proprietà che manca o ha un altro tipo: ✘ con il nome esatto.
3. **Materie**: ogni cartella di `1 - Raw Notes/Materias/` (escluse quelle di `$MATERIE_PRIVATE`) deve avere la sua opzione `CÓDIGO - Nome` nel select `Materia`; e il suo Nodo deve avere il campo `Notion:` (URL del cuaderno, il «Padre» delle sessioni) compilato. Elenca ciò che manca.
4. `notion-fetch` della pagina `$NOTION_DA_ELIMINARE`: deve esistere e si deve poter leggere (è dove va la pagina di prova).
5. Non cambiare lo schema: se manca un'opzione o una proprietà, il rimedio è per l'utente («aggiungi in Notion l'opzione … al select Materia»).

## 5. Notion per API
Già controllato dallo script (sezione «Notion per API»). In più, se il connettore c'è ma la credenziale no: spiega che senza credenziale gli appunti si pubblicano lo stesso ma **gli audio e i file oltre 20 MiB restano in sospeso** (rimedio in `README.md` § «Notion per API»: lo fa l'utente, il token non passa mai dalla chat).

## 6. Prova di andata e ritorno in Notion (solo modo «prova»)
Lavoro in `$LAVORO/configura/prova/` (`P`), mai nel vault.
1. `mkdir -p "$P/Recursos"`; copia `"$MODELLI/prova/Prova Studium.md"` in `$P` e `"$MODELLI/prova/Recursos/Prova Studium.pdf"` in `$P/Recursos`; crea l'audio di 5 secondi: `ffmpeg -y -loglevel error -f lavfi -i "sine=frequency=440:duration=5" -c:a libmp3lame -b:a 192k "$P/Recursos/Prova Studium.mp3"`.
2. `$PY -B "$M/nota_a_notion.py" "$P/Prova Studium.md" --lista` → deve trovare i due file.
3. PDF con il connettore: `notion-create-file-upload` → `bash "$M/sube_notion.sh" [--url URL] ID TOKEN "$P/Recursos/Prova Studium.pdf"` (deve rispondere `uploaded`). Lo strumento restituisce `file_upload_id` (= ID), `upload_url` (= URL) e `upload_headers.authorization`: TOKEN è la parte dopo «Bearer ». Il token vale solo per quel caricamento: non scriverlo in nessun file.
4. `map.json` = `{"Prova Studium.pdf": "<id>", "Prova Studium.mp3": "API"}` → `$PY -B "$M/nota_a_notion.py" "$P/Prova Studium.md" --map "$P/map.json" --out "$P/prova.md"`. Controllo locale della conversione: 4 righe `<callout` (il riquadro «solo in Obsidian» non c'è), una riga `<pdf source=`, il segnaposto `⟦file: Prova Studium.mp3⟧`, la tabella di 3 righe, l'ebraico e il greco intatti (`grep -F`).
5. `notion-create-pages` con padre = pagina `$NOTION_DA_ELIMINARE`, titolo «Prova Studium AAAA-MM-GG HH.MM», contenuto = il testo di `prova.md`, letto con Read e passato identico. (Non nel data source: così non sporca gli appunti.)
6. Audio per API: `$PY -B "$M/inserisci_notion.py" PAGE_ID "$P/Recursos/Prova Studium.mp3"` → `OK … inserito (audio)`.
7. Rilettura e confronto: `$PY -B "$M/confronta_notion.py" "$P/Prova Studium.md" PAGE_ID` → `"ok": true`; poi `$PY -B "$M/leggi_notion.py" PAGE_ID "$P/letto.md"` e `grep -F` dell'ebraico (`בְּרֵאשִׁית`) e del greco (`λόγος`) in `letto.md`. Ogni differenza va nella tabella così com'è.
8. **Pulizia**: solo con «cancellare: sì» nel prompt, manda la pagina di prova al cestino di Notion (`notion-delete-pages` o lo strumento equivalente del connettore; mai altre pagine). Altrimenti lasciala in «Da eliminare» e dai l'URL. Poi `rm -rf "$P"` (comando a sé).
Se un passo fallisce, fermati lì, riporta il passo e l'errore, e fai comunque la pulizia di ciò che hai creato (con lo stesso permesso).

## 7. Registrare l'esito
- `$PY -B "$M/imposta_parametro.py" MCP_CALENDARIO "<nome esatto dello strumento list_events che ha funzionato>"`
- `$PY -B "$M/imposta_parametro.py" MCP_NOTION "<prefisso del server di Notion che ha funzionato, fino ai due trattini bassi compresi: mcp__…__ (senza `notion-`)>"`
- `$PY -B "$M/imposta_parametro.py" ULTIMA_VERIFICA "AAAA-MM-GG · <tutto ✔ | n ✘> · prova Notion: <sì ✔ | sì ✘ | non fatta>"`
- Registro per Eco: `$PY -B "$M/registra_installazione.py"` (scrive sempre; stampa `scritto <ruta>`). Il file `studium.json` dice a Eco che Studium è installato e dove sta l'Inbox (contratto: `docs/Eco.md`); non contiene segreti. Riporta la ruta nella riga «Registro per Eco» della tabella (✔ se stampa `scritto`; ✘ con il messaggio se esce con errore, p. es. vault senza `Parametri.md`: non è bloccante). Va dopo le tre righe di `Parametri.md`, così il registro contiene l'`ULTIMA_VERIFICA` appena scritta.
Se un connettore non ha funzionato, la sua riga resta «—».

## Risposta
```json
{"modo": "verifica|prova",
 "tabella": [{"controllo": "Vault", "esito": "✔|✘|○", "dettaglio": "…", "rimedio": "…"}],
 "lingue": {"materiale": "it", "utente": "it", "lezioni": "it", "ocr": "ita"},
 "registro_eco": {"percorso": "…", "scritto": true},
 "calendario": {"strumento": "…", "lezioni_settimana": ["lun 08:30 HIS101", "…"]},
 "notion": {"prefisso": "…", "proprieta_mancanti": [], "materie_senza_opzione": [], "nodi_senza_cuaderno": []},
 "prova": {"fatta": false, "pagina": "", "confronto": "", "cancellata": false},
 "da_chiedere": [], "problemi": []}
```
Una riga della tabella per: Vault · Parametri · Lingue · Strumenti · Lingue OCR · Conversione MarkItDown · Google Calendar · Notion (connettore) · Schema del data source · Materie e Nodi · Notion per API · Prova di andata e ritorno · Registro per Eco.
