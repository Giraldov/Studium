#!/usr/bin/env python3
"""Registro di installazione di Studium per Eco: scrive `studium.json` in una posizione fissa per sistema.
Windows: %LOCALAPPDATA%\\Giraldov\\Studium\\studium.json · macOS: ~/Library/Application Support/Giraldov/Studium/
Linux: ${XDG_DATA_HOME:-~/.local/share}/giraldov/studium/. $STUDIUM_REGISTRO (percorso completo) la sostituisce (prove).
Si esegue dopo `. env.sh` (legge le sue variabili; `ULTIMA_VERIFICA`, che env.sh non esporta, la legge da Parametri.md). Nessun segreto: né token né ID di Notion.

  (senza opzioni)  scrive sempre          --se-serve  scrive solo se manca o cambia qualcosa (tranne `aggiornato`)
  --percorso       stampa il percorso     --mostra    stampa il contenuto attuale (o «assente»)
  --rimuovi        cancella il file (solo se l'utente lo chiede)
Senza vault: non scrive, messaggio su stderr, uscita 2. Scrittura atomica, UTF-8, rientro 2."""
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile

FORMATO, VERSIONE_FORMATO = "studium-installazione", 1


def percorso_registro():
    p = os.environ.get("STUDIUM_REGISTRO", "").strip()
    if p:
        return p.replace("\\", "/")
    home = os.path.expanduser("~")
    if sys.platform.startswith("win"):
        base = os.environ.get("LOCALAPPDATA") or os.path.join(home, "AppData", "Local")
        p = os.path.join(base, "Giraldov", "Studium", "studium.json")
    elif sys.platform == "darwin":
        p = os.path.join(home, "Library", "Application Support", "Giraldov", "Studium", "studium.json")
    else:
        base = os.environ.get("XDG_DATA_HOME") or os.path.join(home, ".local", "share")
        p = os.path.join(base, "giraldov", "studium", "studium.json")
    return p.replace("\\", "/")


def fwd(p):
    """Percorso con barre `/` (su Windows `C:/…`); converte la forma Git Bash `/c/…` con cygpath."""
    if not p:
        return ""
    if re.match(r"^/[a-zA-Z]/", p) and shutil.which("cygpath"):
        try:
            return subprocess.check_output(["cygpath", "-m", p], text=True).strip()
        except Exception:
            pass
    return p.replace("\\", "/")


def elenco(valore):
    return [x.strip() for x in (valore or "").split(",") if x.strip()]


def materie(vw, lingua, private):
    radice = os.path.join(vw, "1 - Raw Notes", "Materias") if vw else ""
    if not radice or not os.path.isdir(radice):
        return []
    l = {x.lower() for x in lingua}
    pr = {x.lower() for x in private}
    out = []
    for nome_dir in sorted(os.listdir(radice), key=str.lower):
        if not os.path.isdir(os.path.join(radice, nome_dir)) or " - " not in nome_dir:
            continue
        codice, nome = nome_dir.split(" - ", 1)
        chiavi = {codice.lower(), nome.lower(), nome_dir.lower()}
        out.append({"codice": codice, "nome": nome, "cartella": nome_dir,
                    "lingua": bool(chiavi & l), "privata": bool(chiavi & pr)})
    return out


def versione_plugin(radice):
    try:
        with open(os.path.join(radice, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            return json.load(f).get("version", "")
    except Exception:
        return ""


def valore_parametro(param, nome):
    """Valore di una riga di Parametri.md (per variabili che env.sh non esporta)."""
    try:
        with open(param, encoding="utf-8") as f:
            for riga in f:
                c = [x.strip().strip("`") for x in riga.split("|")]
                if len(c) >= 5 and c[2] == nome:
                    return "" if c[3] in ("—", "-") else c[3]
    except Exception:
        pass
    return ""


def costruisci():
    e = os.environ.get
    vw = fwd(e("VW") or e("V", ""))
    if not vw:
        return None
    inbox = fwd(e("INBOXW") or e("INBOX", "")) or vw + "/0 - Inbox"
    radice = fwd(e("RADICE", ""))
    param = fwd(e("PARAM", "")) or vw + "/3 - Estructura/Parametri.md"
    try:  # scripts/lingua.py e modelli/lingue.json, se ci sono; altrimenti i tre idiomi di serie
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import lingua
        cod = lingua.codice
        with open(os.path.join(radice, "modelli", "lingue.json"), encoding="utf-8") as f:
            disponibili = list(json.load(f)["lingue"])
    except Exception:
        cod, disponibili = (lambda v: v or None), ["it", "es", "en"]

    def c(v):
        try:
            return cod(v) or "it"
        except Exception:
            return "it"
    mat = c(e("LINGUA_MATERIALE"))
    lingue = {"materiale": mat, "utente": c(e("LINGUA_UTENTE")),
              "lezioni": c(e("LINGUA_LEZIONI")) if e("LINGUA_LEZIONI") else mat, "disponibili": disponibili}
    return {
        "formato": FORMATO,
        "versione_formato": VERSIONE_FORMATO,
        "aggiornato": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "studium": {"versione": versione_plugin(radice), "radice_plugin": radice,
                    "comandi": {"ariel": "/studium:ariel", "sofia": "/studium:sofia", "configura": "/studium:configura"}},
        "sistema": e("SISTEMA") or e("SISTEMA_RILEVATO", ""),
        "vault": {"percorso": vw, "nome": os.path.basename(vw.rstrip("/")), "parametri": param},
        "inbox": {"percorso": inbox, "nome_audio": "CÓDIGO - AAAA-MM-GG - P",
                  "esempio": "HIS101 - 2026-11-23 - 1.flac",
                  "estensioni_audio": ["mp3", "flac", "wav", "m4a", "ogg", "aac"], "json_eco": "facoltativo"},
        "lingue": lingue,
        "fuso": e("FUSO", "") or "Europe/Rome",
        "materie": materie(vw, elenco(e("MATERIE_LINGUA")), elenco(e("MATERIE_PRIVATE"))),
        "calendario": {"configurato": bool(e("CALENDARIO_ID")), "nome": e("CALENDARIO_NOME", ""), "id": e("CALENDARIO_ID", "")},
        "notion": {"attivo": e("NOTION_ATTIVO", "1") != "0", "configurato": e("NOTION_ATTIVO", "1") != "0" and bool(e("NOTION_DS"))},
        "ultima_verifica": e("ULTIMA_VERIFICA") or valore_parametro(os.path.join(vw, "3 - Estructura", "Parametri.md"), "ULTIMA_VERIFICA"),
    }


def leggi(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def senza_ora(d):
    """Il contenuto senza le ore («aggiornato» e `ultimo_uso` di ogni vault): serve a --se-serve."""
    d = {k: v for k, v in (d or {}).items() if k != "aggiornato"}
    if isinstance(d.get("vaults"), list):
        d["vaults"] = [{k: x for k, x in v.items() if k != "ultimo_uso"} if isinstance(v, dict) else v for v in d["vaults"]]
    return d


def _chiave(p):
    return fwd(p or "").rstrip("/").lower()


def unisci_vaults(dati, esistente):
    """`vaults`: i vault già nel registro più quello di questa sessione, aggiornato per `percorso` (normalizzato).
    `vault` (ultimo usato) non cambia di forma: i lettori vecchi continuano a funzionare."""
    ora = dati["aggiornato"]
    v = dati["vault"]
    mio = {"percorso": v["percorso"], "nome": v["nome"], "parametri": v["parametri"], "ultimo_uso": ora}
    vecchi = (esistente or {}).get("vaults")
    out = [x for x in vecchi if isinstance(x, dict) and x.get("percorso")] if isinstance(vecchi, list) else []
    ev = (esistente or {}).get("vault")
    if not out and isinstance(ev, dict) and ev.get("percorso"):   # registro della 1.3.x: il suo vault entra nell'elenco
        out.append({"percorso": ev["percorso"], "nome": ev.get("nome", ""), "parametri": ev.get("parametri", ""),
                    "ultimo_uso": (esistente or {}).get("aggiornato", "")})
    for i, x in enumerate(out):
        if _chiave(x["percorso"]) == _chiave(mio["percorso"]):
            out[i] = mio
            break
    else:
        out.append(mio)
    dati["vaults"] = out
    return dati


def scrivi(p, dati):
    cartella = os.path.dirname(p) or "."
    os.makedirs(cartella, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=cartella, prefix=".studium-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(dati, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, p)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main():
    ap = argparse.ArgumentParser(description="Scrive il registro di installazione di Studium per Eco.")
    ap.add_argument("--se-serve", action="store_true", help="scrive solo se manca o cambia qualcosa (tranne «aggiornato»)")
    ap.add_argument("--percorso", action="store_true", help="stampa il percorso del registro ed esce")
    ap.add_argument("--mostra", action="store_true", help="stampa il contenuto attuale (o «assente»)")
    ap.add_argument("--rimuovi", action="store_true", help="cancella il registro (solo se l'utente lo chiede)")
    a = ap.parse_args()
    p = percorso_registro()
    if a.percorso:
        print(p)
        return 0
    if a.mostra:
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                sys.stdout.write(f.read())
        else:
            print("assente")
        return 0
    if a.rimuovi:
        if os.path.isfile(p):
            os.remove(p)
            print("rimosso " + p)
        else:
            print("assente " + p)
        return 0
    dati = costruisci()
    if dati is None:
        print("STUDIUM: vault non trovato: registro non scritto (carica env.sh dentro il vault).", file=sys.stderr)
        return 2
    esistente = leggi(p)
    dati = unisci_vaults(dati, esistente)
    if a.se_serve and senza_ora(esistente) == senza_ora(dati):
        print("invariato " + p)
        return 0
    scrivi(p, dati)
    print("scritto " + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
