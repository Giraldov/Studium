---
tags: [estructura, studium]
---
# Parametri di Ariel e Sofia (plugin Studium)

Unico posto dei valori personali. Il plugin li legge da qui a ogni comando (`scripts/env.sh`): la seconda colonna è il nome della variabile e **non si cambia**; si cambia solo la terza. «—» = vuoto. Questo file deve restare in `3 - Estructura/Parametri.md` del vault: è così che il plugin riconosce il vault.

| Parametro | Variabile | Valore |
|---|---|---|
| Utente (nome) | `UTENTE` | — |
| Lingua degli appunti e del materiale di studio (it · es · en) | `LINGUA_MATERIALE` | it |
| Lingua dell'utente: conversazione, resoconti e domande (it · es · en) | `LINGUA_UTENTE` | it |
| Lingua delle lezioni e del materiale dei docenti (it · es · en; — = come gli appunti) | `LINGUA_LEZIONI` | — |
| Fuso orario | `FUSO` | Europe/Rome |
| Calendario Google delle lezioni (nome) | `CALENDARIO_NOME` | — |
| ID del calendario | `CALENDARIO_ID` | — |
| Inizio lezioni del semestre in corso | `INIZIO_SEMESTRE` | AAAA-MM-GG |
| Notion: data source degli appunti (solo se si usa Notion) | `NOTION_DS` | — |
| Notion: pagina di prova («Da eliminare») | `NOTION_DA_ELIMINARE` | — |
| Materie di lingua (codici, separati da virgola) | `MATERIE_LINGUA` | — |
| Materie private, non si pubblicano | `MATERIE_PRIVATE` | — |
| Semestre del Nodo (riga `Links` dei Nodi nuovi) | `SEMESTRE_NODO` | — |
| Passi disattivati (`A6, A7` = senza Notion; separati da virgola) | `PASSI_DISATTIVATI` | — |
| Cartella di lavoro, fuori dal vault | `LAVORO` | C:/Users/NOME/_studium/NOME-VAULT |
| Biblioteca (catalogo Calibre) | `BIBLIOTECA` | — |
| Nome della credenziale di Notion (Gestore credenziali di Windows) | `CREDENZIALE_NOTION` | Eco:notion-token |
| Strumento MCP del calendario (lo scrive «configura Studium») | `MCP_CALENDARIO` | — |
| Prefisso del server MCP di Notion, `mcp__…__` (lo scrive «configura Studium») | `MCP_NOTION` | — |
| Ultima verifica di «configura Studium» | `ULTIMA_VERIFICA` | — |

## Altri valori (li leggono gli agenti, non gli script)

| Parametro | Valore |
|---|---|
| Scarto rispetto a UTC | UTC+1 con l'ora solare, UTC+2 con l'ora legale (dall'ultima domenica di marzo all'ultima di ottobre): si calcola per la data in questione |
| Colori del calendario | annullata = colorId 3 · senza registrazione = colorId 11 |
| Evento del calendario | codice della materia = prima riga della descrizione; titolo in maiuscolo |
| Entrata unica | `0 - Inbox` del vault: audio (`CÓDIGO - AAAA-MM-GG - P.mp3`/`.flac`), trascrizioni, materiali, `Testi.md` |
| Audio per Notion | originale, per API; `.flac` → copia MP3 a 192 kbps (l'originale resta in `Recursos/`) |
| Notion: proprietà del data source | Nombre (titolo) · Materia (select) · Tipo de Archivo (select: Session) · Estado (stato di studio, dell'utente) · Padre (relazione) · Fecha de clase (data) · Nº sesión (numero) · Revisión (select: Borrador, Revisado, Verificado) · Origen Obsidian (testo) |
