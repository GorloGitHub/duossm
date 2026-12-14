"""Căutare firmă după CUI în registrul public ANAF (fără cont, fără cheie).

Serviciul folosit: https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva
Regula ANAF: maximum 1 cerere pe secundă. Aplicația face o singură cerere
la fiecare apăsare a butonului „Caută la ANAF”.

ANAF NU dă numele administratorului și nici numărul de angajați:
pe acestea le iei din certificatul ONRC și din extrasul REVISAL.
"""

import datetime
import json
import urllib.error
import urllib.request

URL_ANAF = "https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva"


def curata_cui(text):
    """Scoate „RO”, spațiile și punctele: „RO 123.456” -> „123456”."""
    text = (text or "").upper().replace("RO", "")
    return "".join(c for c in text if c.isdigit())


def cui_valid(cui):
    """Verifică cifra de control a unui CUI românesc."""
    cui = curata_cui(cui)
    if not (2 <= len(cui) <= 10):
        return False
    cheie = "753217532"
    corp, control = cui[:-1].rjust(9, "0"), int(cui[-1])
    suma = sum(int(a) * int(b) for a, b in zip(corp, cheie))
    rest = (suma * 10) % 11
    return (0 if rest == 10 else rest) == control


class EroareAnaf(Exception):
    pass


def cauta_firma(cui, timeout=15):
    """Întoarce un dicționar cu datele firmei sau ridică EroareAnaf."""
    cui = curata_cui(cui)
    if not cui_valid(cui):
        raise EroareAnaf("CUI-ul nu pare corect (cifra de control nu se potrivește).")

    corp = json.dumps([{"cui": int(cui), "data": datetime.date.today().isoformat()}]).encode()
    cerere = urllib.request.Request(
        URL_ANAF,
        data=corp,
        headers={"Content-Type": "application/json", "User-Agent": "DuoSSM-Contracte/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(cerere, timeout=timeout) as raspuns:
            date = json.loads(raspuns.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise EroareAnaf(f"ANAF a răspuns cu eroarea {e.code}. Încearcă din nou peste câteva secunde.")
    except (urllib.error.URLError, TimeoutError):
        raise EroareAnaf("Nu am putut contacta ANAF. Verifică internetul sau încearcă mai târziu.")
    except json.JSONDecodeError:
        raise EroareAnaf("ANAF a trimis un răspuns pe care nu îl pot citi.")

    return interpreteaza_raspuns(date, cui)


def interpreteaza_raspuns(date, cui=""):
    gasite = date.get("found") or []
    if not gasite:
        raise EroareAnaf(f"ANAF nu are nicio firmă cu CUI {cui}.")

    firma = gasite[0]
    generale = firma.get("date_generale", {})
    sediu = firma.get("adresa_sediu_social", {}) or {}
    tva = firma.get("inregistrare_scop_Tva", {}) or {}
    inactiv = firma.get("stare_inactiv", {}) or {}

    adresa = (generale.get("adresa") or "").strip()
    if not adresa and sediu:
        bucati = [
            sediu.get("sdenumire_Strada"),
            ("nr. " + sediu["snumar_Strada"]) if sediu.get("snumar_Strada") else "",
            sediu.get("sdetalii_Adresa"),
            sediu.get("sdenumire_Localitate"),
            sediu.get("sdenumire_Judet"),
        ]
        adresa = ", ".join(b.strip() for b in bucati if b and b.strip())

    return {
        "denumire": (generale.get("denumire") or "").strip(),
        "cui": str(generale.get("cui") or cui),
        "platitor_tva": bool(tva.get("scpTVA")),
        "reg_com": (generale.get("nrRegCom") or "").strip(),
        "adresa": adresa,
        "telefon": (generale.get("telefon") or "").strip(),
        "cod_caen": str(generale.get("cod_CAEN") or "").strip(),
        "inactiv": bool(inactiv.get("statusInactivi")),
        "radiata": bool(inactiv.get("dataRadiere")),
        "stare": (generale.get("stare_inregistrare") or "").strip(),
    }


if __name__ == "__main__":
    import sys

    print(json.dumps(cauta_firma(sys.argv[1]), ensure_ascii=False, indent=2))
