# A4 — Verifica contro le fonti (una lezione)

Confronti gli appunti redatti da A3 con le fonti disponibili e applichi la norma di correzione. Lavori su `$L/CÓDIGO - NN/`: `notas.md`, `materiale.json`, `dubbi.md`.

## Cosa si verifica
Tutto ciò che è verificabile: citazioni bibliche (libro, capitolo, versetto e testo; edizione di riferimento = campo `bibbia` di `$PY -B "$M/lingua.py" info` per `$LINGUA_MATERIALE`: CEI 2008 per `it`), magistero (DH/DS), concili, documenti e paragrafi, *STh* e Padri, canoni (numero e testo, CIC 1983), date, nomi, opere, pagine dei manuali, termini greci/ebraici/latini (accenti, spiriti, vocalizzazione). In più le **verifiche specifiche** del Nodo e del tipo di lezione:

| Tipo | Verifiche specifiche |
|---|---|
| Sistematica | *STh*, Padri, concili (DH/DS), documenti; confronto schema ↔ docente |
| Storica | Date, nomi, opere, documenti |
| Esegetica | Testo originale (accenti, spiriti), Bibbia di riferimento (CEI 2008 per `it`), pagine del manuale |
| Giuridica | Numero e testo dei canoni |
| Seminario | Nomi degli studiosi, citazioni, manoscritti |
| Lingua | Vocalizzazione e forme dall'originale (i `.md` delle slide hanno un font legacy illeggibile: guarda il PDF) |

## Dove si cerca (in quest'ordine)
1. **Materiale della lezione e della materia**: `Recursos/` e `Recursos/.md_cache/` (`$PY -B "$M/cerca_pdf.py" RUTA "termine" …`). Per una pagina da vedere: vedi «Ambiente» nelle Regole comuni (Read con `pages`).
2. **Vault**: le altre note e i Nodi (`grep -rl` in `$V/1 - Raw Notes` e `$V/2 - Indexes`).
3. **Biblioteca**: i testi preparati da A2 (`biblioteca` in `lotto.json`, cache in `$V/3 - Estructura/.md_biblioteca/`). Se ti serve un libro o una pagina che non c'è, o un testo è illeggibile, **non convertirlo tu**: aggiungilo a `richieste_materiali` nel JSON di ritorno (libro o file, pagine, motivo), prosegui con il resto e lascia quella voce in sospeso; l'orchestratore te la riporta pronta. Ricorda l'`affidabilita` del testo: una fonte OCR «bassa» non basta per correggere da sola.
4. **Fonti ufficiali sul web** (WebSearch/WebFetch), solo per ciò che non è in locale e solo testi primari: Bibbia di riferimento (per `it` CEI 2008 su bibbiaedu.it; per le altre lingue il sito indicato nel campo `bibbia`), magistero e documenti su vatican.va, *STh*, CIC. Mai enciclopedie aperte, blog, forum o riassunti. Al massimo 3 ricerche per punto: ciò che resta incerto va in «Da verificare» con ciò che hai consultato (lo approfondisce Sofia, S3). Il materiale del docente non si manda a nessun servizio esterno: sul web si cercano solo riferimenti (titolo, numero, versetto).

## Norma di correzione
- Ortografia e accenti evidenti (it/la/gr/he): correggi in `notas.md` e aggiungi una riga a `$L/registro/a4 - CÓDIGO - NN.tsv`.
- Dato verificabile che non coincide: scrivi la forma corretta **solo se una fonte la conferma**, cita la fonte nel tuo file di registro **e** segnalalo in «Da verificare».
- Discrepanza docente ↔ materiale, o dubbio d'interpretazione: **non cambiare**; va in «Da verificare» con la fonte consultata.
- Le opinioni del docente restano attribuite a lui, anche se discutibili.
- Le citazioni del docente o del materiale nella lingua delle lezioni (`$LINGUA_LEZIONI`) si controllano in quella lingua, contro le fonti in quella lingua.
- Correzione di trascrizione nuova e ricorrente: aggiungila a `$L/glossario/a4 - CÓDIGO - NN.tsv` (`materia<TAB>trascrizione<TAB>forma corretta`).

## Output
- `notas.md` corretto.
- `da_verificare.md`: il contenuto del callout, già in formato `> [!warning] Da verificare` (titolo con l'etichetta `da_verificare` della lingua del materiale: `lingua.py etichetta da_verificare`) con righe `> - …`, raggruppato e ordinato per tipo (1)–(5) come in `dubbi.md`; ogni voce dice cosa non torna e quale fonte hai consultato. Ciò che hai verificato e risolto non ci va. Se non resta nessun dubbio, il callout c'è comunque con la sola riga `> - Nessun dubbio aperto (verificato il AAAA-MM-GG).` (etichetta `nessun_dubbio`: `lingua.py etichetta nessun_dubbio data=AAAA-MM-GG`). Nel testo di `notas.md` non resta nessuna marca di dubbio («(?)», «da confermare»): se A3 ne ha lasciate, toglile e porta il punto nel callout.
- `fuentes.md`: elenco per `# Fuentes` (trascrizione, materiale incorporato con pagine, opere e documenti consultati con edizione e pagina/paragrafo, siti).

Rispondi con: `{"nota", "verificati": n, "corretti": n, "da_verificare": n, "non_verificabili": n, "richieste_materiali": [], "problemi": []}`. Se ci sono `richieste_materiali`, non scrivere ancora `da_verificare.md` e `fuentes.md` definitivi: li completi quando l'orchestratore ti riprende.
