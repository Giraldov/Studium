#!/usr/bin/env python3
"""Guida l'utente a salvare il token di Notion (facoltativo) nel portachiavi del sistema.

Serve solo per caricare in Notion gli audio originali e i file oltre 20 MiB: senza token gli appunti si pubblicano lo
stesso. Lo esegue l'utente nel SUO terminale (il token non passa mai da Claude): chiede il token senza mostrarlo
(`getpass`), lo prova con Notion PRIMA di salvarlo e solo allora lo salva con `credenziali.scrivi`.

Uso: token_notion.py [--lingua it|es|en] [--nome NOME] [--sostituisci | --rimuovi | --controlla]
  --lingua       lingua dei messaggi; di serie `$LINGUA_UTENTE` se è it, es o en, altrimenti es
  --nome         nome della credenziale; di serie `credenziali.NOME_NOTION` (`$CREDENZIALE_NOTION` o `Eco:notion-token`)
  --sostituisci  se c'è già un token che funziona, chiede lo stesso quello nuovo
  --rimuovi      cancella il token salvato (chiede conferma)
  --controlla    non chiede niente e non ha bisogno di un terminale: prova il token salvato e stampa una riga

Codici di uscita:
  0  già salvato e funziona; salvato e accettato; l'utente decide di non proseguire; `--rimuovi` fatto o annullato;
     `--controlla` con token valido
  1  Notion rifiuta il token (anche dopo il secondo tentativo), la forma non è valida due volte o non si è potuto salvare o cancellare
  2  nessun terminale interattivo: non ha chiesto niente e stampa il comando da dare nel terminale dell'utente
  3  senza rete: non si è potuto verificare e non ha cambiato niente
  4  Linux senza `secret-tool`: non ha chiesto il token
  5  `--controlla` e nessun token salvato

Ordine fisso dei controlli: 1) `--controlla`; 2) senza terminale interattivo (prima di toccare portachiavi o rete);
3) Linux senza `secret-tool`; 4) `--rimuovi`; 5) credenziale esistente; 6) nessuna credenziale.

Il token non si stampa mai, non si scrive in un file, in un log o in una variabile d'ambiente e non si passa come
argomento a un altro processo. Nei messaggi d'errore entrano solo il nome della classe dell'eccezione e, per
`URLError`/`OSError`, il suo testo troncato a 120 caratteri senza il token. Solo biblioteca standard.
"""
import argparse
import getpass
import os
import re
import shutil
import sys
import warnings

# Con `python -I` la cartella dello script non è in sys.path: si aggiunge per importare `credenziali`.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import credenziali  # noqa: E402

LINGUE = ("it", "es", "en")
FORMA_TOKEN = re.compile(r"[A-Za-z0-9_-]{20,200}")

# Messaggi (M = chiave). Le tre lingue hanno le stesse chiavi; `{x}` lo mette lo script.
MESSAGGI = {
    "es": {
        "M1": "Este script te pide el token de Notion sin mostrarlo, así que necesita una terminal tuya. Ejecútalo en una terminal aparte (en Windows, PowerShell, no Git Bash), no con «!» en Claude Code:\n  {comando}",
        "M2": "El token de Notion ya está guardado como «{nome}» y funciona (integración: {integrazione}). No hay nada que hacer.",
        "M3": "Hay un token guardado como «{nome}», pero Notion lo rechaza (código {codice}). ¿Quieres sustituirlo por uno nuevo? (s/n)",
        "M3c": "Hay un token guardado como «{nome}», pero Notion lo rechaza (código {codice}). Para sustituirlo: «configura Studium token».",
        "M4": "No se pudo comprobar el token con Notion ({motivo}). No he cambiado nada: inténtalo de nuevo más tarde.",
        "M5": "El token de Notion es opcional. Solo sirve para subir a Notion los audios originales y los archivos de más de 20 MiB; sin él, los apuntes se publican igual y eso queda pendiente hasta que lo actives.\nPara conseguirlo: en https://www.notion.so/profile/integrations crea una integración interna, copia su token y, en Notion, comparte con ella la base de datos de los apuntes y la página «Da eliminare».\n¿Seguimos? (s/n)",
        "M6": "Pega el token (no se verá al escribir):",
        "M7": "Notion acepta el token (integración: {integrazione}). Guardado en el {portachiavi} como «{nome}». Hecho.",
        "M8": "Notion rechaza este token (código {codice}). No he guardado nada.",
        "M9": "No he guardado ningún token. Puedes volver a ejecutar este script cuando tengas uno válido.",
        "M10": "En Linux, Studium guarda el token con secret-tool, que no está instalado. Instala el paquete libsecret-tools (por ejemplo: sudo apt install libsecret-tools) y vuelve a ejecutar este script.",
        "M11": "¿Borrar el token de Notion guardado como «{nome}»? (s/n)",
        "M12": "Token borrado.",
        "M12b": "No hay ningún token guardado como «{nome}».",
        "M12c": "No se pudo borrar el token guardado como «{nome}». Sigue en el {portachiavi}.",
        "M13": "De acuerdo, no he cambiado nada.",
        "M14": "Notion acepta el token, pero no se pudo guardar en el {portachiavi} ({errore}). No he guardado nada.",
        "M14b": "Notion acepta el token, pero el {portachiavi} no lo devuelve después de guardarlo, así que no puedo confirmar que se haya guardado. Para comprobarlo: «configura Studium token».",
        "M15": "No hay ningún token de Notion guardado como «{nome}». Es opcional; para activarlo: «configura Studium token».",
        "M16": "Eso no parece un token de Notion (solo letras, números, «_» y «-», sin espacios). No he guardado nada.",
        "M17": "Puedes intentarlo una vez más.",
    },
    "it": {
        "M1": "Questo script chiede il token di Notion senza mostrarlo, quindi ha bisogno di un tuo terminale. Eseguilo in un terminale a parte (su Windows, PowerShell, non Git Bash), non con «!» in Claude Code:\n  {comando}",
        "M2": "Il token di Notion è già salvato come «{nome}» e funziona (integrazione: {integrazione}). Non c'è niente da fare.",
        "M3": "C'è un token salvato come «{nome}», ma Notion lo rifiuta (codice {codice}). Vuoi sostituirlo con uno nuovo? (s/n)",
        "M3c": "C'è un token salvato come «{nome}», ma Notion lo rifiuta (codice {codice}). Per sostituirlo: «configura Studium token».",
        "M4": "Non è stato possibile verificare il token con Notion ({motivo}). Non ho cambiato niente: riprova più tardi.",
        "M5": "Il token di Notion è facoltativo. Serve solo per caricare in Notion gli audio originali e i file oltre 20 MiB; senza, gli appunti si pubblicano lo stesso e quella parte resta in sospeso finché non lo attivi.\nPer ottenerlo: su https://www.notion.so/profile/integrations crea un'integrazione interna, copia il suo token e, in Notion, condividi con lei il database degli appunti e la pagina «Da eliminare».\nProseguiamo? (s/n)",
        "M6": "Incolla il token (non si vedrà mentre scrivi):",
        "M7": "Notion accetta il token (integrazione: {integrazione}). Salvato nel {portachiavi} come «{nome}». Fatto.",
        "M8": "Notion rifiuta questo token (codice {codice}). Non ho salvato niente.",
        "M9": "Non ho salvato nessun token. Puoi eseguire di nuovo questo script quando ne avrai uno valido.",
        "M10": "Su Linux, Studium salva il token con secret-tool, che non è installato. Installa il pacchetto libsecret-tools (per esempio: sudo apt install libsecret-tools) ed esegui di nuovo questo script.",
        "M11": "Cancellare il token di Notion salvato come «{nome}»? (s/n)",
        "M12": "Token cancellato.",
        "M12b": "Non c'è nessun token salvato come «{nome}».",
        "M12c": "Non è stato possibile cancellare il token salvato come «{nome}». È ancora nel {portachiavi}.",
        "M13": "D'accordo, non ho cambiato niente.",
        "M14": "Notion accetta il token, ma non è stato possibile salvarlo nel {portachiavi} ({errore}). Non ho salvato niente.",
        "M14b": "Notion accetta il token, ma il {portachiavi} non lo restituisce dopo il salvataggio, quindi non posso confermare che sia stato salvato. Per controllarlo: «configura Studium token».",
        "M15": "Non c'è nessun token di Notion salvato come «{nome}». È facoltativo; per attivarlo: «configura Studium token».",
        "M16": "Questo non sembra un token di Notion (solo lettere, numeri, «_» e «-», senza spazi). Non ho salvato niente.",
        "M17": "Puoi riprovare ancora una volta.",
    },
    "en": {
        "M1": 'This script asks for your Notion token without showing it, so it needs a terminal of your own. Run it in a separate terminal (PowerShell on Windows, not Git Bash), not with "!" in Claude Code:\n  {comando}',
        "M2": 'Your Notion token is already saved as "{nome}" and works (integration: {integrazione}). Nothing to do.',
        "M3": 'There is a token saved as "{nome}", but Notion rejects it (code {codice}). Do you want to replace it with a new one? (y/n)',
        "M3c": 'There is a token saved as "{nome}", but Notion rejects it (code {codice}). To replace it: "configura Studium token".',
        "M4": "Could not check the token with Notion ({motivo}). Nothing was changed: try again later.",
        "M5": 'The Notion token is optional. It is only used to upload original audio files and files over 20 MiB to Notion; without it, your notes are still published and that part waits until you turn it on.\nTo get it: at https://www.notion.so/profile/integrations create an internal integration, copy its token and, in Notion, share the notes database and the "Da eliminare" page with it.\nContinue? (y/n)',
        "M6": "Paste the token (it will not be shown as you type):",
        "M7": 'Notion accepts the token (integration: {integrazione}). Saved in the {portachiavi} as "{nome}". Done.',
        "M8": "Notion rejects this token (code {codice}). Nothing was saved.",
        "M9": "No token was saved. You can run this script again when you have a valid one.",
        "M10": "On Linux, Studium saves the token with secret-tool, which is not installed. Install the libsecret-tools package (for example: sudo apt install libsecret-tools) and run this script again.",
        "M11": 'Delete the Notion token saved as "{nome}"? (y/n)',
        "M12": "Token deleted.",
        "M12b": 'There is no token saved as "{nome}".',
        "M12c": 'The token saved as "{nome}" could not be deleted. It is still in the {portachiavi}.',
        "M13": "OK, nothing was changed.",
        "M14": "Notion accepts the token, but it could not be saved in the {portachiavi} ({errore}). Nothing was saved.",
        "M14b": 'Notion accepts the token, but the {portachiavi} does not return it after saving, so it could not be confirmed that it was saved. To check it: "configura Studium token".',
        "M15": 'There is no Notion token saved as "{nome}". It is optional; to turn it on: "configura Studium token".',
        "M16": 'That does not look like a Notion token (only letters, numbers, "_" and "-", no spaces). Nothing was saved.',
        "M17": "You can try once more.",
    },
}

# {portachiavi}: windows, macos, linux. Quelli italiani sono quelli di dipendenze.sh.
PORTACHIAVI = {
    "es": {"windows": "Administrador de credenciales de Windows", "macos": "Llavero de macOS",
           "linux": "llavero del sistema (secret-tool)"},
    "it": {"windows": "Gestore credenziali di Windows", "macos": "Portachiavi di macOS (Keychain)",
           "linux": "portachiavi del sistema (secret-tool)"},
    "en": {"windows": "Windows Credential Manager", "macos": "macOS Keychain",
           "linux": "system keyring (secret-tool)"},
}


class _Interrotto(Exception):
    """EOF o Ctrl+C davanti a una domanda: si chiude con M13 e 0, senza salvare niente."""


class _SenzaTerminale(Exception):
    """`getpass` non può nascondere quello che si scrive (GetPassWarning): si tratta come senza terminale."""


def _piattaforma():
    # Stessa divisione di credenziali.py: tutto ciò che non è Windows né macOS usa `secret-tool`.
    if sys.platform == "win32":
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def _nome_errore(e, token=None):
    """Testo corto e senza il token per un'eccezione: il nome della classe e, per URLError/OSError, il suo testo (120 caratteri)."""
    if isinstance(e, OSError):  # URLError è una sottoclasse di OSError
        testo = str(e)
        if token:
            testo = testo.replace(token, "…")
        testo = testo[:120]
        if testo:
            return testo
    return type(e).__name__


class _Messaggi:
    def __init__(self, lingua):
        self.lingua = lingua
        self.portachiavi = PORTACHIAVI[lingua][_piattaforma()]

    def __call__(self, chiave, **valori):
        valori.setdefault("portachiavi", self.portachiavi)
        return MESSAGGI[self.lingua][chiave].format(**valori)


def _lingua_predefinita():
    valore = os.environ.get("LINGUA_UTENTE", "")
    return valore if valore in LINGUE else "es"


def _terminale():
    try:
        return bool(sys.stdin.isatty())
    except (AttributeError, ValueError):  # stdin assente o chiuso
        return False


def _comando(args, nome, lingua):
    """Comando da dare all'utente per il suo terminale (in Windows è per PowerShell: con «/» e con «& » davanti)."""
    eseguibile = sys.executable or "python3"
    script = os.path.abspath(__file__)
    if sys.platform == "win32":
        eseguibile, script = eseguibile.replace("\\", "/"), script.replace("\\", "/")
    comando = f'"{eseguibile}" "{script}" --lingua {lingua} --nome "{nome}"'
    if sys.platform == "win32":
        comando = "& " + comando  # PowerShell esegue un percorso tra virgolette solo con «&» davanti
    if args.sostituisci:
        comando += " --sostituisci"
    elif args.rimuovi:
        comando += " --rimuovi"
    return comando


def _si(risposta):
    """«sì» = qualunque risposta che inizia per s o y, senza distinguere maiuscole."""
    return risposta.strip().lower()[:1] in ("s", "y")


def _chiedi(testo):
    try:
        return _si(input(testo + " "))  # la domanda (s/n) e la risposta stanno sulla stessa riga
    except (EOFError, KeyboardInterrupt):
        raise _Interrotto()


def _chiedi_token(msg):
    """Il token si legge solo con `getpass`, mai con `input()`; con GetPassWarning (eco possibile) non si prosegue."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            return getpass.getpass(msg("M6") + " ")
    except getpass.GetPassWarning:
        raise _SenzaTerminale()
    except (EOFError, KeyboardInterrupt):
        raise _Interrotto()


def _controlla(nome, msg):
    try:
        stato, dato = credenziali.prova_notion(nome)
    except Exception as e:
        print(msg("M4", motivo=_nome_errore(e)))
        return 3
    if stato == "ok":
        print(msg("M2", nome=nome, integrazione=dato or "—"))
        return 0
    if stato == "rifiutato":
        print(msg("M3c", nome=nome, codice=dato))
        return 1
    if stato == "rete":
        print(msg("M4", motivo=dato))
        return 3
    print(msg("M15", nome=nome))
    return 5


def _pedisci_e_salva(nome, msg):
    """Chiede il token (due tentativi in tutto), lo prova con Notion e solo se lo accetta lo salva."""
    for tentativo in (1, 2):
        token = _chiedi_token(msg)
        if not FORMA_TOKEN.fullmatch(token):
            print(msg("M16"))  # senza chiamare la rete; conta come tentativo
        else:
            try:
                stato, dato = credenziali.prova_token(token)
            except Exception as e:
                print(msg("M4", motivo=_nome_errore(e, token)))
                return 3
            if stato == "rete":
                print(msg("M4", motivo=str(dato).replace(token, "…")))
                return 3
            if stato == "ok":
                try:
                    credenziali.scrivi(nome, token)
                except Exception as e:
                    print(msg("M14", errore=_nome_errore(e, token)))
                    return 1
                try:
                    riletto = credenziali.leggi(nome)
                except Exception:
                    riletto = None
                if riletto != token:  # si crede al portachiavi, non al codice di uscita
                    print(msg("M14b"))  # `scrivi` non ha dato errore: può darsi che sia salvato, e non si afferma né l'uno né l'altro
                    return 1
                print(msg("M7", nome=nome, integrazione=dato or "—"))
                return 0
            print(msg("M8", codice=dato))
        if tentativo == 1:
            print(msg("M17"))
    print(msg("M9"))
    return 1


def _flusso(args, nome, lingua, msg):
    # 1) --controlla: non chiede niente e non ha bisogno di un terminale
    if args.controlla:
        return _controlla(nome, msg)
    # 2) senza terminale interattivo: prima di toccare portachiavi o rete
    if not _terminale():
        print(msg("M1", comando=_comando(args, nome, lingua)))
        return 2
    # 3) Linux senza secret-tool
    if _piattaforma() == "linux" and not shutil.which("secret-tool"):
        print(msg("M10"))
        return 4
    # 4) --rimuovi
    if args.rimuovi:
        if not credenziali.esiste(nome):
            print(msg("M12b", nome=nome))
            return 0
        if _chiedi(msg("M11", nome=nome)):
            credenziali.cancella(nome)
            if credenziali.esiste(nome):  # si crede al portachiavi, non al codice di uscita
                print(msg("M12c", nome=nome))
                return 1
            print(msg("M12"))
        else:
            print(msg("M13"))
        return 0
    # 5) credenziale esistente
    chiede_intro = True
    if credenziali.esiste(nome):
        try:
            stato, dato = credenziali.prova_notion(nome)
        except Exception as e:
            print(msg("M4", motivo=_nome_errore(e)))
            return 3
        if stato == "ok":
            if not args.sostituisci:
                print(msg("M2", nome=nome, integrazione=dato or "—"))
                return 0
            chiede_intro = False  # sostituzione chiesta dall'utente: si passa a chiedere il token, senza M2 né M5
        elif stato == "rifiutato":
            if not _chiedi(msg("M3", nome=nome, codice=dato)):
                print(msg("M13"))
                return 0
            chiede_intro = False  # l'utente sa già che cosa sta facendo: si passa a chiedere il token
        elif stato == "rete":
            print(msg("M4", motivo=dato))
            return 3
    # 6) nessuna credenziale (o da sostituire)
    if chiede_intro and not _chiedi(msg("M5")):
        print(msg("M13"))
        return 0
    return _pedisci_e_salva(nome, msg)


def main(argv=None):
    for flusso in (sys.stdout, sys.stderr):  # una console con codifica stretta non deve far fallire la stampa
        try:
            flusso.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(prog="token_notion.py", description="Salva il token di Notion (facoltativo) nel portachiavi.")
    parser.add_argument("--lingua", choices=LINGUE, default=_lingua_predefinita())
    parser.add_argument("--nome", default=None)
    gruppo = parser.add_mutually_exclusive_group()
    gruppo.add_argument("--sostituisci", action="store_true")
    gruppo.add_argument("--rimuovi", action="store_true")
    gruppo.add_argument("--controlla", action="store_true")
    args = parser.parse_args(argv)
    nome = args.nome or credenziali.NOME_NOTION
    msg = _Messaggi(args.lingua)
    try:
        return _flusso(args, nome, args.lingua, msg)
    except _Interrotto:
        print(msg("M13"))
        return 0
    except KeyboardInterrupt:  # Ctrl+C fuori da una domanda (in attesa di Notion o del portachiavi): niente traceback
        print(msg("M13"))
        return 0
    except _SenzaTerminale:
        print(msg("M1", comando=_comando(args, nome, args.lingua)))
        return 2
    except Exception as e:  # nessun traceback: potrebbe mostrare variabili locali
        print(msg("M4", motivo=_nome_errore(e)))
        return 3


if __name__ == "__main__":
    sys.exit(main())
