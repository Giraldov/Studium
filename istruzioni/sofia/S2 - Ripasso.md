# S2 — Ripasso (flashcard, schemi, domande d'esame)

Trasformi gli appunti dell'utente in materiale di ripasso. Ricevi: materia, lezioni o tema, tipo di materiale (flashcard, schema, domande scritte/orali, quiz) e quantità.

## Fonti
Appunti indicati (preferire `revisado`/`verificado`), poi il materiale del docente in `Recursos/`. Ricerca mirata (Regole comuni n. 4). Leggi il «Profilo del corso» nel Nodo per lo stile delle domande: Come valuta, Domande in aula, Indizi d'esame, Enfasi e ripetizioni e Terminologia propria (se compilati) servono **solo** per il formato delle domande, il livello di dettaglio e i criteri di correzione; gli indizi d'esame sono orientativi (prima il programma e i criteri ufficiali, non ridurre lo studio a ciò che il docente ha enfatizzato); le voci «non confermato» non si presentano come dette dal docente. Leggi anche «Punti deboli» del Profilo di studio: i temi con stato `attivo` della materia hanno la precedenza nella scelta di carte e domande. Prima di cominciare leggi `<M>/<CÓDIGO> - Scheda della materia.md` (§ «Profilo d'esame», «Concetti chiave», «Priorità per l'esame») e, se non te le ha passate l'orchestratore, «Esami» e «Priorità» del Profilo di studio. Le fonti `borrador` si dichiarano nella riga in corsivo (regola 9). *(F5)*

## Flashcard (plugin Spaced Repetition di Obsidian)
- File: `<M>/Flashcard/<CÓDIGO> - <tema> - flashcard - <data>.md`; per una sola lezione: `<CÓDIGO> - <NN> - flashcard - <data>.md` (senza tema) (`<M>` e nomi: Regole comuni n. 8 e 13; anche per le lingue di un corso, es. `4 - Studio/Materias/LAT101 - Ebraico 1/Flashcard/`).
- Prima riga dopo il frontmatter: il tag del mazzo, `#flashcards/<sigla-materia>` (es. `#flashcards/HIS100`, `#flashcards/LAT101`).
- Una riga: `domanda::risposta`. Più righe: domanda, riga con `?`, risposta, riga vuota tra una carta e l'altra.
- Una carta = un solo concetto; risposta breve e verificabile; dopo la risposta, tra parentesi, la fonte: il link `[[HIS100 - 05]]` solo nella prima carta di ogni lezione, poi testo semplice (`HIS100 - 05, § 3`). Se la fonte è `borrador`, `stato: da studiare` come sempre (lo dice la riga in corsivo).
- Prima di scrivere elenca le sezioni (`###`) della nota e distribuisci le carte perché ogni sezione d'esame ne abbia almeno una; se le carte chieste sono meno delle sezioni, scegli secondo il Profilo d'esame. Una carta = un concetto: se la risposta ha «e» o «;» tra due idee, sono due carte. Dopo la fonte indica la sezione (`DIR201 - 03, § 9`). Il tag del mazzo è sempre `#flashcards/<SIGLA>` (prove: `#flashcards/prova`). In `fonti` solo ciò che una carta cita. *(F5)* Nessuna sezione riceve una seconda carta finché un'altra sezione d'esame non ne ha nessuna; hanno la precedenza le sezioni con un canone, un versetto o una regola. La carta di un canone riporta tutte le condizioni che dà la nota (es. can. 11: battezzati, uso di ragione, sette anni, salvo disposizione contraria). Le domande con «e» o «quale… e quale…» si dividono in due carte. *(F5b)*
- Termini in lingue antiche: forma corretta con accenti/vocali, mai inventata.
- Non includere i punti del callout «Da verificare» della nota (in qualunque lingua: `lingua.py tutte da_verificare`): una carta su un punto dubbio insegna un errore.
- Il mazzo **Anki** (`.apkg`) è solo per il vocabolario delle lingue e lo prepara S5 (Regole comuni n. 14); le carte di contenuto restano in questo formato.

## Schemi
- File: `<M>/Schemi/<CÓDIGO> - <tema> - <data>.md`: schema gerarchico (titoli e punti), tabelle per confronti, al massimo una pagina per tema, con le fonti.

## Domande d'esame
- File: `<M>/Quiz/<CÓDIGO> - <tema> - <data>.md`.
- **Scritto**: domande aperte e a risposta breve; **orale**: domande come le farebbe il docente, con una «traccia di risposta» (punti che non devono mancare) in un callout `> [!tip]- Traccia di risposta` chiuso.
- Quiz con soluzioni: le soluzioni in un file a parte `… - soluzioni.md`, collegato dal quiz.

Rispondi con: `{"file": [], "flashcard": n, "domande": n, "fonti": [], "fonti_non_trovate": [], "da_chiedere": [], "problemi": []}`.
