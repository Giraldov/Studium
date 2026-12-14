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

# Sessione nel cloud (thread di un Progetto di Claude Code o Claude Code sul web): il vault sta sul computer dell'utente.
# Remote Control (thread sul computer) imposta CLAUDE_CODE_BRIDGE_SESSION_ID: lì non è cloud.
if [ -n "${CLAUDE_CODE_REMOTE_SESSION_ID:-}" ] && [ -z "${CLAUDE_CODE_BRIDGE_SESSION_ID:-}" ]; then STUDIUM_NUVOLA=1; else STUDIUM_NUVOLA=0; fi
_studium_norm() { printf '%s' "$1" | tr 'A-Z\\' 'a-z/' | sed 's#/*$##'; }

V=""; _studium_da_var=0
if [ -n "${STUDIUM_VAULT:-}" ] && [ -d "$STUDIUM_VAULT" ]; then V="$(_studium_unix "$STUDIUM_VAULT")"; _studium_da_var=1; fi
if [ "$_studium_da_var" = 1 ]; then
  _studium_cwd="$(_studium_trova "$PWD")"
  if [ -n "$_studium_cwd" ] && [ "$(_studium_norm "$_studium_cwd")" != "$(_studium_norm "$V")" ]; then
    echo "STUDIUM: STUDIUM_VAULT punta a un vault diverso da quello di questa cartella; uso STUDIUM_VAULT. Togli la variabile o apri la sessione nel vault giusto." >&2
  fi
else
  V="$(_studium_trova "$PWD")"
fi
if [ -z "$V" ] && [ -s "$HOME/.studium/vault" ]; then
  V="$(_studium_unix "$(tr -d '\r\n' < "$HOME/.studium/vault")")"
fi
if [ -z "$V" ] || [ ! -d "$V" ]; then
  if [ "$STUDIUM_NUVOLA" = 1 ]; then
    echo "STUDIUM: questa sessione gira nel cloud (thread di un Progetto di Claude Code o Claude Code sul web): il vault è sul tuo computer e qui non c'è. Sul computer con il vault esegui «claude remote-control» nella cartella del vault (Claude Code 2.1.302 o successiva) e lascialo aperto, poi chiedi al Progetto di eseguire il thread sul tuo computer." >&2
  else
    echo "STUDIUM: vault non trovato (manca «3 - Estructura/Parametri.md»). Apri la sessione dentro il vault o esegui «configura Studium»." >&2
  fi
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

# Cartella di lavoro dell'esecuzione di Ariel: la apre Ariel (passo 0) scrivendo in $LAVORO/ariel/.esecuzione
# riga 1 = data-ora (nome della cartella), riga 2 = vault dell'esecuzione; tutti i comandi e i subagenti della
# stessa esecuzione usano la stessa $L. Senza riga 2 (marcatori della 1.3.x) vale per qualsiasi vault.
# Se la riga 2 è un altro vault, l'esecuzione non è di questo: $L resta «_nessuna_esecuzione».
# Senza esecuzione aperta (Sofia, verifiche) $L non si crea.
STUDIUM_ESECUZIONE_ALTRUI=""
L="$LAVORO/ariel/_nessuna_esecuzione"
if [ -s "$LAVORO/ariel/.esecuzione" ]; then
  _studium_e1="$(head -n1 "$LAVORO/ariel/.esecuzione" | tr -d '\r\n')"
  _studium_e2="$(sed -n '2p' "$LAVORO/ariel/.esecuzione" | tr -d '\r\n')"
  if [ -n "$_studium_e2" ] && [ -n "$V" ] && [ "$(_studium_norm "$(_studium_unix "$_studium_e2")")" != "$(_studium_norm "$V")" ]; then
    STUDIUM_ESECUZIONE_ALTRUI="$_studium_e2"
    echo "STUDIUM: c'è un'esecuzione di Ariel aperta per un altro vault ($_studium_e2): riprendila da quel vault o usa un LAVORO diverso in Parametri.md." >&2
  elif [ -n "$_studium_e1" ]; then
    L="$LAVORO/ariel/$_studium_e1"; mkdir -p "$L"
  fi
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
  SISTEMA SISTEMA_RILEVATO STUDIUM_NUVOLA STUDIUM_ESECUZIONE_ALTRUI
