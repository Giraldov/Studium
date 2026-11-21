#!/usr/bin/env bash
# Controlla l'ambiente di «Ariel» e «Sofia» (plugin Studium). Uso:
#   bash "<plugin>/scripts/verifica_ambiente.sh" [--solo-verifica] [--rapida]
# --solo-verifica (l'unico modo in cui lo usano gli agenti): non scarica, non copia e non installa nulla.
# --rapida: salta le prove lente (token di Notion in rete, conversione di prova).
# Senza --solo-verifica scarica in scripts/tessdata le lingue OCR mancanti: lo lancia solo l'utente, a mano.
# Ogni riga: «✔ cosa», «✘ cosa → rimedio» (manca: blocca) oppure «○ cosa → rimedio» (facoltativo).
SOLO_VERIFICA=0; RAPIDA=0
for a in "$@"; do case "$a" in --solo-verifica) SOLO_VERIFICA=1;; --rapida) RAPIDA=1;; esac; done
. "$(dirname "${BASH_SOURCE[0]}")/env.sh"
manca=(); facoltativi=()
ok(){ printf '  ✔ %s\n' "$1"; }
ko(){ printf '  ✘ %s  → %s\n' "$1" "$2"; manca+=("$1"); }
op(){ printf '  ○ %s  → %s\n' "$1" "$2"; facoltativi+=("$1"); }

echo "== Vault =="
if [ -z "$V" ]; then ko "vault" "apri la sessione dentro il vault (dove c'è «3 - Estructura/Parametri.md»)"; echo; echo "MANCANO ${#manca[@]}: ${manca[*]}"; exit 1; fi
ok "vault: $V"
for d in "0 - Inbox" "1 - Raw Notes/Materias" "2 - Indexes" "3 - Estructura" "3 - Estructura/Templates" "4 - Studio"; do
  [ -d "$V/$d" ] && ok "cartella «$d»" || ko "cartella «$d»" "creala nel vault (struttura in README.md del plugin)"
done
for f in "3 - Estructura/Templates/Nota Académica.md" "3 - Estructura/Templates/Nota Lingua.md" "3 - Estructura/Templates/Nodo Materia.md" "3 - Estructura/Glossario trascrizioni.md" "3 - Estructura/Sesiones.base"; do
  [ -f "$V/$f" ] && ok "«$f»" || ko "«$f»" "copialo da modelli/ del plugin"
done
if [ -n "$(find "$V/3 - Estructura" -maxdepth 2 -name 'Studio.base' -print -quit 2>/dev/null)" ]; then ok "«Studio.base» (in 3 - Estructura)"; else ko "«Studio.base»" "copialo da modelli/ del plugin in «3 - Estructura»"; fi
nodi=0; senza=()
for m in "$V/1 - Raw Notes/Materias"/*/; do
  [ -d "$m" ] || continue
  if ls "$m"🎲\ Nodo\ -\ *.md >/dev/null 2>&1; then nodi=$((nodi+1)); else senza+=("$(basename "$m")"); fi
done
[ ${#senza[@]} -eq 0 ] && ok "Nodo in ogni materia ($nodi)" || op "materie senza Nodo: ${senza[*]}" "lo crea Ariel (A5) alla prima lezione"

echo "== Parametri.md =="
for n in UTENTE CALENDARIO_NOME CALENDARIO_ID INIZIO_SEMESTRE NOTION_DS NOTION_DA_ELIMINARE; do
  v="$(eval "printf '%s' \"\${$n}\"")"
  case "$v" in ""|AAAA-MM-GG) ko "$n" "compila la riga in «3 - Estructura/Parametri.md»";; *) ok "$n";; esac
done
[ -d "$LAVORO" ] && ok "cartella di lavoro: $LAVORO" || ko "cartella di lavoro $LAVORO" "creala (mkdir) o correggi LAVORO in Parametri.md"
case "$LAVORO/" in "$V"/*) ko "cartella di lavoro dentro il vault" "LAVORO deve stare fuori dal vault";; esac
[ -f "$B/metadata.db" ] && ok "Biblioteca (Calibre): $B" || op "Biblioteca: $B senza metadata.db" "facoltativa: correggi BIBLIOTECA in Parametri.md"

echo "== Strumenti =="
$PY -c "" 2>/dev/null && ok "python ($PY: $($PY -c 'import sys;print(sys.version.split()[0])'))" || ko python "winget install Python.Python.3.12"
for m in markitdown pdfplumber pypdf docx pptx; do
  $PY -B -c "import $m" 2>/dev/null && ok "python: $m" || ko "python: $m" "$PY -m pip install --user \"markitdown[docx,pptx,xlsx]\" pdfplumber pypdf python-docx python-pptx"
done
chk(){ command -v "$1" >/dev/null 2>&1 && ok "$1" || ko "$1" "$2"; }
chf(){ command -v "$1" >/dev/null 2>&1 && ok "$1" || op "$1" "$2"; }
chk ffmpeg    "winget install Gyan.FFmpeg"
chk ffprobe   "winget install Gyan.FFmpeg"
chk curl      "incluso in Git for Windows"
chk pdftotext "winget install oschwartz10612.Poppler (poi riaprire il terminale)"
chk pdftoppm  "winget install oschwartz10612.Poppler"
chk pdfinfo   "winget install oschwartz10612.Poppler"
chk tesseract "winget install UB-Mannheim.TesseractOCR"
chf qpdf      "facoltativo (PDF protetti): winget install QPDF.QPDF"
chf pandoc    "facoltativo (.epub): winget install JohnMacFarlane.Pandoc"
if command -v soffice >/dev/null 2>&1 || command -v libreoffice >/dev/null 2>&1; then ok "libreoffice"; else op "libreoffice" "facoltativo (.doc/.ppt vecchi): winget install TheDocumentFoundation.LibreOffice"; fi

echo "== Lingue OCR ($TD) =="
if command -v tesseract >/dev/null 2>&1; then
  if [ "$SOLO_VERIFICA" -eq 0 ]; then
    mkdir -p "$TD"
    for base in /usr/share/tesseract-ocr/*/tessdata "/c/Program Files/Tesseract-OCR/tessdata"; do
      for l in eng osd; do [ -f "$base/$l.traineddata" ] && [ ! -f "$TD/$l.traineddata" ] && cp "$base/$l.traineddata" "$TD/"; done
    done
    for l in ita lat grc ell heb spa; do
      [ -s "$TD/$l.traineddata" ] || curl -sSfL -o "$TD/$l.traineddata" "https://github.com/tesseract-ocr/tessdata_fast/raw/main/$l.traineddata" || rm -f "$TD/$l.traineddata"
    done
  fi
  langs=" $(tesseract --list-langs 2>/dev/null | tail -n +2 | tr -d '\r' | tr '\n' ' ')"
  for l in ita lat grc ell heb spa eng; do
    case "$langs" in *" $l "*) ok "OCR: $l";; *) ko "OCR: $l" "bash \"$M/verifica_ambiente.sh\" (senza --solo-verifica, lo lancia l'utente) scarica le lingue in $TD";; esac
  done
fi

echo "== Notion per API (audio e file grandi) =="
if $PY -B -c "import sys;sys.path.insert(0,sys.argv[1]);import credenziali as c;sys.exit(0 if c.esiste(c.NOME_NOTION) else 1)" "$MW" 2>/dev/null; then
  ok "credenziale «$CREDENZIALE_NOTION» nel Gestore credenziali (non letta)"
  if [ "$RAPIDA" -eq 0 ]; then
    r="$($PY -B -c "import sys;sys.path.insert(0,sys.argv[1]);import credenziali as c;s,d=c.prova_notion();print(s, d or '')" "$MW" 2>/dev/null)"
    case "$r" in ok*) ok "token valido (integrazione: ${r#ok })";; rifiutato*) ko "token rifiutato da Notion (${r#rifiutato })" "rigenera il token dell'integrazione e salvalo di nuovo (README.md § Notion per API)";; *) ko "token non verificato ($r)" "controlla la rete e riprova";; esac
  fi
else
  ko "credenziale «$CREDENZIALE_NOTION»" "salvala nel Gestore credenziali di Windows (README.md § Notion per API); il token non si scrive mai in un file"
fi

if [ "$RAPIDA" -eq 0 ]; then
  echo "== Conversione di prova (MarkItDown) =="
  if [ -f "$MODELLI/prova/Recursos/Prova Studium.pdf" ]; then
    t="$($PY -B -c "import sys;from markitdown import MarkItDown;print(MarkItDown().convert(sys.argv[1]).text_content)" "$(cygpath -m "$MODELLI/prova/Recursos/Prova Studium.pdf" 2>/dev/null || echo "$MODELLI/prova/Recursos/Prova Studium.pdf")" 2>/dev/null)"
    case "$t" in *"Prova Studium"*) ok "PDF → Markdown";; *) ko "PDF → Markdown" "MarkItDown non ha letto il PDF di prova: reinstalla markitdown[pdf]";; esac
  else
    op "PDF di prova assente" "manca modelli/prova/Recursos/Prova Studium.pdf nel plugin"
  fi
fi
echo
if [ ${#manca[@]} -eq 0 ]; then echo "TUTTO PRONTO (facoltativi assenti: ${#facoltativi[@]})"; else echo "MANCANO ${#manca[@]}: ${manca[*]}"; fi
[ ${#manca[@]} -eq 0 ]
