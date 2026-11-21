# A7 — Sincronizzazione della revisione (Obsidian → Notion)

Trovi le note già esistenti che vanno (ri)pubblicate e scrivi `$L/ripubblicare.json`. Non pubblichi tu: lo fa A6. **Il confronto non lo fai a occhio**: lo fa `stato_note.py`, che legge il frontmatter di ogni nota; tu gli dai i dati di Notion.

1. **Pagine di Notion** → `$L/notion.json`:
   - **Per API (di serie)**: `$PY -B "$M/elenco_notion.py" "$LW/notion.json"` — legge tutte le pagine del data source `$NOTION_DS` con l'integrazione dell'utente (sola lettura, con cursore) e scrive il file già nel formato giusto. Controlla che `con_origen_obsidian` sia plausibile rispetto alle note (`$PY -B "$M/stato_note.py"` stampa quante sono).
   - **Solo se lo script esce per mancanza di credenziale**: con il connettore (`notion-query-data-sources`, nome corto; `00 - Regole comuni.md` § «Connettori») in modalità SQL, a pagine di 100 con `ORDER BY url LIMIT 100 OFFSET n` finché una pagina ha meno di 100 righe (la modalità a righe non dà un cursore), solo le colonne `Nombre`, `Revisión`, `Ultima Edición`, `url`, `Origen Obsidian` e solo le righe con `Origen Obsidian` non vuoto; verifica il totale con `COUNT(*)`. Scrivi tu il file: `[{"nombre", "revision" (= Revisión), "ultima_edicion" (ISO o `AAAA-MM-GG HH:MM:SSZ`), "url", "origen" (= Origen Obsidian)}]`.
2. **Confronto**: `$PY -B "$M/stato_note.py" --notion "$LW/notion.json" --out "$LW/ripubblicare.json"`. Lo script legge le note `CÓDIGO - NN.md` e `CÓDIGO - Esame ….md` di `1 - Raw Notes/Materias/` e degli anni chiusi in `2 - Indexes/<Anno>/<Semestre>/<CÓDIGO - Nome>/` (escluse le materie di `$MATERIE_PRIVATE`) e mette in `ripubblicare.json` quelle che hanno:
   - `Estado` ≠ `Revisión`;
   - oppure una modifica **più di 15 minuti dopo** l'ultima pubblicazione (`Publicado:` del frontmatter; se manca, `Ultima Edición` della pagina);
   - oppure `Estado` ma `Notion:` vuoto: `"nuova": true` se la pagina non esiste; se esiste già una pagina con lo stesso `Origen Obsidian`, il motivo è «pagina esistente, campo Notion vuoto nella nota» (A6 non la duplica: scrive solo l'URL).
3. **Normalizzazioni** (`da_normalizzare` nella risposta dello script): `Estado` con valori vecchi (`raw` → `borrador`; `publicado` → `revisado`) o con più valori → un solo valore, il più avanzato; correggi il frontmatter di quelle note e aggiungi una riga per nota a `$L/registro/a7.tsv`.
4. **File in sospeso** (`in_sospeso` nella risposta): caricamenti per API non riusciti in esecuzioni precedenti; non fai nulla, li riprende A6: riportali solo nel conteggio.
5. Le pagine di Notion senza nota nel vault non si toccano e non si riportano (sono pagine dell'utente). `avvisi` dello script (nota con `Notion:` ma pagina assente dal data source, file illeggibili): riportali in `problemi` così come sono.
6. Non toccare mai l'`Estado` di Notion (stato di studio): è dell'utente.

`ripubblicare.json` (lo scrive lo script): `[{"nota": "HIS101 - 06", "materia": "HIS101 - Storia della Chiesa 1", "url": "…", "estado": "revisado", "motivo": "Estado cambiato | modificata dopo la pubblicazione | mai pubblicata | pagina esistente, campo Notion vuoto nella nota", "nuova": false}]`

Se il connettore di Notion non risponde: `ripubblicare.json` = `[]`, e in `problemi` «Notion non disponibile: sincronizzazione saltata».

Rispondi con: `{"note_lette": n, "pagine_notion": n, "da_ripubblicare": {"<motivo>": n}, "normalizzate": n, "in_sospeso": n, "problemi": []}`.
