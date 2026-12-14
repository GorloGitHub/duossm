"""Partea care salvează datele și scrie contractul .docx (fără interfață)."""

import datetime
import json
import re
from pathlib import Path

from docxtpl import DocxTemplate

RADACINA = Path(__file__).resolve().parent
SABLON = RADACINA / "sabloane" / "contract_servicii.docx"
DOSAR_DATE = RADACINA / "date"
DOSAR_CLIENTI = DOSAR_DATE / "clienti"
DOSAR_CONTRACTE = RADACINA / "contracte"
FISIER_FIRMA_MEA = DOSAR_DATE / "firma_mea.json"
FISIER_SETARI = DOSAR_DATE / "setari.json"

# Datele Duo SSM. Le schimbi din aplicație, tab-ul „Datele mele”.
# Se salvează în date/firma_mea.json (fișierul nu se urcă pe GitHub).
FIRMA_MEA_IMPLICIT = {
    "denumire": "CONCEPT DUO SSM CONSULTING SRL",
    "cui": "[CUI]",
    "reg_com": "[NR. REG. COM.]",
    "adresa": "[ADRESĂ]",
    "reprezentant": "[NUME ADMINISTRATOR]",
    "functie": "Administrator",
    "iban": "[IBAN]",
    "banca": "[BANCA]",
    "telefon": "[TELEFON]",
    "email": "[EMAIL]",
    "abilitare": "[NR. CERTIFICAT ABILITARE]",
    "platitor_tva": False,
}

SERVICII = [
    ("ssm", "SSM: securitate și sănătate în muncă"),
    ("psi", "PSI: prevenirea și stingerea incendiilor"),
    ("evaluare", "Evaluarea riscurilor de accidentare și îmbolnăvire profesională"),
    ("cercetare", "Cercetarea accidentelor de muncă"),
]


def _citeste_json(fisier, implicit):
    try:
        return {**implicit, **json.loads(fisier.read_text(encoding="utf-8"))}
    except (FileNotFoundError, json.JSONDecodeError):
        return dict(implicit)


def _scrie_json(fisier, date):
    fisier.parent.mkdir(parents=True, exist_ok=True)
    fisier.write_text(json.dumps(date, ensure_ascii=False, indent=2), encoding="utf-8")


def incarca_firma_mea():
    return _citeste_json(FISIER_FIRMA_MEA, FIRMA_MEA_IMPLICIT)


def salveaza_firma_mea(date):
    _scrie_json(FISIER_FIRMA_MEA, date)


def placeholdere_ramase(date):
    """Câmpurile care au încă text de forma [CEVA]."""
    return [cheie for cheie, val in date.items() if isinstance(val, str) and re.fullmatch(r"\[.*\]", val.strip())]


def urmatorul_numar():
    setari = _citeste_json(FISIER_SETARI, {"ultimul_numar": 0})
    return int(setari["ultimul_numar"]) + 1


def marcheaza_numar_folosit(numar):
    setari = _citeste_json(FISIER_SETARI, {"ultimul_numar": 0})
    try:
        numar = int(numar)
    except (TypeError, ValueError):
        return  # numărul a fost scris de mână, de ex. „12A”: nu atingem contorul
    if numar > int(setari["ultimul_numar"]):
        setari["ultimul_numar"] = numar
        _scrie_json(FISIER_SETARI, setari)


def nume_fisier_sigur(text):
    text = re.sub(r'[<>:"/\\|?*\n\r\t]', "", text).strip()
    return re.sub(r"\s+", "_", text)[:60] or "client"


def fisier_client(client):
    return DOSAR_CLIENTI / f"{nume_fisier_sigur(client.get('cui', ''))}_{nume_fisier_sigur(client.get('denumire', ''))}.json"


def salveaza_client(date_client):
    """Salvează tot ce ai completat pentru un client, ca să îl redeschizi mai târziu."""
    date_client = dict(date_client, actualizat=datetime.datetime.now().isoformat(timespec="seconds"))
    fisier = fisier_client(date_client.get("client", {}))
    _scrie_json(fisier, date_client)
    return fisier


def incarca_client(fisier):
    return json.loads(Path(fisier).read_text(encoding="utf-8"))


def genereaza_contract(firma_mea, client, servicii, contract, puncte_lucru):
    """Scrie contractul .docx și întoarce calea fișierului."""
    tva_text = " plus TVA" if firma_mea.get("platitor_tva") else " (Prestatorul nu este plătitor de TVA)"
    context = {
        "prestator": firma_mea,
        "client": client,
        "servicii": servicii,
        "servicii_lista": [eticheta for cheie, eticheta in SERVICII if servicii.get(cheie)],
        "puncte_lucru": [p.strip() for p in puncte_lucru if p.strip()],
        "contract": dict(contract, tva_text=tva_text),
    }
    sablon = DocxTemplate(SABLON)
    sablon.render(context, autoescape=True)

    DOSAR_CONTRACTE.mkdir(parents=True, exist_ok=True)
    nume = f"Contract_{nume_fisier_sigur(str(contract['numar']))}_{nume_fisier_sigur(client['denumire'])}.docx"
    destinatie = DOSAR_CONTRACTE / nume
    sablon.save(destinatie)
    marcheaza_numar_folosit(contract["numar"])
    return destinatie
