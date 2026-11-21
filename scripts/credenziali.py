"""Segreti nel Gestore credenziali di Windows (mai su disco né in Git): il token dell'integrazione di Notion.

`scrivi(nome, segreto)`, `leggi(nome)`, `esiste(nome)`, `cancella(nome)` con CredWriteW/CredReadW/CredDeleteW
(credenziale generica dell'utente, cifrata da Windows). Lo usano solo `inserisci_notion.py`, `leggi_notion.py` e
`verifica_ambiente.py` di questa cartella; nessuno lo stampa (la prova chiede /v1/users/me e dice solo «funziona» o no).
Il nome della credenziale è `$CREDENZIALE_NOTION` (riga di `Parametri.md`; di serie `Eco:notion-token`).

Per salvarla la prima volta (lo fa l'utente, a mano, in un terminale; il token non passa mai da Claude):
    python -c "import getpass,credenziali as c; c.scrivi(c.NOME_NOTION, getpass.getpass('Token di Notion: '))"
"""
import ctypes
import ctypes.wintypes as W
import json
import os
import urllib.error
import urllib.request

CRED_TYPE_GENERIC, CRED_PERSIST_LOCAL_MACHINE = 1, 2
NOME_NOTION = os.environ.get("CREDENZIALE_NOTION") or "Eco:notion-token"


class CREDENTIAL(ctypes.Structure):
    _fields_ = [("Flags", W.DWORD), ("Type", W.DWORD), ("TargetName", W.LPWSTR), ("Comment", W.LPWSTR),
                ("LastWritten", W.FILETIME), ("CredentialBlobSize", W.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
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
    c.UserName = "Studium"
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


def esiste(nome):
    return leggi(nome) is not None


def cancella(nome):
    return bool(_adv.CredDeleteW(nome, CRED_TYPE_GENERIC, 0))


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
