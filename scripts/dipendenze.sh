# Sistema operativo e comandi di installazione delle dipendenze (plugin Studium).
# Si carica con `.` da env.sh, verifica_ambiente.sh e installa_dipendenze.sh. Non installa nulla: definisce solo
#   $SISTEMA                     windows | macos | linux | sconosciuto
#   studium_rimedio <strumento>  → il comando che installa quello strumento in questo sistema
# Il sistema si rileva da `uname`; se l'utente ne ha scelto un altro in «configura Studium», vale ~/.studium/sistema.

studium_sistema_rilevato() {
  case "$(uname -s 2>/dev/null)" in
    MINGW*|MSYS*|CYGWIN*) echo windows ;;
    Darwin) echo macos ;;
    Linux) echo linux ;;
    *) echo sconosciuto ;;
  esac
}
SISTEMA_RILEVATO="$(studium_sistema_rilevato)"
SISTEMA="$SISTEMA_RILEVATO"
if [ -s "$HOME/.studium/sistema" ]; then
  case "$(tr -d ' \r\n' < "$HOME/.studium/sistema")" in
    windows) SISTEMA=windows ;; macos) SISTEMA=macos ;; linux) SISTEMA=linux ;;
  esac
fi

# Pacchetti Python: su macOS e Linux vanno in un ambiente proprio (il Python di sistema non accetta pip).
STUDIUM_VENV="$HOME/.studium/venv"
STUDIUM_PIP_PACCHETTI='"markitdown[docx,pptx,xlsx,pdf]" pdfplumber pypdf python-docx python-pptx'

studium_rimedio() {
  case "$SISTEMA:$1" in
    windows:python)      echo 'winget install -e --id Python.Python.3.12' ;;
    windows:ffmpeg)      echo 'winget install -e --id Gyan.FFmpeg' ;;
    windows:poppler)     echo 'winget install -e --id oschwartz10612.Poppler' ;;
    windows:tesseract)   echo 'winget install -e --id UB-Mannheim.TesseractOCR' ;;
    windows:qpdf)        echo 'winget install -e --id QPDF.QPDF' ;;
    windows:pandoc)      echo 'winget install -e --id JohnMacFarlane.Pandoc' ;;
    windows:libreoffice) echo 'winget install -e --id TheDocumentFoundation.LibreOffice' ;;
    windows:curl)        echo 'incluso in Git for Windows' ;;
    windows:pip)         echo "python -m pip install --user $STUDIUM_PIP_PACCHETTI" ;;

    macos:python)        echo 'brew install python' ;;
    macos:ffmpeg)        echo 'brew install ffmpeg' ;;
    macos:poppler)       echo 'brew install poppler' ;;
    macos:tesseract)     echo 'brew install tesseract' ;;
    macos:qpdf)          echo 'brew install qpdf' ;;
    macos:pandoc)        echo 'brew install pandoc' ;;
    macos:libreoffice)   echo 'brew install --cask libreoffice' ;;
    macos:curl)          echo 'incluso in macOS' ;;

    linux:python)        echo 'sudo apt install python3 python3-venv' ;;
    linux:ffmpeg)        echo 'sudo apt install ffmpeg' ;;
    linux:poppler)       echo 'sudo apt install poppler-utils' ;;
    linux:tesseract)     echo 'sudo apt install tesseract-ocr' ;;
    linux:qpdf)          echo 'sudo apt install qpdf' ;;
    linux:pandoc)        echo 'sudo apt install pandoc' ;;
    linux:libreoffice)   echo 'sudo apt install libreoffice' ;;
    linux:curl)          echo 'sudo apt install curl' ;;

    macos:pip|linux:pip) echo "python3 -m venv \"$STUDIUM_VENV\" && \"$STUDIUM_VENV/bin/python\" -m pip install $STUDIUM_PIP_PACCHETTI" ;;
    *)                   echo "installare «$1» a mano (sistema: $SISTEMA)" ;;
  esac
}

# Dove si salva il token di Notion in questo sistema (testo per i messaggi)
case "$SISTEMA" in
  windows) STUDIUM_PORTACHIAVI='Gestore credenziali di Windows' ;;
  macos)   STUDIUM_PORTACHIAVI='Portachiavi di macOS (Keychain)' ;;
  *)       STUDIUM_PORTACHIAVI='portachiavi del sistema (secret-tool)' ;;
esac
