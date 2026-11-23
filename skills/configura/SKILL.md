---
name: configura
description: "Configuración inicial y revisión de Studium (Ariel y Sofía): detecta el sistema operativo (Windows o macOS), lee la lista de bóvedas de Obsidian para elegir en cuál trabajar, comprueba las herramientas (Python, MarkItDown, ffmpeg, OCR) y, con permiso del usuario, instala las que faltan con winget o Homebrew; comprueba Google Calendar y Notion por conector y por API, y con permiso hace una prueba de ida y vuelta en Notion. Úsala cuando el usuario diga «configura Studium», «verifica Studium», «instala las dependencias de Studium», «actualiza las dependencias de Studium», «revisa la configuración de Ariel/Sofía», la primera vez que usa el plugin, o cuando Ariel o Sofía digan que falta algo. No instala nada sin permiso."
argument-hint: "[verifica | prova | installa | aggiorna]"
---

# Configura Studium

Radice del plugin: `${CLAUDE_PLUGIN_ROOT}`

Serve una sessione con accesso ai file del computer dell'utente (Claude Code o Cowork). Se non c'è, dillo e fermati. All'utente scrivi nella sua lingua, breve. I passi 0 e 1 li fai **tu** (servono le domande all'utente); gli altri controlli li fa il subagente.

0. **Sistema e vault** — `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sistema.py"` (se `python3` non funziona: `python`). Stampa un JSON con il sistema rilevato, il percorso di `obsidian.json` e l'elenco dei vault (`percorso`, `nome`, `esiste`, `aperto`, `parametri` = ha già `3 - Estructura/Parametri.md`).
   - **Se Python non c'è ancora**: il sistema lo dà `uname -s` (`MINGW*`/`MSYS*` = Windows · `Darwin` = macOS · `Linux`), e l'elenco dei vault lo leggi tu con Read da `obsidian.json` (campo `vaults` → `path`): Windows `%APPDATA%\obsidian\obsidian.json` · macOS `~/Library/Application Support/obsidian/obsidian.json` · Linux `~/.config/obsidian/obsidian.json`. Solo lettura.
   - **Chiedi all'utente** con AskUserQuestion, in una sola finestra:
     1. «¿En qué sistema trabajamos?» — prima opzione il sistema rilevato «(Recomendado)», poi gli altri (Windows · macOS · Linux).
     2. «¿En qué bóveda de Obsidian trabajamos?» — i vault che esistono (al massimo 4: prima quelli con `parametri`, poi quelli aperti); nella descrizione il percorso e, se è così, «ya configurada para Studium». Con un solo vault la domanda si fa lo stesso (è una conferma). Se `obsidian.json` non c'è o è vuoto: chiedi il percorso in chat.
   - Salva le risposte: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sistema.py" --vault "<percorso>"` e, **solo se il sistema scelto è diverso da quello rilevato**, `… sistema.py --sistema windows|macos|linux` (se coincide e `sistema_scelto` non è `null`, cancella `~/.studium/sistema` con un `rm` a sé). Senza Python: scrivi tu il percorso in `~/.studium/vault` (una riga).
   - Se `sistema_scelto` e `vault_scelto` ci sono già e l'utente ha chiesto solo «verifica»: non richiedere, di' in una riga quali sono e prosegui.
1. **Dipendenze** — `bash "${CLAUDE_PLUGIN_ROOT}/scripts/installa_dipendenze.sh"` (solo elenco: non cambia nulla). Righe `MANCA nome → comando` (obbligatorie) e `FACOLTATIVO nome → comando`.
   - Se non manca niente di obbligatorio: prosegui (i facoltativi li nomini nel resoconto).
   - Se manca qualcosa: mostra la lista con il comando di ogni voce e chiedi con AskUserQuestion «¿Instalo lo que falta?»: «Sí, lo obligatorio» · «Sí, también lo opcional» · «No, lo instalo yo». Di' nella domanda **come** si installa: Windows con `winget` e `pip` dell'utente (winget accetta le licenze dei pacchetti al posto suo: dillo); macOS con Homebrew e un ambiente Python in `~/.studium/venv`; Linux: i comandi `sudo apt …` li lancia l'utente.
   - Con un sì: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/installa_dipendenze.sh" --installa [--facoltativi] [--accetta-licenze]` (`--accetta-licenze` solo su Windows e solo con il sì dell'utente). Dura alcuni minuti: lancialo in background e controllalo finché termina. Riporta le righe `INSTALLO`, `ERRORE`, `NOTA` così come sono.
   - Uscita 3 = serve un passo dell'utente (manca Homebrew o winget, sistema scelto diverso da quello di questo computer, Linux): mostra il messaggio e i comandi, e fermati qui finché non lo ha fatto. **Homebrew e winget non li installi mai tu.**
   - Su Windows, dopo un'installazione i programmi nuovi si vedono solo in una sessione nuova: dillo e chiedi di riaprire la sessione e ripetere «configura Studium».
   - **Aggiornamenti** (se l'utente chiede «actualiza», o come riga in più del resoconto): `bash "${CLAUDE_PLUGIN_ROOT}/scripts/installa_dipendenze.sh" --aggiorna` elenca le righe `AGGIORNABILE nome → comando` di ciò che è già installato e ha una versione nuova (pacchetti Python con `pip --dry-run`; programmi con `winget upgrade` o `brew outdated`); non cambia nulla. Mostra l'elenco e chiedi con AskUserQuestion «¿Actualizo?»; solo con un sì: `… --aggiorna --installa [--accetta-licenze]`, e dopo ripeti la verifica (passo 2), che comprende la conversione di prova. Se un pacchetto cambia di versione principale (es. 6 → 7), dillo nella domanda.
2. **Verifica** — lancia il subagente `studium:configurazione` (`Agent`, `description`: «Configurazione · verifica») con il prompt:
   `Radice del plugin: ${CLAUDE_PLUGIN_ROOT}` · `modo: verifica` · `vault: <percorso scelto>` · `sistema: <sistema scelto>`.
3. Se risponde con `da_chiedere` (manca `Parametri.md`, o valori obbligatori): chiedi i valori all'utente (AskUserQuestion o in chat; mai chiedere il token di Notion), poi riprendi l'agente con le risposte. Se manca un file del vault che ha un modello nel plugin (template, `.base`), chiedi all'utente se copiarlo da `${CLAUDE_PLUGIN_ROOT}/modelli/` e, con il suo sì, copialo tu (`cp -n`, mai sovrascrivere).
4. Mostra la **tabella** ✔/✘/○ dell'agente (controllo · esito · dettaglio · rimedio), con le lezioni della settimana lette dal calendario. Se resta una ✘ di strumenti, torna al passo 1.
5. **Prova in Notion** — solo se i controlli di Notion (connettore, schema, API) sono ✔: chiedi all'utente il permesso con AskUserQuestion, dicendo che cosa farà: «crea una pagina di prova dentro "Da eliminare", carica un PDF di una pagina e un audio di 5 secondi, la rilegge e la confronta; ¿la borro al terminar?». Opzioni: «Sí, y bórrala» · «Sí, y déjala para verla» · «No». Con un sì: riprendi l'agente (o lancialo di nuovo) con `modo: prova` · `permesso dell'utente: sì` · `cancellare: sì|no`.
6. **Resoconto**: sistema e vault scelti; tabella finale; ciò che resta da fare all'utente, in ordine; e la riga «Listo: di "Ariel" para procesar clases o "Sofia" para estudiar» solo se non resta nessuna ✘. Di' che l'esito è annotato in `3 - Estructura/Parametri.md` (righe `MCP_CALENDARIO`, `MCP_NOTION`, `ULTIMA_VERIFICA`).

Argomento dell'utente (facoltativo): $ARGUMENTS
