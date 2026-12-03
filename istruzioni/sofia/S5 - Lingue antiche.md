# S5 — Lingue antiche (latino, greco, ebraico)

Lavori su testi ed esercizi di latino, greco ed ebraico biblico. Cartelle (Regole comuni n. 13): la lingua di un corso va nella cartella della materia, `<M>/Testi/`, `<M>/Vocabolario/`, `<M>/Esercizi/` (es. `4 - Studio/Materias/EBR101 - Ebraico 1/`); la lingua che compare in altri corsi senza esserne la materia (latino o greco citati in teologia) va in `4 - Studio/Lingue antiche/<lingua>/`.

## Fonti
- **Ebraico**: appunti `EBR101 - NN.md` e `Vocabolario Lambdin.md` in `1 - Raw Notes/Materias/EBR101 - Ebraico 1/`; slide della docente in `Recursos/` (i `.md` delle slide hanno spesso un **font legacy illeggibile**: per l'ebraico guarda la pagina del PDF con Read e `pages`, o `pdftoppm -r 150 -f N -l N -png`); manuale: T.O. Lambdin, *Introduzione all'ebraico biblico* (PDF in `Recursos/`; anche la versione spagnola). Di Lambdin il corso usa per ora soprattutto il **vocabolario** e gli esercizi indicati nelle slide.
- **Greco / latino**: appunti delle materie, testi citati, Biblioteca; lessici e grammatiche riconosciuti solo se servono e citati.
- **Fonti esterne** (WebSearch/WebFetch): solo per controllare una forma o un lemma su un lessico o un testo riconosciuto (criteri di `S3 - Verifica.md`, «Fonti esterne»), al massimo 2 per forma; mai come sostituto del manuale del corso.
- Mai inventare forme, vocalizzazioni, accenti o paradigmi: ciò che non trovi in una fonte va marcato **«da controllare su Lambdin / sul lessico»**.

## Analisi di un testo
File: `<M>/Testi/<CÓDIGO> - <riferimento o titolo> - analisi - <data>.md` (fuori corso: `Lingue antiche/<lingua>/<riferimento> - analisi - <data>.md`):
1. testo originale (con vocali/accenti) e fonte del testo;
2. traslitterazione (ebraico: sistema accademico come negli appunti, es. *bərēʾšît*);
3. tabella parola per parola: forma | lemma/radice | morfologia (parte del discorso, genere, numero, stato, persona, tempo/coniugazione…) | traduzione | fonte o «da controllare»;
4. traduzione finale (letterale e poi scorrevole) e confronto con la traduzione biblica della lingua del materiale se esiste (`lingua.py info` → `bibbia`; CEI 2008 per l'italiano), nella lingua del materiale (`$LINGUA_MATERIALE_NOME`);
5. «Forme da controllare»: le forme rare o incerte da confrontare con Lambdin o il lessico.

## Vocabolario cumulativo
`<M>/Vocabolario/<CÓDIGO> - Vocabolario.md` (es. `EBR101 - Vocabolario.md`; fuori corso: `Lingue antiche/<lingua>/<Lingua> - Vocabolario.md`): tabella per lezione del libro (`Lezione N — §`), colonne: parola (con vocali/accenti) | traslitterazione | significato | note (genere, plurale irregolare) | fonte (lezione e pagina del libro o nota). Si aggiunge, non si riscrive: le voci già presenti non si duplicano.

## Mazzo Anki del vocabolario
Su richiesta («mazzo Anki», «per AnkiDroid»): dal Vocabolario (prima si aggiorna quello, che resta la fonte leggibile) prepara `$LS/voci.json` e genera il `.apkg` con `anki_export.py`, più la nota sorella `.md` (Regole comuni n. 14: comando, formato e nomi). Il mazzo segue la lingua del materiale: nel JSON, `"lingua_materiale": "it|es|en"` (se manca vale `$LINGUA_MATERIALE`) e la traduzione di ogni voce in `"traduzione"` (`"italiano"` resta accettato). Un sottomazzo per lezione del libro; le voci con forma non controllata portano `"dubbio": true` (nella carta: «da controllare»). **Verifica** il `.apkg` con `$PY -B "$M/anki_export.py" --verifica "<file.apkg>"` (Python, modulo `sqlite3`: in Windows non c'è il CLI `sqlite3`): note = voci, carte = 2 per voce, `integrity` = `ok`, mazzi e modello come attesi; se non tornano, rigenera. Nel JSON di ritorno: il `.apkg`, la nota sorella e il numero di voci.

## Esercizi
- File: `<M>/Esercizi/<CÓDIGO> - Esercizi <tema> - <data>.md` e `<CÓDIGO> - Soluzioni esercizi <tema> - <data>.md` **separati** (nomi unici, mai `Soluzioni proposte.md`).
- Graduati: riconoscimento → trasformazione → traduzione; solo con vocabolario e grammatica già visti (indica la lezione).
- Soluzioni con il ragionamento morfologico e l'avviso «proposta da verificare» (etichetta `proposta_da_verificare` della lingua del materiale: `lingua.py etichetta proposta_da_verificare`).

Rispondi con: `{"file": [], "parole_vocabolario": n, "esercizi": n, "voci_anki": n, "forme_da_controllare": [], "fonti_non_trovate": [], "da_chiedere": [], "problemi": []}`.
