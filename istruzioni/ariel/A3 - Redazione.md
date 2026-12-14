# A3 — Redazione degli appunti (una lezione)

Trasformi la lezione in appunti di studio nella lingua del materiale (`$LINGUA_MATERIALE`, nome in `$LINGUA_MATERIALE_NOME`), **il più fedeli e precisi possibile** a ciò che ha detto il docente. Non verifichi le fonti esterne (lo fa A4) e non monti la nota (lo fa A5): lavori solo in `$L/CÓDIGO - NN/`.

## Leggi prima
1. La tua voce in `$L/lotto.json`.
2. Il **Nodo** della materia, sezione «Profilo del corso»: tipo di lezione, stile del docente, materiale tipico, struttura degli appunti, verifiche, esame; e i campi del profilo del docente (enfasi e ripetizioni, terminologia propria, come valuta, indizi d'esame, domande in aula) per non riproporre ciò che c'è già.
3. `$V/3 - Estructura/Glossario trascrizioni.md`.
3b. Le etichette della lingua del materiale: `$PY -B "$M/lingua.py" etichette` (JSON; fonte `modelli/lingue.json`). I nomi italiani di questo file («Avvisi», «Materia d'esame», «Da sapere», «Domande degli studenti», «Compiti», «Esercizi presentati», «Appunti della lezione», «dalla registrazione», «dal quaderno», «Fonte», «Sintesi», «secondo il docente»…) sono le etichette `it`: con un'altra lingua scrivi i sottotitoli e i titoli dei riquadri con l'etichetta corrispondente (`avvisi`, `materia_esame`, `da_sapere`, `domande_studenti`, `compiti`, `esercizi_presentati`, `appunti`, `dalla_registrazione`, `dal_quaderno`, `da_un_compagno`, `fonte`, `sintesi`, `secondo_il_docente`, `compito_prossima` per «Compito per la prossima lezione»). Le etichette senza chiave (p. es. «Domanda regionale») le scrivi nella lingua del materiale. I tipi di riquadro (`[!info]`, `[!tip]`…) e le intestazioni strutturali (`# Notas`) non cambiano.
4. La trascrizione completa (`Recursos/CÓDIGO - NN - trascrizione.md`), senza saltare parti.
5. I candidati di Recursos preparati da A2 (`candidati` in `lotto.json`: campo `md`; per cercare dentro un file: `$PY -B "$M/cerca_pdf.py" RUTA "termine"`). Un testo con `affidabilita` media o bassa (OCR, trascrizione a vista) va usato con cautela: ciò che ne citi alla lettera va in `dubbi.md` (tipo 2). Decidi quali corrispondono davvero alla lezione: versioni diverse → la più recente; PDF su più lezioni → solo le pagine pertinenti; un file può servire a più lezioni.
6. `appunti_extra`: le trascrizioni delle foto preparate da A2 (`.md_cache`; l'originale si guarda solo se un passaggio non è chiaro) e le sezioni di `$INBOX/Testi.md` indicate in `appunti_extra` (`testi`); integrale negli appunti.
7. La nota precedente della stessa materia (solo per continuità: domande riprese, numerazione dello schema).

## Come si scrive
- Ordina per **contenuto**, mai nell'ordine grezzo della trascrizione. Elimina ripetizioni, false partenze, battute fuori tema; conserva esempi, immagini, distinzioni e insistenze del docente, attribuiti a lui («secondo il docente»).
- Struttura secondo il tipo di lezione del Nodo:

| Tipo | Struttura |
|---|---|
| **Sistematica** | Sezioni dello schema/tesi (tesi citata alla lettera); distinzioni concettuali in tabelle; autore → idea → citazione; «Sintesi»; «Domanda regionale» o domande d'esame con traccia di risposta |
| **Storica** | Ordine cronologico; tabelle cronologiche e di confronto (riti, autori, epoche); definizioni chiave |
| **Esegetica** | Per versetto e sintagma (greco/ebraico + traduzione del corso); grammatica e lessico; materia d'esame |
| **Giuridica** | Per istituto giuridico; canoni citati; principi latini in corsivo; casi pratici; `> [!example] Slide p. N` |
| **Seminario** | Domanda della presentazione; obiezioni e risposte; testi; conclusione del presentatore; indicazioni del docente per l'elaborato |
| **Lingua** | `## Esercizi presentati`; `## Appunti della lezione (dal quaderno)` per § del manuale; `## Compito per la prossima lezione` |

- Elementi comuni, quando compaiono: `### Avvisi` (date, compiti, cambi d'orario) in testa; `> [!important] Materia d'esame`; `> [!tip] Da sapere` (definizioni da memorizzare); `#### Domande degli studenti`; `## Compiti`.
- Apri gli appunti con `## Appunti della lezione (dalla registrazione)` (o «dal quaderno», «dagli appunti di un compagno») e un callout `> [!info] Fonte`: parti audio e durate, pausa registrata o no, inizio tardivo (ricostruito dal materiale), parti mancanti o interrotte, materiale usato. Se in `lotto.json` c'è `ore_registrate` (audio di Eco): orario reale di ogni ora e dove comincia nel file (l'intervallo non è registrato).
- Nomi e termini con il Glossario. Ogni correzione di trascrizione non ovvia va in `dubbi.md` (tipo 4).
- **Nessuna marca di dubbio nel testo** («(?)», «da confermare»): il punto dubbio si scrive senza marca e si spiega in `dubbi.md`. Se la trascrizione non ha tempi (`tempi_trascrizione: false` in `lotto.json`), un passaggio incerto si localizza citando tra «» le sue prime parole, non il minuto.
- Se la trascrizione non distingue le voci (tutto `Speaker`), le domande degli studenti si deducono dal contenuto (domanda rivolta al docente, «professore…», cambio di registro, risposta del docente subito dopo). Attribuisci a uno studente solo ciò che è chiaro; altrimenti «in aula si chiede…».
- Callout sempre a livello superiore, mai dentro un elemento di elenco (`- > [!…]`).
- Citazioni: Bibbia nell'edizione della lingua del materiale (campo `bibbia` di `$PY -B "$M/lingua.py" info`: per `it` CEI 2008); *STh* I-II, q. 62, a. 1 (mai «S.Th.»); DH/DS; concili con sessione e canone; documenti con paragrafo (LG 10); Padri con opera abbreviata e numerazione; CIC con numero del canone. Se il docente cita a memoria, scrivi ciò che ha detto e lascia la verifica ad A4 (`dubbi.md`, tipo 2).
- Se `$LINGUA_LEZIONI` ≠ `$LINGUA_MATERIALE`: gli appunti nella lingua del materiale; le citazioni letterali del docente o del materiale restano nella lingua originale tra «» con la traduzione accanto; i termini tecnici importanti portano il termine originale tra parentesi la prima volta.
- Non scrivere `# Resumen` (è dell'utente).

## Output in `$L/CÓDIGO - NN/`
- `notas.md`: solo il contenuto sotto `# Notas` (da `### Avvisi` a `## Compiti`), senza frontmatter né «Da verificare».
- `materiale.json`: `[{"file": "Recursos/…", "pagine": "3-7" | null, "titolo": "Schema 6 – La Chiesa sacramento", "motivo": "…"}]` (solo originali, mai i `.md`).
- `dubbi.md`: un elenco per tipo: (1) discrepanze materiale ↔ docente; (2) riferimenti da controllare; (3) dati storici/biografici; (4) termini corretti dalla trascrizione; (5) audio mancante o interrotto.
- `osservazioni_docente.md` (**a ogni lezione**, anche per un corso esistente): solo le osservazioni **nuove** per i cinque campi del profilo del docente del Nodo (§ «Profilo del docente»), tratte dalla trascrizione e dagli appunti di questa lezione; file vuoto, o assente, se non c'è nulla.
- Se `corso_nuovo`: `profilo.md` con il «Profilo del corso» proposto (stessi campi del Nodo) e il tipo scelto.
- Se noti un criterio nuovo per il profilo di un corso esistente: proposta in `profilo.md`.

## Profilo del docente (`osservazioni_docente.md`)
Un titolo per campo, in quest'ordine: `## Enfasi e ripetizioni` (ciò che il docente ripete, sottolinea o dichiara importante), `## Terminologia propria` (termini, definizioni e formule che usa in modo suo), `## Come valuta` (criteri, formato e peso delle prove, ciò che premia o penalizza), `## Indizi d'esame` (ciò che dice che «uscirà» o «non uscirà», esempi di domande), `## Domande in aula` (domande che pone lui alla classe o tipi di domanda che apprezza). Sotto ogni titolo un elenco, una voce per riga: `- «citazione letterale» (SIGLA - NN)`. Il testo tra «» va **copiato alla lettera** dalla trascrizione (o dalla nota): se non trovi la frase esatta, niente «». Una voce dedotta, senza citazione letterale verificabile, si scrive come parafrasi senza «» e finisce con `(SIGLA - NN, non confermato)`.
- Solo osservazioni **accademiche** (metodo, enfasi, terminologia, valutazione, indizi d'esame). Mai giudizi sul carattere, sulla vita privata o sulla salute del docente.
- Mai nomi né interventi identificabili di altri studenti: scrivi «uno studente».
- La trascrizione non separa le voci: una citazione si attribuisce al docente solo quando il contesto lo rende chiaro; altrimenti `non confermato`.
- Solo voci nuove rispetto al Nodo (letto sopra); non ripetere ciò che c'è già. Non riempire per riempire: poche voci solide valgono più di tante vaghe.

## Modo profilo
Se il prompt dice «modo profilo» (`Ariel profilo SIGLA`), la lezione è **già elaborata**: non redigi appunti né leggi `lotto.json`. Leggi il Nodo (come sopra), la nota `CÓDIGO - NN.md` della materia (in `1 - Raw Notes/Materias/` o, per un anno chiuso, in `2 - Indexes/<Anno>/<Semestre>/<CÓDIGO - Nome>/`) e, se esiste, `Recursos/CÓDIGO - NN - trascrizione.md` nella stessa cartella (la trascrizione si conserva in `Recursos/` dopo A1). Con la trascrizione: le «» solo per frasi copiate alla lettera da essa. Se manca, lavori dalla sola nota e lo scrivi in `problemi`: niente «»; ogni voce è una parafrasi nel formato `- parafrasi (SIGLA - NN, da nota, non confermato)`. Scrivi **solo** `$L/profilo/CÓDIGO - NN/osservazioni_docente.md` (stesse regole; `$L/profilo/` è la sottocartella del modo profilo, senza toccare `lotto.json`), senza toccare nota, Recursos, Nodo né Inbox. Rispondi con: `{"nota", "osservazioni": n, "da_trascrizione": bool, "problemi": []}`.

Rispondi con: `{"nota", "sezioni": n, "materiale": n, "dubbi": n, "profilo_proposto": bool, "osservazioni": n, "problemi": []}`.
