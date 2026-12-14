# Duo SSM · Contracte

Aplicație mică pentru calculator (Windows): completezi datele clientului, bifezi serviciile,
pui prețul și primești contractul gata făcut, în Word (.docx).

- Caută firma după **CUI** direct la ANAF (denumire, adresă, nr. Reg. Com.), gratuit, fără cont.
- **Administratorul** și **numărul de angajați** le iei din certificatul ONRC și din extrasul REVISAL
  trimise de client (ANAF nu le are).
- Numerotează contractele automat (1, 2, 3…), dar poți scrie și alt număr.
- Salvează fiecare client, ca să îl redeschizi la un act adițional sau la reînnoire.

> **Important:** contractul din `sabloane/contract_servicii.docx` este un **model de pornire**.
> Citește-l și dă-l unui jurist înainte să îl folosești cu clienți. Dacă ai deja contractul tău,
> vezi mai jos cum îl pui în locul modelului.

## Instalare pe Windows (o singură dată)

1. Instalează Python de pe <https://www.python.org/downloads/> (butonul galben „Download Python”).
   La instalare lasă bifate opțiunile implicite.
2. Ia folderul `aplicatie-contracte` pe calculator: pe GitHub, butonul verde **Code → Download ZIP**,
   dezarhivezi și copiezi folderul `aplicatie-contracte` unde vrei (de ex. în Documente).
3. În folder, dublu-clic pe **`instaleaza.bat`**. Așteaptă mesajul „Gata!”.

## Folosire

1. Dublu-clic pe **`porneste.bat`**.
2. Prima dată: tab-ul **Datele mele (Duo SSM)** → completezi CUI, adresă, IBAN, administrator,
   numărul certificatului de abilitare → **Salvează datele mele**.
3. Pentru fiecare client:
   - tab **1. Client**: scrii CUI-ul → **Caută la ANAF** → verifici și completezi administratorul,
     numărul de angajați și punctele de lucru;
   - tab **2. Servicii și preț**: bifezi serviciile, scrii prețul lunar;
   - **Generează contractul**. Fișierul apare în folderul `contracte`.

Datele se păstrează doar pe calculatorul tău:

| Folder | Ce conține |
|---|---|
| `date/firma_mea.json` | datele Duo SSM |
| `date/clienti/` | câte un fișier pentru fiecare client |
| `date/setari.json` | ultimul număr de contract folosit |
| `contracte/` | contractele generate (.docx) |

Folderele `date` și `contracte` **nu se urcă pe GitHub** (sunt în `.gitignore`), pentru că repo-ul site-ului e public.
Fă-le copie de siguranță (de ex. în Google Drive sau OneDrive).

## Cum folosești contractul tău

Deschizi `sabloane/contract_servicii.docx` în Word (sau îți pui contractul tău cu același nume)
și scrii câmpurile de mai jos acolo unde vrei să apară datele. Acoladele se scriu exact așa.

| Scrii în Word | Apare |
|---|---|
| `{{ contract.numar }}`, `{{ contract.data }}` | numărul și data contractului |
| `{{ contract.data_inceput }}`, `{{ contract.durata }}` | de când începe, pe cât timp |
| `{{ contract.tarif }}`, `{{ contract.tva_text }}` | prețul lunar și mențiunea despre TVA |
| `{{ contract.termen_plata }}`, `{{ contract.vizite }}` | zile de plată, cât de des mergi la client |
| `{{ client.denumire }}`, `{{ client.cui }}`, `{{ client.reg_com }}`, `{{ client.adresa }}` | datele firmei client |
| `{{ client.reprezentant }}`, `{{ client.functie }}`, `{{ client.nr_angajati }}` | administrator, funcția, nr. angajați |
| `{{ client.telefon }}`, `{{ client.email }}`, `{{ client.iban }}`, `{{ client.banca }}` | contact client |
| `{{ prestator.denumire }}`, `{{ prestator.cui }}`, `{{ prestator.adresa }}` … | datele Duo SSM (aceleași nume ca la client, plus `{{ prestator.abilitare }}`) |

Paragrafe care apar doar dacă e bifat serviciul (fiecare etichetă pe rândul ei):

```
{%p if servicii.ssm %}
Textul despre SSM…
{%p endif %}
```

La fel cu `servicii.psi`, `servicii.evaluare`, `servicii.cercetare`.
Lista punctelor de lucru:

```
{%p for punct in puncte_lucru %}
• {{ punct }}
{%p endfor %}
```

Sfat: scrie fiecare câmp dintr-o bucată (nu îl formata pe jumătate bold), altfel Word îl poate „rupe” și nu se mai completează.

Dacă vrei să refaci modelul inițial: `py creeaza_sablon.py`.

## Probleme frecvente

- **„py” nu este recunoscut**: Python nu e instalat; reia pasul 1 din instalare.
- **ANAF nu răspunde**: serviciul ANAF mai cade uneori; completezi de mână sau încerci peste câteva minute.
  ANAF permite maximum o căutare pe secundă.
- **„Fișier deschis”**: contractul cu același nume e deschis în Word; închide-l și generează din nou.
