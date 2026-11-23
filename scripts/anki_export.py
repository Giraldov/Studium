"""Crea un mazzo Anki (.apkg, schema 11, leggibile da AnkiDroid e Anki desktop) da un JSON di vocabolario (Sofia, S5).

Uso (da Git Bash, dopo env.sh):  $PY -B "$M/anki_export.py" voci.json uscita.apkg

voci.json — un oggetto (o, come nella prima versione, solo la lista delle voci: vale il mazzo di Lambdin):
    {"mazzo": "Ebraico · Lambdin (italiano)",          nome del mazzo in Anki (un sottomazzo per lezione)
     "descrizione": "…",                               testo del mazzo (HTML semplice)
     "lingua": "ebraico" | "greco" | "latino",         ebraico = da destra a sinistra
     "riferimento": "Lambdin, ",                       prefisso del riferimento sotto la carta
     "etichetta": "lambdin",                           tag delle note (etichetta::lezione_NN)
     "voci": [{"lezione": 1, "paragrafo": "§17", "pagina": "39", "gruppo": "sostantivi", "ebraico": "…",
               "traslitterazione": "…", "italiano": "…", "note": "…", "dubbio": false}]}
     "domande": [...],                                 facoltativo: carte di domanda d'esame (vedi sotto)
     "mazzo_domande": "Ebraico · Esonero Lambdin 1-10"} nome del mazzo delle domande (un sottomazzo per tipo)
Il campo `ebraico` è la forma originale anche per greco e latino. Due carte per voce: originale → italiano e italiano →
originale. Con lo stesso `mazzo`/`etichetta` di un mazzo già importato, le voci aggiornano quelle esistenti.

Domande d'esame (una carta per domanda; sottomazzo = `tipo`; etichetta per lezione):
    {"lezione": 8, "paragrafo": "§42", "pagina": "74", "tipo": "Analisi",
     "domanda": "Analizza la forma", "ebraico": "…" (facoltativo, in grande sotto la domanda),
     "risposta": "…" (può contenere ebraico), "note": "…", "dubbio": false} Solo libreria standard. GUID stabili (etichetta + lezione + parola): reimportare aggiorna le note invece di
duplicarle. Il `.apkg` non si apre in Obsidian: accanto va sempre la nota `.md` sorella (Sofia.md, regola 14).
"""
import hashlib
import html
import json
import os
import sqlite3
import sys
import tempfile
import time
import zipfile

MAZZO = "Ebraico · Lambdin (italiano)"
MODELLO = "Lambdin · vocabolario (it)"
MODEL_ID = 1731940000001          # fisso: stesso modello a ogni nuova importazione
DESCRIZIONE = ("Vocabolario ufficiale di T.O. Lambdin, <i>Introduzione all'ebraico biblico</i>, "
               "lezioni 1-10, con i significati dell'edizione italiana. Materiale generato da "
               "Sofia: da controllare sul libro.")
RIFERIMENTO = "Lambdin, "
ETICHETTA = "lambdin"
SPAZIO_GUID = "lambdin-it"
AVVISO = "⚠ da controllare su Lambdin"
RTL = True
CSS_LTR = """
.heb { direction: ltr; font-size: 44px; line-height: 1.5;
       font-family: "Gentium Plus", "SBL Greek", "Charis SIL", "Noto Serif", "Times New Roman", serif; }
.heb.piccolo { font-size: 34px; }
"""
CAMPI = ["Ebraico", "Traslitterazione", "Italiano", "Note", "Gruppo", "Lezione", "Riferimento"]

CSS = r"""
.card {
  font-family: "Iowan Old Style", "Palatino Linotype", Palatino, "Noto Serif", Georgia, serif;
  font-size: 19px; line-height: 1.45; text-align: center;
  color: #2b2620; background: #faf6ee; padding: 18px 14px 28px;
}
.chip {
  display: inline-block; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  font-size: 12px; letter-spacing: .06em; text-transform: uppercase;
  color: #8a6d3b; background: #f1e6cf; border-radius: 999px; padding: 3px 11px; margin-bottom: 18px;
}
.heb {
  font-family: "SBL Hebrew", "Ezra SIL", "Taamey Frank CLM", "Noto Serif Hebrew", "Frank Ruehl CLM",
               "Times New Roman", "David", "Noto Sans Hebrew", serif;
  direction: rtl; unicode-bidi: isolate; font-size: 56px; line-height: 1.7; color: #1d1a16;
}
.heb.piccolo { font-size: 40px; }
.tr { font-style: italic; font-size: 20px; color: #6b5f50; margin-top: 2px;
      font-family: "Gentium Plus", "Charis SIL", "Noto Serif", "Times New Roman", serif; }
.it { font-size: 24px; font-weight: 600; color: #1d1a16; margin: 14px auto 0; max-width: 32em; }
.domanda { font-size: 26px; font-weight: 600; margin: 8px auto 6px; max-width: 30em; }
.gruppo { font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; font-size: 13px;
          color: #8a7f70; margin-top: 4px; }
.note { font-size: 15px; color: #5d5446; background: #f3ecdf; border-left: 3px solid #c9a96a;
        text-align: left; max-width: 30em; margin: 16px auto 0; padding: 8px 12px; border-radius: 4px; }
.note .heb { font-size: 1.25em; line-height: 1.5; }
.rif { font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; font-size: 12px;
       color: #a39885; margin-top: 18px; }
hr#answer { border: 0; border-top: 1px solid #e2d6bf; margin: 18px auto; width: 60%; }

.nightMode .card, .night_mode .card, .card.nightMode, .card.night_mode {
  color: #ece4d6; background: #1f1c18;
}
.nightMode .heb, .night_mode .heb, .nightMode .it, .night_mode .it,
.nightMode .domanda, .night_mode .domanda { color: #f4ede1; }
.nightMode .tr, .night_mode .tr { color: #c9bca8; }
.nightMode .chip, .night_mode .chip { color: #e3c68f; background: #3a3127; }
.nightMode .note, .night_mode .note { color: #d8cdbb; background: #2b2620; border-left-color: #a8874c; }
.nightMode hr#answer, .night_mode hr#answer { border-top-color: #4a4035; }
"""

TESTA = '<div class="chip">Lezione {{Lezione}}</div>'
RIF = '<div class="rif">{{Riferimento}}</div>'
NOTE = '{{#Note}}<div class="note">{{Note}}</div>{{/Note}}'

T_HE_IT_Q = TESTA + '\n<div class="heb">{{Ebraico}}</div>'
T_HE_IT_A = (TESTA + '\n<div class="heb">{{Ebraico}}</div>\n<div class="tr">{{Traslitterazione}}</div>'
             '\n<hr id="answer">\n<div class="it">{{Italiano}}</div>'
             '\n{{#Gruppo}}<div class="gruppo">{{Gruppo}}</div>{{/Gruppo}}\n' + NOTE + '\n' + RIF)
T_IT_HE_Q = (TESTA + '\n<div class="domanda">{{Italiano}}</div>'
             '\n{{#Gruppo}}<div class="gruppo">{{Gruppo}}</div>{{/Gruppo}}')
T_IT_HE_A = (T_IT_HE_Q + '\n<hr id="answer">\n<div class="heb piccolo">{{Ebraico}}</div>'
             '\n<div class="tr">{{Traslitterazione}}</div>\n' + NOTE + '\n' + RIF)


MODELLO_D = "Studium · domanda d'esame"
CAMPI_D = ["Domanda", "Ebraico", "Risposta", "Note", "Tipo", "Lezione", "Riferimento"]
T_D_Q = ('<div class="chip">Lezione {{Lezione}} · {{Tipo}}</div>\n<div class="domanda">{{Domanda}}</div>'
         '\n{{#Ebraico}}<div class="heb">{{Ebraico}}</div>{{/Ebraico}}')
T_D_A = T_D_Q + '\n<hr id="answer">\n<div class="it">{{Risposta}}</div>\n' + NOTE + '\n' + RIF


def _id(*parti):
    """Id numerico stabile (positivo, < 2^53) da un testo."""
    return int(hashlib.sha1("|".join(map(str, parti)).encode()).hexdigest()[:13], 16)


def _guid(*parti):
    return hashlib.sha1("|".join(map(str, parti)).encode()).hexdigest()[:10]


def _csum(testo):
    return int(hashlib.sha1(testo.encode("utf-8")).hexdigest()[:8], 16)


def _ebraico_html(testo):
    """Le parti in ebraico dentro un testo latino (note) vanno in uno span RTL."""
    out, buf, heb = [], [], None
    for ch in testo:
        h = "֐" <= ch <= "׿" or "יִ" <= ch <= "ﭏ"
        neutro = ch in " ־"
        if heb is None:
            heb = h
        if h != heb and not (neutro and heb):
            out.append((heb, "".join(buf)))
            buf, heb = [], h
        buf.append(ch)
    if buf:
        out.append((heb, "".join(buf)))
    pezzi = []
    for is_heb, s in out:
        s_esc = html.escape(s, quote=False)
        if is_heb:
            spazio = s_esc[len(s_esc.rstrip()):]
            pezzi.append('<span class="heb" dir="rtl">' + s_esc.rstrip() + "</span>" + spazio)
        else:
            pezzi.append(s_esc)
    return "".join(pezzi)


def _corsivo(testo):
    """*parola* (Markdown) → <i>parola</i>, dopo l'escape."""
    import re
    return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", testo)


def deck_json(did, nome, ora, desc=""):
    return {"id": did, "name": nome, "desc": desc, "mod": ora, "usn": -1, "collapsed": False,
            "browserCollapsed": False, "newToday": [0, 0], "revToday": [0, 0], "lrnToday": [0, 0],
            "timeToday": [0, 0], "dyn": 0, "conf": 1, "extendNew": 10, "extendRev": 50}


DCONF = {"1": {"id": 1, "name": "Default", "mod": 0, "usn": 0, "maxTaken": 60, "autoplay": True, "timer": 0,
               "replayq": True, "dyn": False,
               "new": {"bury": True, "delays": [1, 10], "initialFactor": 2500, "ints": [1, 4, 7], "order": 1,
                       "perDay": 20, "separate": True},
               "rev": {"bury": True, "ease4": 1.3, "fuzz": 0.05, "ivlFct": 1, "maxIvl": 36500, "minSpace": 1,
                       "perDay": 200},
               "lapse": {"delays": [10], "leechAction": 0, "leechFails": 8, "minInt": 1, "mult": 0}}}

CONF = {"activeDecks": [1], "curDeck": 1, "newSpread": 0, "collapseTime": 1200, "timeLim": 0, "estTimes": True,
        "dueCounts": True, "curModel": None, "nextPos": 1, "sortType": "noteFld", "sortBackwards": False,
        "addToCur": True}

SCHEMA = """
CREATE TABLE col (id integer primary key, crt integer not null, mod integer not null, scm integer not null,
  ver integer not null, dty integer not null, usn integer not null, ls integer not null, conf text not null,
  models text not null, decks text not null, dconf text not null, tags text not null);
CREATE TABLE notes (id integer primary key, guid text not null, mid integer not null, mod integer not null,
  usn integer not null, tags text not null, flds text not null, sfld integer not null, csum integer not null,
  flags integer not null, data text not null);
CREATE TABLE cards (id integer primary key, nid integer not null, did integer not null, ord integer not null,
  mod integer not null, usn integer not null, type integer not null, queue integer not null, due integer not null,
  ivl integer not null, factor integer not null, reps integer not null, lapses integer not null,
  left integer not null, odue integer not null, odid integer not null, flags integer not null, data text not null);
CREATE TABLE revlog (id integer primary key, cid integer not null, usn integer not null, ease integer not null,
  ivl integer not null, lastIvl integer not null, factor integer not null, time integer not null,
  type integer not null);
CREATE TABLE graves (usn integer not null, oid integer not null, type integer not null);
CREATE INDEX ix_notes_usn on notes (usn);
CREATE INDEX ix_cards_usn on cards (usn);
CREATE INDEX ix_revlog_usn on revlog (usn);
CREATE INDEX ix_cards_nid on cards (nid);
CREATE INDEX ix_cards_sched on cards (did, queue, due);
CREATE INDEX ix_revlog_cid on revlog (cid);
CREATE INDEX ix_notes_csum on notes (csum);
"""


def costruisci(voci, uscita, domande=(), mazzo_domande=None):
    ora = int(time.time())
    domande = list(domande or [])
    radice_id = _id("deck", MAZZO)
    decks = {"1": deck_json(1, "Default", ora)}
    decks[str(radice_id)] = deck_json(radice_id, MAZZO, ora, DESCRIZIONE)
    lezioni = {}
    for v in voci:
        n = int(v["lezione"])
        if n not in lezioni:
            nome = f"{MAZZO}::Lezione {n:02d} — {v['paragrafo']}"
            did = _id("deck", nome.split(" — ")[0])
            lezioni[n] = did
            decks[str(did)] = deck_json(did, nome, ora, f"{RIFERIMENTO}{v['paragrafo']}, p. {v['pagina']}")

    modello = {
        "id": MODEL_ID, "name": MODELLO, "type": 0, "mod": ora, "usn": -1, "sortf": 0, "did": radice_id,
        "tmpls": [
            {"name": "Ebraico → italiano", "ord": 0, "qfmt": T_HE_IT_Q, "afmt": T_HE_IT_A, "did": None,
             "bqfmt": "", "bafmt": ""},
            {"name": "Italiano → ebraico", "ord": 1, "qfmt": T_IT_HE_Q, "afmt": T_IT_HE_A, "did": None,
             "bqfmt": "", "bafmt": ""},
        ],
        "flds": [{"name": c, "ord": i, "sticky": False, "rtl": RTL and c == "Ebraico", "font": "Times New Roman",
                  "size": 20, "media": []} for i, c in enumerate(CAMPI)],
        "css": CSS if RTL else CSS + CSS_LTR, "latexPre": "", "latexPost": "", "latexsvg": False,
        "req": [[0, "any", [0]], [1, "any", [2]]], "tags": [], "vers": [],
    }

    modelli = {str(MODEL_ID): modello}
    tipi = {}
    if domande:
        mazzo_d = mazzo_domande or (MAZZO + " · domande")
        mid_d = _id("modello", MODELLO_D)
        rad_d = _id("deck", mazzo_d)
        decks[str(rad_d)] = deck_json(rad_d, mazzo_d, ora, "Domande d'esame generate da Sofia: da controllare sulla fonte.")
        for d in domande:
            tp = d.get("tipo", "Varie").strip() or "Varie"
            if tp not in tipi:
                nome = f"{mazzo_d}::{tp}"
                tipi[tp] = _id("deck", nome)
                decks[str(tipi[tp])] = deck_json(tipi[tp], nome, ora)
        modelli[str(mid_d)] = {
            "id": mid_d, "name": MODELLO_D, "type": 0, "mod": ora, "usn": -1, "sortf": 0, "did": rad_d,
            "tmpls": [{"name": "Domanda → risposta", "ord": 0, "qfmt": T_D_Q, "afmt": T_D_A, "did": None,
                       "bqfmt": "", "bafmt": ""}],
            "flds": [{"name": c, "ord": i, "sticky": False, "rtl": RTL and c == "Ebraico", "font": "Times New Roman",
                      "size": 20, "media": []} for i, c in enumerate(CAMPI_D)],
            "css": CSS if RTL else CSS + CSS_LTR, "latexPre": "", "latexPost": "", "latexsvg": False,
            "req": [[0, "any", [0]]], "tags": [], "vers": [],
        }

    tmp = tempfile.mkdtemp()
    db = os.path.join(tmp, "collection.anki2")
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    conf = dict(CONF, curModel=str(MODEL_ID))
    con.execute("INSERT INTO col VALUES (1,?,?,?,11,0,0,0,?,?,?,?,?)",
                (ora - ora % 86400, ora * 1000, ora * 1000, json.dumps(conf),
                 json.dumps(modelli), json.dumps(decks), json.dumps(DCONF), "{}"))

    visti = set()
    for pos, v in enumerate(voci, start=1):
        n = int(v["lezione"])
        ebr = v["ebraico"].strip()
        chiave = (n, ebr, v["italiano"].strip())
        if chiave in visti:
            raise SystemExit(f"voce doppia: {chiave}")
        visti.add(chiave)
        note = v.get("note", "").strip()
        if v.get("dubbio"):
            note = (note + " — " if note else "") + AVVISO
        campi = [
            html.escape(ebr, quote=False),
            html.escape(v.get("traslitterazione", "").strip(), quote=False),
            _corsivo(html.escape(v["italiano"].strip(), quote=False)),
            _corsivo(_ebraico_html(note)),
            html.escape(v.get("gruppo", "").strip(), quote=False),
            str(n),
            f"{RIFERIMENTO}{v['paragrafo']}, p. {v['pagina']}",
        ]
        nid = ora * 1000 + pos
        tags = f" {ETICHETTA} {ETICHETTA}::lezione_{n:02d} " + (" da_controllare " if v.get("dubbio") else "")
        con.execute("INSERT INTO notes VALUES (?,?,?,?,-1,?,?,?,?,0,'')",
                    (nid, _guid(SPAZIO_GUID, n, ebr, v["italiano"].strip()), MODEL_ID, ora, tags.strip() and
                     " " + " ".join(tags.split()) + " ", "\x1f".join(campi), ebr, _csum(ebr)))
        for ordn in (0, 1):
            con.execute("INSERT INTO cards VALUES (?,?,?,?,?,-1,0,0,?,0,0,0,0,0,0,0,0,'')",
                        (nid * 10 + ordn, nid, lezioni[n], ordn, ora, pos))
    base = len(voci)
    visti_d = set()
    for pos, d in enumerate(domande, start=1):
        n = int(d["lezione"])
        tp = d.get("tipo", "Varie").strip() or "Varie"
        dom, ebr, ris = d["domanda"].strip(), d.get("ebraico", "").strip(), d["risposta"].strip()
        chiave = (n, tp, dom, ebr)
        if chiave in visti_d:
            raise SystemExit(f"domanda doppia: {chiave}")
        visti_d.add(chiave)
        note = d.get("note", "").strip()
        if d.get("dubbio"):
            note = (note + " — " if note else "") + AVVISO
        rif = f"{RIFERIMENTO}{d.get('paragrafo', '')}" + (f", p. {d['pagina']}" if d.get("pagina") else "")
        campi = [_corsivo(_ebraico_html(dom)), html.escape(ebr, quote=False), _corsivo(_ebraico_html(ris)),
                 _corsivo(_ebraico_html(note)), html.escape(tp, quote=False), str(n), rif.strip(", ")]
        nid = ora * 1000 + base + pos
        etich = "".join(c for c in tp.lower() if c.isalnum())
        tags = f" esonero esonero::lezione_{n:02d} esonero::{etich} " + ("da_controllare " if d.get("dubbio") else "")
        con.execute("INSERT INTO notes VALUES (?,?,?,?,-1,?,?,?,?,0,'')",
                    (nid, _guid(SPAZIO_GUID, "domanda", n, tp, dom, ebr), mid_d, ora, " " + " ".join(tags.split()) + " ",
                     "\x1f".join(campi), dom, _csum(dom)))
        con.execute("INSERT INTO cards VALUES (?,?,?,?,?,-1,0,0,?,0,0,0,0,0,0,0,0,'')",
                    (nid * 10, nid, tipi[tp], 0, ora, base + pos))
    con.commit()
    con.close()

    with zipfile.ZipFile(uscita, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(db, "collection.anki2")
        z.writestr("media", "{}")
    os.remove(db)
    os.rmdir(tmp)
    per_tipo = {tp: sum(1 for d in domande if (d.get("tipo", "Varie").strip() or "Varie") == tp) for tp in tipi}
    return len(voci), {n: sum(1 for v in voci if int(v["lezione"]) == n) for n in sorted(lezioni)}, per_tipo


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        dati = json.load(f)
    if isinstance(dati, dict):                      # mazzo descritto nel JSON (di serie: Lambdin, come nella prima versione)
        if dati.get("mazzo") and dati["mazzo"] != MAZZO:
            MAZZO = dati["mazzo"]
            MODELLO = MAZZO + " · vocabolario"
            MODEL_ID = _id("modello", MODELLO)
            ETICHETTA = dati.get("etichetta") or "".join(c for c in MAZZO.lower() if c.isalnum())[:24] or "studium"
            SPAZIO_GUID = ETICHETTA
            DESCRIZIONE = dati.get("descrizione") or "Materiale generato da Sofia: da controllare sulla fonte."
            RIFERIMENTO = dati.get("riferimento", "")
            AVVISO = "⚠ da controllare sulla fonte"
        RTL = (dati.get("lingua") or "ebraico").lower().startswith("ebr")
        domande, mazzo_d = dati.get("domande") or [], dati.get("mazzo_domande")
        dati = dati.get("voci") or []
    else:
        domande, mazzo_d = [], None
    tot, per, per_tipo = costruisci(dati, sys.argv[2], domande, mazzo_d)
    print("voci:", tot, "· carte:", tot * 2, "· per lezione:", per)
    if domande:
        print("domande:", len(domande), "· carte:", len(domande), "· per tipo:", per_tipo)
