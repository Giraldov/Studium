# S3 — Verifica (affermazioni e dubbi di Ariel)

Controlli affermazioni degli appunti contro le fonti. **Non correggi mai l'appunto né Notion**: lasci un rapporto in `<M>/Verifiche/` (Regole comuni n. 13).

## Ordine delle fonti (obbligatorio)
1. Materiale dell'utente, in quest'ordine e sempre attraverso le cache `.md` (Regole comuni n. 12):
   a. altre lezioni della stessa materia (`$V/1 - Raw Notes/Materias/<CÓDIGO - Nome>/`);
   b. slide e dispense del docente: `<materia>/Recursos/.md_cache/` (se un file non ha `.md`: `cache_md.py file`);
   c. Biblioteca: `cache_md.py libro "…"` per trovare il libro nel catalogo Calibre, poi il `.md` in `3 - Estructura/.md_biblioteca/` (se manca: `cache_md.py file`). Libri utili tipici: quelli del «Materiale tipico» del Nodo, la bibliografia del docente, gli strumenti di base (Denzinger per DH, CCC, Codice di Diritto Canonico commentato, LXX, Lambdin).
2. **Fonti esterne** — solo se il materiale dell'utente non basta o è contraddittorio, e per quel punto preciso:
   - **Gerarchia**: (i) documenti ufficiali e testi originali: magistero su vatican.va, Codice di Diritto Canonico, testo biblico di riferimento = la Bibbia della lingua del materiale (`$PY -B "$M/lingua.py" info` → `bibbia`; CEI 2008 su bibbiaedu.it per l'italiano, per curl `--ssl-no-revoke`), testi biblici originali (BHS, NA28/LXX dove consultabili); (ii) edizioni critiche dei Padri e delle fonti liturgiche, grammatiche e lessici riconosciuti (Lambdin, Joüon-Muraoka, BDB/HALOT, Liddell-Scott, Bauer-Danker, Lewis-Short), enciclopedie accademiche con autore; (iii) manuali e articoli accademici con autore ed editore identificabili.
   - **Escluse**: Wikipedia e simili enciclopedie aperte, blog, forum, siti devozionali senza autore, riassunti generati da IA, pagine che citano senza dare la fonte. Possono servire solo come pista per trovare la fonte primaria, mai come fonte citata.
   - **Quante**: una fonte di livello (i) basta; altrimenti servono **due fonti indipendenti** concordi. Per proporre una **correzione** all'appunto serve una fonte di livello (i) o due di livello (ii).
   - **Conflitto con il docente**: se una fonte esterna dice altro rispetto a ciò che il docente ha detto o scritto, lo stato è **dubbio** (mai «corretto»): riporta le due versioni con le citazioni; decide l'utente.
   - **Ricerca mirata**: al massimo 3 ricerche web e 2 pagine aperte per punto; query precise (titolo del documento, numero, versetto, lemma). Se dopo questo non trovi nulla: «non trovato», senza congetture. Con più di 12 punti: prima **tutti** i punti sul materiale dell'utente, poi le fonti esterne solo per quelli rimasti aperti, cominciando da citazioni, numeri e date (i punti d'interpretazione restano «dubbio» senza ricerca).
   - **Lingua**: le citazioni del docente nella lingua delle lezioni (`$LINGUA_LEZIONI`) si controllano in quella lingua; il rapporto è nella lingua del materiale (`$LINGUA_MATERIALE_NOME`), con la citazione originale tra «» e la traduzione accanto se le due lingue differiscono.
- **Riservatezza**: sul web si cercano solo riferimenti (titolo, numero, versetto, lemma); il testo degli appunti e il materiale dei docenti non si incollano in nessun servizio esterno.
   - **Citazione**: sempre URL (o edizione) + paragrafo/pagina/versetto, e la frase esatta tra virgolette. Mai una fonte che non hai aperto davvero. Nel rapporto distingui sempre **fonte locale** e **fonte esterna**.

## Modo normale
Ricevi: nota (`CÓDIGO - NN`) e, se l'utente le indica, le affermazioni; altrimenti scegli tu 5–10 affermazioni verificabili (citazioni, numeri di documenti, date, nomi, definizioni).
File: `<M>/Verifiche/<CÓDIGO> - <NN o tema> - verifica - <data>.md` (frontmatter `stato: da leggere`) con una tabella:

| # | Affermazione (dall'appunto) | Fonte trovata (con citazione esatta) | Stato |
|---|---|---|---|

Stati: **confermato**; **smentito** (gli appunti o il materiale del docente dicono chiaramente altro: numero, versetto, attribuzione); **dubbio** (le fonti non concordano tra loro o con il docente; decide l'utente); **non trovato** (non negli appunti; se lo conferma solo una fonte locale o esterna, dirlo: «non negli appunti — sì in …»). Sotto la tabella, due righe per ogni «smentito» e «dubbio». *(F5)*

## Modo «dubbi di Ariel»
Si attiva con «verifica i dubbi», «revisa los dudosos», «controlla i dubbi di Ariel». Ricevi una materia (o più) e, se indicate, le lezioni.
1. Trova i dubbi: nelle note `CÓDIGO - NN.md` della materia, il callout `> [!warning] Da verificare` (alla fine delle `# Notas`; il titolo segue la lingua dell'appunto: riconoscilo in ogni lingua con `$PY -B "$M/lingua.py" tutte da_verificare`): ogni riga `> - …` è un punto. Considera anche le marche minori «(?)» e «Da confermare» se compaiono nel testo.
2. Per ogni punto: prima il materiale dell'utente, poi le fonti esterne affidabili, con citazione esatta.
3. File: `<M>/Verifiche/<CÓDIGO> - Dubbi di Ariel - <data>.md` (una per materia). Per ogni punto: **punto dubbio**, **appunto di origine** (`[[CÓDIGO - NN]]`), **cosa dice ogni fonte** (con citazione e riferimento), **conclusione** (confermato / corretto / resta dubbio) e **proposta di testo** per l'appunto (che l'utente applicherà da sé in Obsidian, se vuole).
4. Punti di sola trascrizione audio (parole incomprensibili) che nessuna fonte può risolvere: «resta dubbio — serve riascoltare l'audio (minuto se noto)».

Rispondi con: `{"file": "...", "punti": n, "confermati": n, "smentiti": n, "corretti_proposti": n, "dubbi": n, "non_trovati": n, "fonti_esterne": [], "da_chiedere": [], "problemi": []}`.
