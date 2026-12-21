"""Segreti nel portachiavi del sistema (mai su disco né in Git): il token dell'integrazione di Notion.

`scrivi(nome, segreto)`, `leggi(nome)`, `esiste(nome)`, `cancella(nome)`:
- Windows: Gestore credenziali (CredWriteW/CredReadW/CredDeleteW, credenziale generica dell'utente, cifrata da Windows);
- macOS: Portachiavi, con il comando `security` (password generica, account «Studium», servizio = nome);
- Linux: `secret-tool` (libsecret), attributi `service studium name <nome>`.
Lo usano `token_notion.py`, `inserisci_notion.py`, `leggi_notion.py`, `elenco_notion.py` e `verifica_ambiente.sh`;
nessuno lo stampa (la prova chiede /v1/users/me e dice solo «funziona» o no).
Il nome della credenziale è `$CREDENZIALE_NOTION` (riga di `Parametri.md`; di serie `Eco:notion-token`).

Per salvarla la prima volta (lo fa l'utente, a mano, nel suo terminale; il token non passa mai da Claude) la forma
consigliata è «configura Studium token», che dà all'utente il comando di `scripts/token_notion.py`: chiede il token senza
mostrarlo, lo prova con Notion e solo allora lo salva con `scrivi`.
"""
import http.client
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
            # Il segreto non passa come argomento di `security` (lo vedrebbero un istante gli altri processi
            # dell'utente): si lancia `security -i` e il comando va sull'entrata standard, tra virgolette. Virgolette,
            # barre inverse e a capo romperebbero quel comando (o ne cambierebbero il senso): si rifiutano, senza
            # mostrare i valori.
            if any(c in v for v in (nome, segreto) for c in "\"'\\\n\r\0"):
                raise ValueError("nome o segreto con caratteri non ammessi")
            comando = f'add-generic-password -U -a {CONTO} -s "{nome}" -w "{segreto}"\n'
            cod, _ = _esegui(["security", "-i"], comando)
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


def prova_token(token, timeout=20):
    """("ok", nome_del_bot) | ("rifiutato", codice) | ("rete", messaggio). Il token non esce."""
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
    except (ValueError, http.client.HTTPException) as e:
        # Il testo di queste eccezioni può citare l'intestazione con il token: si dà solo il nome della classe.
        return "rete", type(e).__name__


def prova_notion(nome=NOME_NOTION, timeout=20):
    """("ok", nome_del_bot) | ("assente", None) | ("rifiutato", codice) | ("rete", messaggio). Il token non esce."""
    token = leggi(nome)
    if not token:
        return "assente", None
    return prova_token(token, timeout)
