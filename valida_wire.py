#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Paolo Ungari and contributors
# SPDX-License-Identifier: Apache-2.0
"""Controllo deterministico del formato Eiraman Wire (registro `_dialetto/wire.json`).

Uso: python3 valida_wire.py <messaggio.wire> [...]
Il registro si trova accanto allo strumento (cartella `_strumenti/` del registro: `../_dialetto/wire.json`), oppure nel
kit di un progetto (`tools/` accanto a `role-profiles/`: `../role-profiles/_dialetto/wire.json`), oppure nel registro che contiene `controllore/tools/`
(`../../_dialetto/wire.json`), oppure dal percorso della variabile EIRAMAN_WIRE. È la stessa forma che applica l'hook `registra_agente.py`.
Esce con 1 se un messaggio non rispetta il formato: un messaggio respinto non si consegna (Guida §12)."""
import json, os, re, sys

__version__ = "0.6.2"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def percorso_wire():
    for p in (os.environ.get("EIRAMAN_WIRE"), os.path.join(BASE, "_dialetto", "wire.json"),
              os.path.join(BASE, "role-profiles", "_dialetto", "wire.json"),
              os.path.join(BASE, "..", "_dialetto", "wire.json")):
        if p and os.path.isfile(p): return p
    return None

def carica():
    p = percorso_wire()
    if not p: raise FileNotFoundError("wire.json non trovato (cercato in _dialetto/ e in role-profiles/_dialetto/)")
    return json.load(open(p, encoding="utf-8"))

def libero(v):
    """Il valore senza codice (`…`) e senza parole citate («…», "…"): lì i controlli sui simboli non guardano."""
    return re.sub(r"`[^`]*`|\"[^\"]*\"|«[^»]*»", "", v)

def intestazione(testo, W):
    righe = testo.strip("\n").split("\n")
    return re.match(W["intestazione"], righe[0]) if righe else None

def check(testo, W):
    err = []; righe = testo.rstrip("\n").split("\n")
    m = re.match(W["intestazione"], righe[0]) if righe else None
    if not m: err.append("intestazione non valida")
    elif W.get("mittenti") and m.group("da") not in W["mittenti"]:
        err.append("mittente «%s» non ammesso: %s" % (m.group("da"), " o ".join(W["mittenti"])))
    if len(testo) > W["limiti"]["messaggio_caratteri"]: err.append(f"messaggio oltre {W['limiti']['messaggio_caratteri']} caratteri")
    ordine = []
    for i, r in enumerate(righe[1:], 2):
        c = re.match(r"^([A-Z]+): (.+)$", r)
        if not c: err.append(f"riga {i}: non è un campo «CHIAVE: valore»"); continue
        k, v = c.groups()
        if k not in W["campi"]: err.append(f"riga {i}: campo «{k}» non ammesso"); continue
        ordine.append(k)
        lim = W["limiti"].get("campo_caratteri_" + k, W["limiti"]["campo_caratteri"])     # IN può essere più lungo: tutti i file che servono al ruolo (CR-037)
        if len(v) > lim: err.append(f"riga {i}: campo {k} oltre {lim} caratteri")
        if k == "VRD" and v.split()[0] not in W["verdetti"]: err.append(f"riga {i}: verdetto «{v.split()[0]}» non ammesso")
        if k == "DX" and v.split()[0] not in W["diagnosi"]: err.append(f"riga {i}: diagnosi «{v.split()[0]}» non ammessa")
        senza = libero(v)
        for s in sorted(W["simboli_vietati"], key=len, reverse=True):
            if s in ("!", "!!"):
                if re.search(r"!{1,2}(?=\s|\w|$)", senza) and "!=" not in senza: err.append(f"riga {i}: simbolo «!» o «!!» vietato: scrivi obblighi e divieti nei campi MUST e NEVER"); break
            elif s in senza: err.append(f"riga {i}: simbolo «{s}» vietato"); break
    if ordine != sorted(ordine, key=W["campi"].index): err.append("campi fuori ordine: " + " ".join(W["campi"]))
    if len(ordine) != len(set(ordine)): err.append("campo ripetuto: un campo una sola volta, più elementi separati da « ; » e numerati")
    return err

def main(a):
    if a == ["--version"]: print(f"valida_wire.py {__version__}"); return 0
    try: W = carica()
    except FileNotFoundError as ex: print(ex, file=sys.stderr); return 2
    bad = 0
    for f in a:
        e = check(open(f, encoding="utf-8").read(), W)
        print(("OK   " if not e else "NO   ") + f)
        for x in e: print("     - " + x)
        bad += bool(e)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
