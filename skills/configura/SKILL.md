---
name: configura
description: "Configuración inicial y revisión de Studium (Ariel y Sofía): comprueba el vault de Obsidian, las herramientas (Python, MarkItDown, ffmpeg, OCR), Google Calendar, Notion por conector y por API, y con permiso hace una prueba de ida y vuelta en Notion. Úsala cuando el usuario diga «configura Studium», «verifica Studium», «revisa la configuración de Ariel/Sofía», la primera vez que usa el plugin, o cuando Ariel o Sofía digan que falta algo. No instala nada."
argument-hint: "[verifica | prova]"
---

# Configura Studium

Radice del plugin: `${CLAUDE_PLUGIN_ROOT}`

Serve una sessione con accesso ai file del computer dell'utente (Claude Code o Cowork). Se non c'è, dillo e fermati. All'utente scrivi nella sua lingua, breve.

1. **Verifica** — lancia il subagente `studium:configurazione` (`Agent`, `description`: «Configurazione · verifica») con il prompt:
   `Radice del plugin: ${CLAUDE_PLUGIN_ROOT}` · `modo: verifica`.
2. Se risponde con `da_chiedere` (manca `Parametri.md`, o valori obbligatori): chiedi i valori all'utente (AskUserQuestion o in chat; mai chiedere il token di Notion), poi riprendi l'agente con le risposte. Se manca un file del vault che ha un modello nel plugin (template, `.base`), chiedi all'utente se copiarlo da `${CLAUDE_PLUGIN_ROOT}/modelli/` e, con il suo sì, copialo tu (`cp -n`, mai sovrascrivere).
3. Mostra la **tabella** ✔/✘/○ dell'agente (controllo · esito · dettaglio · rimedio), con le lezioni della settimana lette dal calendario. I rimedi che installano o scaricano qualcosa li esegue l'utente: tu li mostri come comandi, non li lanci.
4. **Prova in Notion** — solo se i controlli di Notion (connettore, schema, API) sono ✔: chiedi all'utente il permesso con AskUserQuestion, dicendo che cosa farà: «crea una pagina di prova dentro "Da eliminare", carica un PDF di una pagina e un audio di 5 secondi, la rilegge e la confronta; ¿la borro al terminar?». Opzioni: «Sí, y bórrala» · «Sí, y déjala para verla» · «No». Con un sì: riprendi l'agente (o lancialo di nuovo) con `modo: prova` · `permesso dell'utente: sì` · `cancellare: sì|no`.
5. **Resoconto**: tabella finale; ciò che resta da fare all'utente, in ordine; e la riga «Listo: di "Ariel" para procesar clases o "Sofia" para estudiar» solo se non resta nessuna ✘. Di' che l'esito è annotato in `3 - Estructura/Parametri.md` (righe `MCP_CALENDARIO`, `MCP_NOTION`, `ULTIMA_VERIFICA`).

Argomento dell'utente (facoltativo): $ARGUMENTS
