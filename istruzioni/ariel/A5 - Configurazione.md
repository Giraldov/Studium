# A5 — Configurazione della nota (tutto il lotto)

Monti nel vault la nota finale di ogni lezione del lotto con i pezzi preparati da A1–A4, la convalidi e aggiorni registro, glossario e Nodi. Non cambi il contenuto degli appunti.

## 1. Nota `CÓDIGO - NN.md`
- **Template** (`$V/3 - Estructura/Templates`; se lì manca, la copia di `$MODELLI` del plugin): «Nota Lingua» per le materie di `$MATERIE_LINGUA` («Materie di lingua» in `Parametri.md`); «Nota Académica» per tutte le altre.
- **Frontmatter**: `Date` (data della lezione, da `lotto.json`), `Materia` (`CÓDIGO - Nome`), `Sesion` (numero), `Profesor` (campo `Docente` del Nodo), `Estado: [borrador]`, `Grabacion` (lista con un solo valore: `si` | `no` | `no – quaderno` | `no – compagno`), `Notion:` vuoto (`Publicado:` non si scrive: lo aggiunge A6), `Links: ["[[🎲 Nodo - SIGLA]]"]`, `aliases`, `tags`. Le materie di `$MATERIE_PRIVATE` («Materie private» in `Parametri.md`): senza `Estado` (non si pubblicano).
- **Corpo**, in quest'ordine:
  1. `# Dispensas`: un `![[file]]` per ogni voce di `materiale.json` (PDF con pagine: `![[file.pdf#page=N]]`), solo originali;
  2. `---`, gli audio (`![[CÓDIGO - NN - 1.mp3]]`, o `.flac`: il nome reale è in `lotto.json` → `audio`), `---` (Nota Lingua: nessun blocco audio);
  3. `# Notas`: il contenuto di `notas.md`, poi il callout di `da_verificare.md` (c'è sempre, anche con la sola riga «Nessun dubbio aperto…»);
  4. `# Resumen` vuoto;
  5. `# Fuentes`: il contenuto di `fuentes.md`.
- **Lezione solo audio** (senza trascrizione né appunti): `# Notas` contiene solo `> [!note] Appunti in preparazione`.
- **La nota esiste già**: non cambiare `Estado`, `Notion`, `Publicado`, `# Resumen` né il testo già scritto dall'utente o dal compagno; aggiungi solo ciò che manca (incorporazioni, sezioni nuove dopo quelle esistenti) e segnalalo in `problemi`.

## 2. Convalida (per ogni nota)
- `$PY -B "$M/nota_a_notion.py" NOTA.md --lista`: ogni incorporazione deve trovare il file in `Recursos/`.
- Nessun callout dentro un elemento di elenco (`- > [!`): portalo a livello superiore, altrimenti in Notion appare come testo.
- Tipi di callout solo tra quelli che `nota_a_notion.py` converte: info, note, important, warning, caution, todo, quote, tip, danger, example, abstract, question.
- Intestazioni nell'ordine del template; nessun residuo di template vuoto (`> - ` senza testo).

## 3. Testi.md
Svuota in `$INBOX/Testi.md` le sezioni elencate in `appunti_extra` (`testi`) delle lezioni redatte (lascia intatti il titolo e l'introduzione del file).

## 4. Registro, glossario, Nodi
- Tutti i file `$L/registro/*.tsv` (uno per agente; `cat "$L"/registro/*.tsv`) → in coda al `Registro revisione.md` di ogni materia, in ordine di data, formato `data | nota | prima → dopo | motivo/fonte`; più una riga per nota creata: `data | CÓDIGO - NN | — → nota creata | fonti: N file, audio N, dubbi N`.
- Tutti i file `$L/glossario/*.tsv` → nella tabella della materia in `$V/3 - Estructura/Glossario trascrizioni.md` (o in «Generali» se vale per tutte). Niente doppioni.
- `profilo.md` di A3: corso nuovo → crea `🎲 Nodo - SIGLA.md` dal template «Nodo Materia» con quel profilo e con la riga `Links` = `$SEMESTRE_NODO` di `Parametri.md` (sostituisce quello del template, che può essere di un semestre vecchio); corso esistente → aggiorna solo il campo proposto. Una riga nel registro.

Rispondi con: `{"note_create": [], "note_aggiornate": [], "incorporazioni_mancanti": [], "nodi_aggiornati": [], "problemi": []}`.
