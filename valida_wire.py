#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Paolo Ungari and contributors
# SPDX-License-Identifier: Apache-2.0
"""Controllo deterministico del formato Eiraman Wire (registro `_dialetto/wire.json`).

Uso: python3 valida_wire.py <messaggio.wire> [...]   (dalla cartella _strumenti/ del registro)
Esce con 1 se un messaggio non rispetta il formato: un messaggio respinto non si consegna (Guida §12)."""
import json, os, re, sys

__version__ = "0.5.0"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def carica():
    return json.load(open(os.path.join(BASE, "_dialetto", "wire.json"), encoding="utf-8"))

def check(testo, W):
    err = []; righe = testo.rstrip("\n").split("\n")
    if not righe or not re.match(W["intestazione"], righe[0]): err.append("intestazione non valida")
    if len(testo) > W["limiti"]["messaggio_caratteri"]: err.append(f"messaggio oltre {W['limiti']['messaggio_caratteri']} caratteri")
    ordine = []
    for i, r in enumerate(righe[1:], 2):
        m = re.match(r"^([A-Z]+): (.+)$", r)
        if not m: err.append(f"riga {i}: non è un campo «CHIAVE: valore»"); continue
        k, v = m.groups()
        if k not in W["campi"]: err.append(f"riga {i}: campo «{k}» non ammesso"); continue
        ordine.append(k)
        if len(v) > W["limiti"]["campo_caratteri"]: err.append(f"riga {i}: campo {k} oltre {W['limiti']['campo_caratteri']} caratteri")
        if k == "VRD" and v.split()[0] not in W["verdetti"]: err.append(f"riga {i}: verdetto «{v.split()[0]}» non ammesso")
        if k == "DX" and v.split()[0] not in W["diagnosi"]: err.append(f"riga {i}: diagnosi «{v.split()[0]}» non ammessa")
        senza_codice = re.sub(r"`[^`]*`", "", v)
        for s in sorted(W["simboli_vietati"], key=len, reverse=True):
            if s in ("!", "!!"):
                if re.search(r"(^|\s)!{1,2}(?=\s|\w)", senza_codice): err.append(f"riga {i}: simbolo «!» o «!!» vietato: scrivi obblighi e divieti nei campi MUST e NEVER"); break
            elif s in senza_codice: err.append(f"riga {i}: simbolo «{s}» vietato"); break
    if ordine != sorted(ordine, key=W["campi"].index): err.append("campi fuori ordine")
    if len(ordine) != len(set(ordine)): err.append("campo ripetuto")
    return err

def main(a):
    if a == ["--version"]: print(f"valida_wire.py {__version__}"); return 0
    W = carica(); bad = 0
    for f in a:
        e = check(open(f, encoding="utf-8").read(), W)
        print(("OK   " if not e else "NO   ") + f)
        for x in e: print("     - " + x)
        bad += bool(e)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
