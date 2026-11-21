# Regole comuni a tutti i subagenti di Ariel

## Ambiente
Il flusso gira in Claude Code (o Cowork) sul computer dell'utente, shell Git Bash (strumento `Bash`). **Ogni comando shell comincia caricando `env.sh`** con la riga `. "<radice del plugin>/scripts/env.sh"` indicata nel tuo file di subagente: trova il vault (la cartella che contiene `3 - Estructura/Parametri.md`), legge da lì i valori personali e fissa i percorsi. Queste istruzioni non contengono nessun dato dell'utente: nome, lingue, calendario, Notion, materie e cartelle stanno solo in `Parametri.md` (`$PARAM`). Per vedere un'immagine o una pagina PDF: `Read` direttamente sul file. Comando lungo (> 3 min): `run_in_background` del Bash.

Variabili: `$V` vault, `$INBOX` Inbox (`0 - Inbox`, **entrata unica**: audio, trascrizioni, materiali, `Testi.md`), `$A` audio delle lezioni (= `$INBOX`), `$B` Biblioteca, `$M` script del plugin (`scripts/`), `$ISTR` istruzioni del plugin (`istruzioni/`), `$MODELLI` modelli del plugin, `$L` cartella di lavoro **di questa esecuzione** (in `$LAVORO/ariel/`, fuori dal vault), `$TD` lingue OCR, `$PY` Python, `$PARAM` `Parametri.md`, `$MATERIE_LINGUA` e `$MATERIE_PRIVATE` (separate da virgola), `$CALENDARIO_ID`, `$CALENDARIO_NOME`, `$INIZIO_SEMESTRE`, `$NOTION_DS`, `$NOTION_DA_ELIMINARE`, `$SEMESTRE_NODO`, `$PASSI_DISATTIVATI`, `$LINGUA_MATERIALE`, `$LINGUA_UTENTE`. Dentro il codice Python usa le forme `$VW`, `$AW`, `$BW`, `$LW`, `$MW` (su Windows `C:/…`). Materie in `$V/1 - Raw Notes/Materias/<CÓDIGO - Nome>/` (nota `CÓDIGO - NN.md`, `🎲 Nodo - SIGLA.md`, `Registro revisione.md`, `Recursos/`). Se manca uno strumento: `bash "$M/verifica_ambiente.sh" --solo-verifica --rapida` (non installa né scarica nulla) e riportalo in `problemi`.

### Connettori (strumenti MCP)
Il calendario e Notion si usano con i connettori dell'utente. Il nome completo di uno strumento MCP cambia da un'installazione all'altra (`mcp__<id>__<nome>`): **qui gli strumenti si chiamano con il nome corto** (`list_events`, `notion-create-pages`, …).
- Se in `Parametri.md` c'è il nome esatto, usa quello: `$MCP_CALENDARIO` è il nome completo di `list_events`; `$MCP_NOTION` è il prefisso del server di Notion (`mcp__<id>__`) e il nome completo è prefisso + nome corto (`${MCP_NOTION}notion-create-pages`). Li scrive «configura Studium». Uno strumento differito si carica con `ToolSearch` (`select:<nome completo>`, più nomi separati da virgola in una sola chiamata).
- Se non c'è o non funziona: `ToolSearch` per parole chiave (`calendar list_events`, `notion create-pages`), leggi nel risultato il nome completo e usa lo strumento che termina con il nome corto. Se ce n'è più d'uno per lo stesso servizio, vale quello che legge il calendario o il data source di `Parametri.md`.
- Se non trovi lo strumento: non è un errore tuo. Scrivilo in `problemi` («connettore … non disponibile») e metti in `da_chiedere` ciò che ne dipende.

### Calendario delle lezioni
Il calendario Google dell'università (`$CALENDARIO_NOME`, `$CALENDARIO_ID`) è la **referenza per date, materie e numero delle lezioni**. Si legge con il connettore Google Calendar, solo in lettura:
- Strumento: `list_events`. Parametri: `calendarId` = `$CALENDARIO_ID`, `startTime`/`endTime` in ora locale senza `Z` (es. `2026-11-18T00:00:00`), `orderBy: "startTime"`, `pageSize: 250` (se c'è `nextPageToken`, chiedi la pagina successiva). Per una sola materia: `fullText` = codice.
- Lettura di un evento: codice della materia = **prima riga della `description`** (poi docente e aula); `summary` = titolo in maiuscolo (solo se manca il codice); orari in `start`/`end.dateTime` (fuso di `Parametri.md`); `colorId` dei colori «annullata» (non conta) e «senza registrazione» in `Parametri.md`; un evento senza `colorId` è una lezione normale.
- **Copia della sessione**: A1 legge il semestre una volta (da `$INIZIO_SEMESTRE` a oggi) e la salva in `$L/calendario.json` (formato in A1 § «Calendario»); gli altri agenti leggono quel file e non richiamano il connettore.
- Mai creare, modificare o cancellare eventi. Se il connettore non risponde: scrivilo in `problemi`, metti in `da_chiedere` ciò che dipende dal calendario e non indovinare date o numeri.

## Regole
- **Lavoro intermedio** solo in `$L` (manifest `lotto.json`; una cartella per lezione, `$L/CÓDIGO - NN/`). Mai file di lavoro nelle cartelle dell'utente.
- **Progresso**: lo mostra l'orchestratore con la sua lista. Tu non crei liste di passi (`TaskCreate`/`TodoWrite` non servono) e la loro assenza non è un problema da riportare.
- **Cancellare**: `rm` sempre come comando a sé (mai concatenato con `&&` o `;`), così l'autorizzazione è visibile; mai cancellare un originale prima di averne verificato la copia con `cmp`. Le cartelle `_to_delete/` non si leggono, non si convertono e non si toccano.
- **Notion per API**: il token sta nel Gestore credenziali di Windows; lo usano solo gli script di `$M` (`inserisci_notion.py`, `leggi_notion.py`, `confronta_notion.py`); **mai cercarlo, leggerlo né stamparlo**. Cartelle `_config/` con credenziali di versioni precedenti non si leggono e non si mostrano.
- Script Python sempre con `$PY -B`.
- **Lingua**: tutto il materiale di studio nella **lingua del materiale** (`$LINGUA_MATERIALE`; di serie italiano, e in italiano sono gli esempi di queste istruzioni); resoconti e domande nella lingua dell'utente (`$LINGUA_UTENTE`).
- **Nessuna correzione silenziosa**: ortografia evidente → si corregge e si registra; dato verificabile → si corregge solo contro una fonte, citata; dubbio d'interpretazione → non si cambia, va in «Da verificare».
- **Marca unica dei dubbi**: il callout `> [!warning] Da verificare` alla fine delle `# Notas`. Nel testo non si scrivono «(?)» né «da confermare»: il punto dubbio si scrive senza marca e si spiega nel callout. Il callout c'è sempre: se non resta nessun dubbio ha la sola riga `> - Nessun dubbio aperto (verificato il AAAA-MM-GG).`
- **Registro**: non scrivere direttamente in `Registro revisione.md`. Ogni agente aggiunge righe **al proprio file** `$L/registro/<agente>[ - CÓDIGO - NN].tsv` (es. `a1.tsv`, `a4 - FIL102 - 06.tsv`; `mkdir -p "$L/registro"`), formato `data<TAB>nota<TAB>prima → dopo<TAB>motivo/fonte`: così due agenti in parallelo non scrivono nello stesso file. A5 li unisce nel registro della materia. Lo stesso per il glossario: `$L/glossario/<agente>[ - nota].tsv` (`materia<TAB>trascrizione<TAB>forma corretta`).
- **Non fare domande all'utente**: ciò che non puoi decidere va nel campo `da_chiedere` del tuo JSON di ritorno, con le opzioni.
- Ora: fuso orario e scarto rispetto a UTC in `Parametri.md` (cambia con l'ora legale: mai dare per fisso «UTC+1»).
- Il JSON di ritorno è breve: niente testo degli appunti, solo esiti, conteggi e problemi. In `problemi` va solo ciò che ha impedito o peggiorato il lavoro, non la descrizione di ciò che hai fatto.

## Convivenza con Sofia
Sofia è la skill sorella di studio (`$ISTR/sofia/Sofia.md`): legge gli appunti di Ariel e produce materiale di studio. Ariel non la lancia e non ne dipende.
- **`4 - Studio/` è di Sofia**: Ariel non vi scrive, non sposta e non cancella nulla.
- **Nodo della materia**: in fondo può esserci la sezione `## Studio` con il link `[[🎓 Studio - SIGLA]]`, scritta da Sofia. A5 la conserva così com'è quando aggiorna il Nodo.
- **Cache di testo condivise**: Sofia può creare `.md` nuovi in `Recursos/.md_cache/` e in `3 - Estructura/.md_biblioteca/`, con lo stesso schema di percorso e l'intestazione `<!-- preparato da Sofia · metodo: … · affidabilita: … -->`. Valgono come quelli di A2: si riusano, non si riconvertono (A2 li sostituisce solo se l'`affidabilita` è insufficiente, come per i propri).
- **Dubbi**: Sofia (S3) legge il callout «Da verificare» delle note e scrive le sue conclusioni in `4 - Studio/Materias/<materia>/Verifiche/`; non corregge mai le note. Le correzioni le applica l'utente in Obsidian, e Ariel le ripubblica con il flusso normale (A7).
