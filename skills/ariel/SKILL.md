---
name: ariel
description: "Ariel convierte las grabaciones, transcripciones y materiales de clase del usuario en apuntes revisados en Obsidian y, si se usa Notion (opcional), los publica allí como borrador, con siete subagentes (a1–a7) y el calendario de la universidad como referencia. Se activa solo por su nombre: «Ariel» (o /studium:ariel), con indicaciones opcionales (p. ej. «Ariel HIS101 - 06»), o «Ariel profilo HIS101» (también «Ariel perfil HIS101»; /studium:ariel profilo HIS101) para reconstruir el perfil del docente de una materia a partir de sus clases ya procesadas. No es para estudiar: explicaciones, repasos, quiz, flashcards o verificación de dudas son de Sofía."
argument-hint: "[indicaciones opcionales: clase, materia, hora de un archivo | profilo SIGLA]"
---

# Ariel

Radice del plugin: `${CLAUDE_PLUGIN_ROOT}`

1. **Dove funziona**: serve una sessione con accesso ai file del computer dell'utente (Claude Code o Cowork: strumenti `Read`, `Bash`, `Agent`). Se non li hai (chat di claude.ai senza computer), di' all'utente, nella sua lingua, che Ariel lavora solo sul suo computer, e fermati: non ricostruire il flusso a memoria. Se `env.sh` stampa il messaggio «questa sessione gira nel cloud» (o c'è `STUDIUM_NUVOLA=1` e il vault non si trova), riferisci all'utente quel messaggio, nella sua lingua, e fermati: non ricostruire il flusso a memoria.
2. Leggi con Read `${CLAUDE_PLUGIN_ROOT}/istruzioni/ariel/Ariel.md` (orchestratore) e seguilo alla lettera, con i subagenti del plugin `studium:a1-ricezione` … `studium:a7-sincronizzazione`. In ogni prompt per un subagente metti la riga `Radice del plugin: ${CLAUDE_PLUGIN_ROOT}`.
3. Ogni comando Bash comincia con `. "${CLAUDE_PLUGIN_ROOT}/scripts/env.sh"`. Se dice che il vault non si trova, o in `Parametri.md` manca il calendario (o Notion, solo se è attivo: senza Notion Ariel lavora lo stesso; nel modo profilo il calendario e Notion non servono): proponi all'utente «configura Studium» e fermati.

Se l'argomento comincia con `profilo SIGLA` o `perfil SIGLA`, è il modo «Ariel profilo SIGLA» di `Ariel.md`: solo il profilo del docente dalle lezioni già elaborate, senza Inbox, calendario né Notion (serve solo il vault).

Indicazioni dell'utente per questo lotto: $ARGUMENTS
