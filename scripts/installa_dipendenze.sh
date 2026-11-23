#!/usr/bin/env bash
# Dipendenze di Studium: elenca ciò che manca e, solo se glielo si chiede, lo installa nel modo del sistema.
#   bash installa_dipendenze.sh                      elenco (non cambia nulla)
#   bash installa_dipendenze.sh --installa           installa gli strumenti obbligatori che mancano
#   bash installa_dipendenze.sh --installa --facoltativi          anche qpdf, pandoc e LibreOffice
#   bash installa_dipendenze.sh --installa --accetta-licenze      Windows: winget senza domande (accetta le
#                                                    licenze dei pacchetti e della sorgente al posto dell'utente)
#   bash installa_dipendenze.sh --aggiorna           elenco di ciò che ha una versione nuova (non cambia nulla)
#   bash installa_dipendenze.sh --aggiorna --installa            aggiorna ciò che è già installato
# Windows: winget + pip dell'utente.  macOS: Homebrew + ambiente Python in ~/.studium/venv.
# Linux: mostra i comandi `sudo apt …` ma non li lancia (servono i permessi di amministratore).
# «configura Studium» lancia --installa solo dopo il sì esplicito dell'utente all'elenco.
# Righe di uscita: «MANCA nome → comando», «FACOLTATIVO nome → comando», «AGGIORNABILE nome → comando»,
# «OK nome», «INSTALLO …», «AGGIORNO …», «ERRORE …».
# Codice di uscita: 0 = niente da fare o tutto installato; 1 = qualcosa manca ancora; 3 = serve un passo dell'utente.
INSTALLA=0; FACOLTATIVI=0; LICENZE=0; AGGIORNA=0
for a in "$@"; do case "$a" in --installa) INSTALLA=1;; --facoltativi) FACOLTATIVI=1;; --accetta-licenze) LICENZE=1;; --aggiorna) AGGIORNA=1;; esac; done
_qui="$(cd "$(dirname "${BASH_SOURCE[0]//\\//}")" && pwd)"
. "$_qui/dipendenze.sh"

# Python che funziona davvero (su Windows `python3` può essere solo l'alias dello Store)
trova_python() {
  if [ -x "$STUDIUM_VENV/bin/python" ]; then echo "$STUDIUM_VENV/bin/python"; return; fi
  for p in python3 python; do "$p" -c "" >/dev/null 2>&1 && { echo "$p"; return; }; done
}
ha() { command -v "$1" >/dev/null 2>&1; }
ha_libreoffice() { ha soffice || ha libreoffice || [ -d "/Applications/LibreOffice.app" ] || [ -f "/c/Program Files/LibreOffice/program/soffice.exe" ]; }
ha_pacchetti() { local py; py="$(trova_python)"; [ -n "$py" ] && "$py" -B -c "import markitdown, pdfplumber, pypdf, docx, pptx" >/dev/null 2>&1; }

obbligatori=(); facoltativi=()
[ -n "$(trova_python)" ] || obbligatori+=(python)
ha ffmpeg && ha ffprobe || obbligatori+=(ffmpeg)
ha pdftotext && ha pdftoppm && ha pdfinfo || obbligatori+=(poppler)
ha tesseract || obbligatori+=(tesseract)
ha_pacchetti || obbligatori+=(pip)
ha qpdf || facoltativi+=(qpdf)
ha pandoc || facoltativi+=(pandoc)
ha_libreoffice || facoltativi+=(libreoffice)

echo "SISTEMA $SISTEMA (rilevato: $SISTEMA_RILEVATO)"
for s in "${obbligatori[@]}"; do echo "MANCA $s → $(studium_rimedio "$s")"; done
for s in "${facoltativi[@]}"; do echo "FACOLTATIVO $s → $(studium_rimedio "$s")"; done

# --aggiorna: versioni nuove di ciò che è già installato (ciò che manca resta compito di --installa).
# Pacchetti Python: `pip install --upgrade --dry-run` (dice che cosa cambierebbe, senza toccare nulla).
# Programmi: Windows `winget upgrade`; macOS `brew outdated`; Linux li aggiorna il sistema (`sudo apt upgrade`).
if [ "$AGGIORNA" -eq 1 ]; then
  [ ${#obbligatori[@]} -eq 0 ] || echo "NOTA manca ancora qualcosa di obbligatorio: prima «--installa»"
  py="$(trova_python)"; pip_opz=(); [ "$SISTEMA_RILEVATO" = windows ] && pip_opz=(--user)
  pip_pacchetti=("markitdown[docx,pptx,xlsx,pdf]" pdfplumber pypdf python-docx python-pptx)
  pip_nuovi=""
  if [ -n "$py" ] && ha_pacchetti; then
    pip_nuovi="$("$py" -m pip install --dry-run --upgrade "${pip_opz[@]}" "${pip_pacchetti[@]}" 2>/dev/null | sed -n 's/^Would install //p' | tr -d '\r')"
    [ -n "$pip_nuovi" ] && echo "AGGIORNABILE pip ($pip_nuovi) → $py -m pip install --upgrade ${pip_opz[*]} $STUDIUM_PIP_PACCHETTI"
  fi
  prog_nuovi=()
  case "$SISTEMA_RILEVATO" in
    windows)
      if ha winget; then
        elenco="$(winget upgrade --include-unknown --disable-interactivity 2>/dev/null | tr -d '\r')"
        for s in ffmpeg poppler tesseract qpdf pandoc libreoffice; do
          id="$(studium_rimedio "$s" | sed 's/.*--id //')"
          printf '%s\n' "$elenco" | grep -qF " $id " && { prog_nuovi+=("$s"); echo "AGGIORNABILE $s → winget upgrade -e --id $id"; }
        done
      fi ;;
    macos)
      if ha brew; then
        elenco="$(brew outdated --quiet 2>/dev/null)"
        for s in python ffmpeg poppler tesseract qpdf pandoc; do
          printf '%s\n' "$elenco" | grep -qx "$s" && { prog_nuovi+=("$s"); echo "AGGIORNABILE $s → brew upgrade $s"; }
        done
      fi ;;
    linux) echo "NOTA su Linux i programmi li aggiorna il sistema: sudo apt update && sudo apt upgrade" ;;
  esac
  if [ -z "$pip_nuovi" ] && [ ${#prog_nuovi[@]} -eq 0 ]; then echo "OK tutto aggiornato"; exit 0; fi
  [ "$INSTALLA" -eq 1 ] || exit 1
  falliti=0
  for s in "${prog_nuovi[@]}"; do
    if [ "$SISTEMA_RILEVATO" = windows ]; then
      id="$(studium_rimedio "$s" | sed 's/.*--id //')"
      opz=(--disable-interactivity); [ "$LICENZE" -eq 1 ] && opz+=(--accept-package-agreements --accept-source-agreements)
      echo "AGGIORNO $s: winget upgrade -e --id $id"
      winget upgrade -e --id "$id" "${opz[@]}" || { echo "ERRORE $s (winget è uscito con $?)"; falliti=$((falliti+1)); }
    else
      echo "AGGIORNO $s: brew upgrade $s"
      brew upgrade "$s" || { echo "ERRORE $s"; falliti=$((falliti+1)); }
    fi
  done
  if [ -n "$pip_nuovi" ]; then
    echo "AGGIORNO pacchetti Python: $pip_nuovi"
    "$py" -m pip install --upgrade "${pip_opz[@]}" "${pip_pacchetti[@]}" || { echo "ERRORE pip"; falliti=$((falliti+1)); }
  fi
  if [ "$falliti" -eq 0 ]; then echo "OK aggiornamento terminato: ripeti la verifica"; exit 0; fi
  echo "ERRORI nell'aggiornamento: $falliti"; exit 1
fi
if [ ${#obbligatori[@]} -eq 0 ] && { [ "$FACOLTATIVI" -eq 0 ] || [ ${#facoltativi[@]} -eq 0 ]; }; then
  echo "OK niente da installare"; exit 0
fi
[ "$INSTALLA" -eq 1 ] || exit 1

if [ "$SISTEMA" != "$SISTEMA_RILEVATO" ]; then
  echo "ERRORE il sistema scelto ($SISTEMA) non è quello di questo computer ($SISTEMA_RILEVATO): i comandi qui sopra vanno lanciati nell'altro sistema"; exit 3
fi
da_fare=("${obbligatori[@]}"); [ "$FACOLTATIVI" -eq 1 ] && da_fare+=("${facoltativi[@]}")

case "$SISTEMA" in
  windows)
    ha winget || { echo "ERRORE manca winget: installa «Instalador de aplicación» dal Microsoft Store e riprova"; exit 3; }
    opz=(--disable-interactivity); [ "$LICENZE" -eq 1 ] && opz+=(--accept-package-agreements --accept-source-agreements)
    ;;
  macos)
    ha brew || { echo "ERRORE manca Homebrew: installalo da https://brew.sh (lo fa l'utente, nel Terminale) e riprova"; exit 3; }
    ;;
  linux)
    echo "ERRORE su Linux i comandi «sudo apt …» qui sopra li lancia l'utente nel terminale; poi ripeti con --installa per i pacchetti Python"
    for s in "${da_fare[@]}"; do [ "$s" = pip ] || exit 3; done
    ;;
  *) echo "ERRORE sistema non riconosciuto: installa a mano gli strumenti elencati"; exit 3 ;;
esac

falliti=0; riaprire=0
for s in "${da_fare[@]}"; do
  [ "$s" = pip ] && continue
  cmd="$(studium_rimedio "$s")"
  echo "INSTALLO $s: $cmd"
  if [ "$SISTEMA" = windows ]; then
    # shellcheck disable=SC2086
    $cmd "${opz[@]}" || { echo "ERRORE $s (winget è uscito con $?)"; falliti=$((falliti+1)); }
    riaprire=1
  else
    # shellcheck disable=SC2086
    $cmd || { echo "ERRORE $s"; falliti=$((falliti+1)); }
  fi
done

# Pacchetti Python per ultimi (serve Python: su Windows, se è appena stato installato, solo dopo aver riaperto la sessione)
for s in "${da_fare[@]}"; do
  [ "$s" = pip ] || continue
  if [ "$SISTEMA" = windows ]; then
    py="$(trova_python)"
    if [ -z "$py" ]; then echo "ERRORE pip: Python è appena stato installato; chiudi e riapri la sessione e ripeti «configura Studium»"; falliti=$((falliti+1)); continue; fi
    echo "INSTALLO pacchetti Python (pip dell'utente)"
    "$py" -m pip install --user "markitdown[docx,pptx,xlsx,pdf]" pdfplumber pypdf python-docx python-pptx || { echo "ERRORE pip"; falliti=$((falliti+1)); }
  else
    base=""; for p in python3 python; do "$p" -c "" >/dev/null 2>&1 && { base="$p"; break; }; done
    if [ -z "$base" ]; then echo "ERRORE pip: manca Python"; falliti=$((falliti+1)); continue; fi
    echo "INSTALLO pacchetti Python in $STUDIUM_VENV"
    mkdir -p "$HOME/.studium"
    { [ -x "$STUDIUM_VENV/bin/python" ] || "$base" -m venv "$STUDIUM_VENV"; } \
      && "$STUDIUM_VENV/bin/python" -m pip install "markitdown[docx,pptx,xlsx,pdf]" pdfplumber pypdf python-docx python-pptx \
      || { echo "ERRORE pip"; falliti=$((falliti+1)); }
  fi
done

[ "$riaprire" -eq 1 ] && echo "NOTA su Windows i programmi nuovi si vedono solo dopo aver chiuso e riaperto la sessione (PATH)"
if [ "$falliti" -eq 0 ]; then echo "OK installazione terminata: ripeti la verifica"; exit 0; fi
echo "MANCANO ancora $falliti"; exit 1
