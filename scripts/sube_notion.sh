#!/usr/bin/env bash
# Uso: sube_notion.sh --serve-api <ruta>   (audio: sempre SI)
#      sube_notion.sh [--dry-run] [--url URL] <id> <token> <ruta> [nome]
# <id> e <token> sono quelli che restituisce lo strumento `notion-create-file-upload` del connettore di Notion; se il
# connettore restituisce anche l'URL di invio (`upload_url`), passalo con --url: senza, si usa quello di serie.
set -e
LIM=20971520
DRY=0
URL=""
while :; do case "${1:-}" in --dry-run) DRY=1; shift;; --url) URL=${2:?manca URL}; shift 2;; *) break;; esac; done
if [ -z "${PY:-}" ]; then if python3 -c "" >/dev/null 2>&1; then PY=python3; else PY=python; fi; fi

if [ "${1:-}" = "--serve-api" ]; then
  F=${2:?Uso: sube_notion.sh --serve-api <ruta>}
  case "${F,,}" in
    # audio sempre originali, senza compressione: sempre con inserisci_notion.py (2026-11-02)
    *.mp3|*.m4a|*.wav|*.ogg|*.aac|*.flac) echo SI;;
    *) [ "$(stat -c %s "$F")" -gt "$LIM" ] && echo SI || echo NO;;
  esac
  exit 0
fi

ID=${1:?Uso: sube_notion.sh [--dry-run] [--url URL] <id> <token> <ruta> [nome]}
TOK=${2:?Token mancante}
F=${3:?Percorso mancante}
NAME=${4:-$(basename "$F")}
T=${NOTION_TMP:-${L:-$HOME/_notion}/notion}
mkdir -p "$T"
TMP=""
cleanup() { [ -z "$TMP" ] || rm -f "$TMP"; }
trap cleanup EXIT
case "${F,,}" in
  *.mp3|*.m4a|*.wav|*.ogg|*.aac|*.flac)
    echo "ERRORE: gli audio non si comprimono: mappa \"API\" + inserisci_notion.py (originale)" >&2; exit 2;;
esac
S=$(stat -c %s "$F")
if [ "$S" -gt "$LIM" ]; then echo "ERRORE: $NAME supera 20 MiB ($S byte): mappa \"API\" + inserisci_notion.py"; exit 2; fi

# Copia su nome semplice: il percorso sorgente non entra nel parser multipart.
if [ -z "$TMP" ]; then TMP="$T/notion_upload_$$.bin"; cp "$F" "$TMP"; fi
CF="$TMP"
if command -v cygpath >/dev/null 2>&1; then CF=$(cygpath -m "$CF"); fi
CF=${CF//\\/\/}
# Escape dei caratteri speciali nelle stringhe quoted del multipart.
QF=${CF//\\/\\\\}; QF=${QF//\"/\\\"}
QN=${NAME//\\/\\\\}; QN=${QN//\"/\\\"}
if [ "$DRY" -eq 1 ]; then
  printf 'ruta=%s\nfilename=%s\nbytes=%s\nurl=%s\n' "$CF" "$NAME" "$S" "${URL:-https://api.notion.com/v1/mcp/file_uploads/$ID/send}"
  exit 0
fi
curl -sS --retry 3 --retry-delay 5 -X POST "${URL:-https://api.notion.com/v1/mcp/file_uploads/$ID/send}" -H "authorization: Bearer $TOK" \
  -F "file=@\"$QF\";filename=\"$QN\"" | $PY -c 'import json,sys; d=json.load(sys.stdin); print(d.get("status"), d.get("message") or "", sys.argv[1])' "$NAME"
