"""Segreti nel portachiavi del sistema (mai su disco né in Git): il token dell'integrazione di Notion.

`scrivi(nome, segreto)`, `leggi(nome)`, `esiste(nome)`, `cancella(nome)`:
- Windows: Gestore credenziali (CredWriteW/CredReadW/CredDeleteW, credenziale generica dell'utente, cifrata da Windows);
- macOS: Portachiavi, con il comando `security` (password generica, account «Studium», servizio = nome);
- Linux: `secret-tool` (libsecret), attributi `service studium name <nome>`.
Lo usano solo `inserisci_notion.py`, `leggi_notion.py`, `elenco_notion.py` e `verifica_ambiente.sh`; nessuno lo stampa
(la prova chiede /v1/users/me e dice solo «funziona» o no).
Il nome della credenziale è `$CREDENZIALE_NOTION` (riga di `Parametri.md`; di serie `Eco:notion-token`).

Per salvarla la prima volta (lo fa l'utente, a mano, in un terminale; il token non passa mai da Claude):
    Windows / Linux, dentro scripts/:
        python -c "import getpass,credenziali as c; c.scrivi(c.NOME_NOTION, getpass.getpass('Token di Notion: '))"
    macOS (chiede il token senza mostrarlo):
        security add-generic-password -U -a Studium -s "Eco:notion-token" -w
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

NOME_NOTION = os.environ.get("CREDENZIALE_NOTION") or "Eco:notion-token"
CONTO = "Studium"

if sys.platform == "win32":
    import ctypes
    import ctypes.wintypes as W

    CRED_TYPE_GENERIC, CRED_PERSIST_LOCAL_MACHINE = 1, 2

    class CREDENTIAL(ctypes.Structure):
        _fields_ = [("Flags", W.DWORD), ("Type", W.DWORD), ("TargetName", W.LPWSTR), ("Comment", W.LPWSTR),
                    ("LastWritten", W.FILETIME), ("CredentialBlobSize", W.DWORD),
                    ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
                    ("Persist", W.DWORD), ("AttributeCount", W.DWORD), ("Attributes", ctypes.c_void_p),
                    ("TargetAlias", W.LPWSTR), ("UserName", W.LPWSTR)]

    _adv = ctypes.windll.advapi32
    _adv.CredReadW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, ctypes.POINTER(ctypes.POINTER(CREDENTIAL))]
    _adv.CredWriteW.argtypes = [ctypes.POINTER(CREDENTIAL), W.DWORD]
    _adv.CredDeleteW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD]
    _adv.CredFree.argtypes = [ctypes.c_void_p]

    def scrivi(nome, segreto):
        dati = segreto.encode("utf-8")
        buf = (ctypes.c_ubyte * len(dati)).from_buffer_copy(dati)
        c = CREDENTIAL()
        c.Type, c.TargetName, c.Persist = CRED_TYPE_GENERIC, nome, CRED_PERSIST_LOCAL_MACHINE
        c.CredentialBlobSize, c.CredentialBlob = len(dati), ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte))
        c.UserName = CONTO
        if not _adv.CredWriteW(ctypes.byref(c), 0):
            raise ctypes.WinError()

    def leggi(nome):
        p = ctypes.POINTER(CREDENTIAL)()
        if not _adv.CredReadW(nome, CRED_TYPE_GENERIC, 0, ctypes.byref(p)):
            return None
        try:
            n = p.contents.CredentialBlobSize
            return bytes(p.contents.CredentialBlob[:n]).decode("utf-8")
        finally:
            _adv.CredFree(p)

    def cancella(nome):
        return bool(_adv.CredDeleteW(nome, CRED_TYPE_GENERIC, 0))

else:
    def _esegui(args, ingresso=None):
        """(codice, uscita). Se il comando non esiste: (127, "")."""
        try:
            r = subprocess.run(args, input=ingresso, capture_output=True, text=True, timeout=30)
            return r.returncode, r.stdout
        except (OSError, subprocess.SubprocessError):
            return 127, ""

    if sys.platform == "darwin":
        def scrivi(nome, segreto):
            # Il segreto passa come argomento di `security` (visibile un istante agli altri processi dell'utente):
            # per salvarlo a mano è meglio il comando con «-w» finale, che lo chiede senza mostrarlo.
            cod, _ = _esegui(["security", "add-generic-password", "-U", "-a", CONTO, "-s", nome, "-w", segreto])
            if cod != 0:
                raise OSError(f"security add-generic-password è uscito con {cod}")

        def leggi(nome):
            cod, out = _esegui(["security", "find-generic-password", "-a", CONTO, "-s", nome, "-w"])
            return out.rstrip("\n") if cod == 0 and out.strip() else None

        def cancella(nome):
            return _esegui(["security", "delete-generic-password", "-a", CONTO, "-s", nome])[0] == 0

    else:
        def scrivi(nome, segreto):
            cod, _ = _esegui(["secret-tool", "store", "--label", nome, "service", "studium", "name", nome], segreto)
            if cod != 0:
                raise OSError("secret-tool non disponibile o rifiutato (installa libsecret-tools)")

        def leggi(nome):
            cod, out = _esegui(["secret-tool", "lookup", "service", "studium", "name", nome])
            return out.rstrip("\n") if cod == 0 and out.strip() else None

        def cancella(nome):
            return _esegui(["secret-tool", "clear", "service", "studium", "name", nome])[0] == 0


def esiste(nome):
    return leggi(nome) is not None


def prova_notion(nome=NOME_NOTION, timeout=20):
    """("ok", nome_del_bot) | ("assente", None) | ("rifiutato", codice) | ("rete", messaggio). Il token non esce."""
    token = leggi(nome)
    if not token:
        return "assente", None
    req = urllib.request.Request("https://api.notion.com/v1/users/me",
                                 headers={"Authorization": f"Bearer {token}", "Notion-Version": "2022-06-28"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.loads(r.read().decode("utf-8"))
        return "ok", d.get("name") or d.get("bot", {}).get("workspace_name")
    except urllib.error.HTTPError as e:
        return "rifiutato", e.code
    except (urllib.error.URLError, OSError) as e:
        return "rete", str(e)[:120]
