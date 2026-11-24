# Variabili di «Ariel» e «Sofia» (plugin Studium). Si carica all'inizio di OGNI comando Bash:
#   . "<radice del plugin>/scripts/env.sh"
# Qui non c'è nessun dato personale: i valori vengono da `3 - Estructura/Parametri.md` del vault
# (righe della tabella con il nome della variabile nella seconda colonna).
# Il vault si trova così: $STUDIUM_VAULT, poi risalendo dalla cartella corrente, poi ~/.studium/vault.
# Funziona con bash (Git Bash su Windows, bash su macOS e Linux) e con zsh (la shell di serie di macOS).
if [ -n "${ZSH_VERSION:-}" ]; then eval '_studium_src="${(%):-%x}"'
else _studium_src="${BASH_SOURCE[0]//\\//}"; fi   # la radice può arrivare con le barre di Windows (C:\…)
_studium_qui="$(cd "$(dirname "$_studium_src")" && pwd)"
M="$_studium_qui"                        # script del plugin
RADICE="$(dirname "$_studium_qui")"      # radice del plugin
ISTR="$RADICE/istruzioni"                # istruzioni: ariel/, sofia/
MODELLI="$RADICE/modelli"
TD="$M/tessdata"                         # lingue OCR
. "$M/dipendenze.sh"                     # $SISTEMA (windows | macos | linux) e comandi di installazione

_studium_trova() {
  local d="$1"
  while [ -n "$d" ] && [ "$d" != "/" ] && [ "$d" != "." ]; do
    if [ -f "$d/3 - Estructura/Parametri.md" ]; then printf '%s' "$d"; return 0; fi
    d="$(dirname "$d")"
  done
  return 1
}
_studium_unix() { if command -v cygpath >/dev/null 2>&1; then cygpath -u "$1"; else printf '%s' "$1"; fi; }

V=""
if [ -n "${STUDIUM_VAULT:-}" ] && [ -d "$STUDIUM_VAULT" ]; then V="$(_studium_unix "$STUDIUM_VAULT")"; fi
[ -n "$V" ] || V="$(_studium_trova "$PWD")"
if [ -z "$V" ] && [ -s "$HOME/.studium/vault" ]; then
  V="$(_studium_unix "$(tr -d '\r\n' < "$HOME/.studium/vault")")"
fi
if [ -z "$V" ] || [ ! -d "$V" ]; then
  echo "STUDIUM: vault non trovato (manca «3 - Estructura/Parametri.md»). Apri la sessione dentro il vault o esegui «configura Studium»." >&2
  V=""
fi
PARAM="$V/3 - Estructura/Parametri.md"
INBOX="$V/0 - Inbox"                     # entrata unica: audio, trascrizioni, materiali e Testi.md
A="$INBOX"                               # audio delle lezioni (= Inbox)

# Valori di Parametri.md → variabili P_<NOME> (solo nomi in maiuscolo nella 2ª colonna)
if [ -n "$V" ] && [ -f "$PARAM" ]; then
  eval "$(awk -F'|' 'NF>=5 {
      n=$3; gsub(/^[ \t`]+|[ \t`\r]+$/, "", n)
      x=$4; gsub(/^[ \t]+|[ \t\r]+$/, "", x); gsub(/^`|`$/, "", x)
      if (n ~ /^[A-Z][A-Z0-9_]*$/) {
        if (x == "—" || x == "-") x = ""
        gsub(/\047/, "\047\\\047\047", x)
        printf "P_%s=\047%s\047\n", n, x
      }
    }' "$PARAM")"
fi
UTENTE="${P_UTENTE:-}"
# Lingue: codice it|es|en (accetta anche i valori antichi «italiano»/«español» e gli alias di modelli/lingue.json).
# Valore ignoto → it, con avviso. LINGUA_LEZIONI vuoto = come LINGUA_MATERIALE.
_studium_lingua() {
  local v; v="$(printf '%s' "$1" | tr 'A-Z' 'a-z' | tr -d ' \t\r')"
  case "$v" in
    ""|it|ita|italiano|italian|italiana) printf it;;
    es|spa|español|espaÑol|espanol|spagnolo|spanish|castellano) printf es;;
    en|eng|english|inglese|inglés|inglÉs|ingles) printf en;;
    *) echo "STUDIUM: lingua non riconosciuta «$1» (uso it). Valori: it · es · en." >&2; printf it;;
  esac
}
_studium_lingua_nome() { case "$1" in es) printf 'español';; en) printf 'English';; *) printf 'italiano';; esac; }
LINGUA_MATERIALE="$(_studium_lingua "${P_LINGUA_MATERIALE:-it}")"
LINGUA_UTENTE="$(_studium_lingua "${P_LINGUA_UTENTE:-it}")"
if [ -n "${P_LINGUA_LEZIONI:-}" ]; then LINGUA_LEZIONI="$(_studium_lingua "$P_LINGUA_LEZIONI")"; else LINGUA_LEZIONI="$LINGUA_MATERIALE"; fi
LINGUA_MATERIALE_NOME="$(_studium_lingua_nome "$LINGUA_MATERIALE")"
LINGUA_UTENTE_NOME="$(_studium_lingua_nome "$LINGUA_UTENTE")"
LINGUA_LEZIONI_NOME="$(_studium_lingua_nome "$LINGUA_LEZIONI")"
case "$LINGUA_LEZIONI" in es) OCR_LEZIONI=spa;; en) OCR_LEZIONI=eng;; *) OCR_LEZIONI=ita;; esac
FUSO="${P_FUSO:-Europe/Rome}"
CALENDARIO_NOME="${P_CALENDARIO_NOME:-}"
CALENDARIO_ID="${P_CALENDARIO_ID:-}"
INIZIO_SEMESTRE="${P_INIZIO_SEMESTRE:-}"
NOTION_DS="${P_NOTION_DS:-}"
NOTION_DA_ELIMINARE="${P_NOTION_DA_ELIMINARE:-}"
MATERIE_LINGUA="${P_MATERIE_LINGUA:-}"
MATERIE_PRIVATE="${P_MATERIE_PRIVATE:-}"
SEMESTRE_NODO="${P_SEMESTRE_NODO:-}"
PASSI_DISATTIVATI="${P_PASSI_DISATTIVATI:-}"
# Notion è facoltativo: con A6 tra i passi disattivati («configura Studium» → senza Notion) non si pubblica
case ",$(printf '%s' "$PASSI_DISATTIVATI" | tr -d ' ' | tr 'a-z' 'A-Z')," in *,A6,*) NOTION_ATTIVO=0;; *) NOTION_ATTIVO=1;; esac
CREDENZIALE_NOTION="${P_CREDENZIALE_NOTION:-Eco:notion-token}"
MCP_CALENDARIO="${P_MCP_CALENDARIO:-}"
MCP_NOTION="${P_MCP_NOTION:-}"
ULTIMA_VERIFICA="${P_ULTIMA_VERIFICA:-}"
B="$(_studium_unix "${P_BIBLIOTECA:-$HOME/Biblioteca}")"
LAVORO="$(_studium_unix "${P_LAVORO:-$HOME/_studium}")"
LS="$LAVORO/sofia"                       # lavoro temporaneo di Sofia (mai nel vault)

# Cartella di lavoro dell'esecuzione di Ariel: la apre Ariel (passo 0) scrivendo data-ora in
# $LAVORO/ariel/.esecuzione; tutti i comandi e i subagenti della stessa esecuzione usano la stessa $L.
# Senza esecuzione aperta (Sofia, verifiche) $L non si crea.
if [ -s "$LAVORO/ariel/.esecuzione" ]; then
  L="$LAVORO/ariel/$(tr -d '\r\n' < "$LAVORO/ariel/.esecuzione")"; mkdir -p "$L"
else
  L="$LAVORO/ariel/_nessuna_esecuzione"
fi

# Forma da usare DENTRO il codice Python (su Windows: C:/…)
if command -v cygpath >/dev/null 2>&1; then
  VW=$(cygpath -m "$V"); AW=$(cygpath -m "$A"); BW=$(cygpath -m "$B"); LW=$(cygpath -m "$L")
  INBOXW=$(cygpath -m "$INBOX"); MW=$(cygpath -m "$M"); LSW=$(cygpath -m "$LS")
  export TESSDATA_PREFIX=$(cygpath -w "$TD")
else
  VW="$V"; AW="$A"; BW="$B"; LW="$L"; INBOXW="$INBOX"; MW="$M"; LSW="$LS"; export TESSDATA_PREFIX="$TD"
fi
# Python: l'ambiente di Studium se c'è (macOS e Linux: ~/.studium/venv); poi python3 se funziona davvero
# (su Windows può essere solo l'alias dello Store), altrimenti python
if [ -x "$STUDIUM_VENV/bin/python" ]; then PY="$STUDIUM_VENV/bin/python"
elif python3 -c "" >/dev/null 2>&1; then PY=python3; else PY=python; fi
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
export V A B L LS TD M MW RADICE ISTR MODELLI VW AW BW LW LSW PY INBOX INBOXW LAVORO PARAM UTENTE FUSO \
  MATERIE_LINGUA MATERIE_PRIVATE CALENDARIO_ID CALENDARIO_NOME INIZIO_SEMESTRE NOTION_DS NOTION_DA_ELIMINARE \
  LINGUA_MATERIALE LINGUA_UTENTE LINGUA_LEZIONI LINGUA_MATERIALE_NOME LINGUA_UTENTE_NOME LINGUA_LEZIONI_NOME OCR_LEZIONI SEMESTRE_NODO PASSI_DISATTIVATI NOTION_ATTIVO CREDENZIALE_NOTION MCP_CALENDARIO MCP_NOTION ULTIMA_VERIFICA \
  SISTEMA SISTEMA_RILEVATO
