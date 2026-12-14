"""Creează modelul de contract sabloane/contract_servicii.docx.

Rulezi acest script doar dacă vrei să refaci modelul de la zero.
Pentru modificări de text e mai simplu să deschizi direct
sabloane/contract_servicii.docx în Word și să îl editezi acolo
(vezi README.md, secțiunea „Cum folosești contractul tău”).

Câmpurile dintre acolade, de ex. {{ client.denumire }}, sunt completate
de aplicație. Liniile cu {%p ... %} sunt condiții: paragraful dintre
{%p if servicii.ssm %} și {%p endif %} apare doar dacă ai bifat SSM.
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

DESTINATIE = Path(__file__).parent / "sabloane" / "contract_servicii.docx"
ALBASTRU = RGBColor(0x0F, 0x2B, 0x4C)

doc = Document()
for sectiune in doc.sections:
    sectiune.top_margin = sectiune.bottom_margin = Cm(2)
    sectiune.left_margin = sectiune.right_margin = Cm(2.2)

stil = doc.styles["Normal"]
stil.font.name = "Calibri"
stil.font.size = Pt(11)
stil.paragraph_format.space_after = Pt(4)
stil.paragraph_format.line_spacing = 1.1


def p(text="", bold=False, align=None, size=None, color=None, after=None):
    par = doc.add_paragraph()
    if text:
        run = par.add_run(text)
        run.bold = bold
        if size:
            run.font.size = Pt(size)
        if color:
            run.font.color.rgb = color
    if align:
        par.alignment = align
    if after is not None:
        par.paragraph_format.space_after = Pt(after)
    return par


def eticheta(label, text):
    """Paragraf de forma „Etichetă: text”, cu eticheta îngroșată."""
    par = doc.add_paragraph()
    par.add_run(label).bold = True
    par.add_run(text)
    return par


def capitol(titlu):
    par = p(titlu, bold=True, color=ALBASTRU, size=12)
    par.paragraph_format.space_before = Pt(10)
    par.paragraph_format.keep_with_next = True


def tag(text):
    """Paragraf care conține doar o etichetă {%p ... %}; dispare din contract."""
    doc.add_paragraph(text)


# ---------------------------------------------------------------- Antet
p("CONTRACT DE PRESTĂRI SERVICII", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=15, color=ALBASTRU, after=0)
p("în domeniul securității și sănătății în muncă și al situațiilor de urgență",
  align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
p("Nr. {{ contract.numar }} din {{ contract.data }}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)

# ---------------------------------------------------------------- 1. Părțile
capitol("1. PĂRȚILE CONTRACTANTE")
p("{{ prestator.denumire }}, cu sediul în {{ prestator.adresa }}, înregistrată la Registrul Comerțului "
  "sub nr. {{ prestator.reg_com }}, CUI {{ prestator.cui }}, cont IBAN {{ prestator.iban }} "
  "deschis la {{ prestator.banca }}, telefon {{ prestator.telefon }}, e-mail {{ prestator.email }}, "
  "{% if prestator.abilitare %}abilitată ca serviciu extern de prevenire și protecție prin certificatul "
  "nr. {{ prestator.abilitare }}, {% endif %}"
  "reprezentată prin {{ prestator.reprezentant }}, în calitate de {{ prestator.functie }}, "
  "denumită în continuare PRESTATOR,")
p("și")
p("{{ client.denumire }}, cu sediul în {{ client.adresa }}, înregistrată la Registrul Comerțului "
  "sub nr. {{ client.reg_com }}, CUI {{ client.cui }}{% if client.iban %}, cont IBAN {{ client.iban }}"
  "{% if client.banca %} deschis la {{ client.banca }}{% endif %}{% endif %}"
  "{% if client.telefon %}, telefon {{ client.telefon }}{% endif %}"
  "{% if client.email %}, e-mail {{ client.email }}{% endif %}, "
  "reprezentată prin {{ client.reprezentant }}, în calitate de {{ client.functie }}, "
  "denumită în continuare BENEFICIAR,")
p("au convenit încheierea prezentului contract, în următoarele condiții:")

# ---------------------------------------------------------------- 2. Obiectul
capitol("2. OBIECTUL CONTRACTULUI")
p("2.1. Prestatorul asigură pentru Beneficiar următoarele servicii:")
tag("{%p if servicii.ssm %}")
eticheta("• Securitate și sănătate în muncă (SSM), ",
         "ca serviciu extern de prevenire și protecție, conform art. 8 din Legea nr. 319/2006 și "
         "HG nr. 1425/2006: întocmirea și actualizarea documentației SSM, elaborarea instrucțiunilor proprii, "
         "tematicile și organizarea instruirii lucrătorilor (introductiv-generală, la locul de muncă și periodică), "
         "fișele individuale de instruire, planul de prevenire și protecție, asistență la controalele ITM.")
tag("{%p endif %}")
tag("{%p if servicii.psi %}")
eticheta("• Prevenirea și stingerea incendiilor (PSI), ",
         "conform Legii nr. 307/2006: întocmirea documentației PSI, instruirea personalului în domeniul "
         "situațiilor de urgență, verificarea măsurilor de apărare împotriva incendiilor, "
         "asistență la controalele ISU.")
tag("{%p endif %}")
tag("{%p if servicii.evaluare %}")
eticheta("• Evaluarea riscurilor de accidentare și îmbolnăvire profesională ",
         "pentru toate locurile de muncă ale Beneficiarului și actualizarea ei ori de câte ori se schimbă "
         "condițiile de muncă.")
tag("{%p endif %}")
tag("{%p if servicii.cercetare %}")
eticheta("• Cercetarea evenimentelor ",
         "(accidente de muncă și incidente), în condițiile Legii nr. 319/2006 și ale HG nr. 1425/2006, "
         "inclusiv întocmirea dosarului de cercetare.")
tag("{%p endif %}")
p("2.2. Serviciile se prestează pentru {{ client.nr_angajati }} lucrători, la sediul Beneficiarului"
  "{% if puncte_lucru %} și la următoarele puncte de lucru:{% else %}.{% endif %}")
tag("{%p for punct in puncte_lucru %}")
p("    • {{ punct }}")
tag("{%p endfor %}")
p("2.3. Prestatorul se deplasează la Beneficiar {{ contract.vizite }}, precum și ori de câte ori situația o impune "
  "(control al autorităților, eveniment, angajare de personal nou).")
tag("{%p if contract.observatii %}")
p("2.4. {{ contract.observatii }}")
tag("{%p endif %}")

# ---------------------------------------------------------------- 3. Durata
capitol("3. DURATA CONTRACTULUI")
p("3.1. Contractul intră în vigoare la data de {{ contract.data_inceput }} și se încheie pe o perioadă de "
  "{{ contract.durata }}.")
p("3.2. Dacă niciuna dintre părți nu comunică în scris, cu cel puțin 30 de zile înainte de expirare, "
  "intenția de a nu-l prelungi, contractul se prelungește automat pentru încă o perioadă egală.")

# ---------------------------------------------------------------- 4. Prețul
capitol("4. PREȚUL ȘI MODALITATEA DE PLATĂ")
p("4.1. Prețul serviciilor este de {{ contract.tarif }} lei pe lună{{ contract.tva_text }}.")
p("4.2. Prestatorul emite factura lunar, iar Beneficiarul o achită în termen de {{ contract.termen_plata }} zile "
  "de la primire, prin transfer bancar în contul Prestatorului.")
p("4.3. Serviciile care nu sunt prevăzute la art. 2 se ofertează și se facturează separat, numai cu acordul "
  "scris al Beneficiarului.")

# ---------------------------------------------------------------- 5. Obligații prestator
capitol("5. OBLIGAȚIILE PRESTATORULUI")
for nr, text in enumerate([
    "să presteze serviciile prevăzute la art. 2 cu personal care are pregătirea cerută de lege;",
    "să întocmească și să țină la zi documentația aferentă serviciilor contractate;",
    "să organizeze instruirea lucrătorilor la termenele stabilite și să completeze fișele de instruire;",
    "să informeze Beneficiarul, în scris, despre neconformitățile constatate și măsurile necesare;",
    "să asiste Beneficiarul la controalele autorităților (ITM, ISU) pe domeniile contractate;",
    "să păstreze confidențialitatea informațiilor primite de la Beneficiar.",
], start=1):
    p(f"5.{nr}. Prestatorul se obligă {text}")

# ---------------------------------------------------------------- 6. Obligații beneficiar
capitol("6. OBLIGAȚIILE BENEFICIARULUI")
for nr, text in enumerate([
    "să pună la dispoziția Prestatorului informațiile și documentele necesare (lista lucrătorilor și a "
    "funcțiilor, locurile de muncă, echipamentele folosite);",
    "să anunțe Prestatorul, în cel mult 5 zile lucrătoare, despre angajările noi, schimbările de "
    "activitate, de echipamente sau de puncte de lucru;",
    "să anunțe Prestatorul imediat după producerea oricărui eveniment (accident, incident, incendiu);",
    "să asigure participarea lucrătorilor la instruiri și să semneze documentele întocmite;",
    "să aplice măsurile de prevenire și protecție stabilite;",
    "să plătească prețul serviciilor la termenul convenit.",
], start=1):
    p(f"6.{nr}. Beneficiarul se obligă {text}")
p("6.7. Potrivit Legii nr. 319/2006, apelarea la servicii externe de prevenire și protecție nu exonerează "
  "angajatorul de responsabilitățile sale în domeniul securității și sănătății în muncă.")

# ---------------------------------------------------------------- 7. Confidențialitate
capitol("7. CONFIDENȚIALITATE ȘI PROTECȚIA DATELOR")
p("7.1. Părțile păstrează confidențialitatea informațiilor primite în executarea contractului, pe toată durata "
  "acestuia și după încetarea lui.")
p("7.2. Prestatorul prelucrează datele personale ale lucrătorilor Beneficiarului numai pentru executarea "
  "contractului și pentru îndeplinirea obligațiilor legale în domeniul SSM și PSI, cu respectarea "
  "Regulamentului (UE) 2016/679 (GDPR).")

# ---------------------------------------------------------------- 8. Încetare
capitol("8. ÎNCETAREA CONTRACTULUI")
p("8.1. Contractul încetează: la expirarea duratei, dacă nu se prelungește; prin acordul părților; "
  "prin denunțare unilaterală, cu un preaviz scris de 30 de zile; prin reziliere, dacă una dintre părți "
  "nu își îndeplinește obligațiile și nu remediază situația în 15 zile de la notificare.")
p("8.2. La încetarea contractului, Prestatorul predă Beneficiarului documentația întocmită, pe bază de "
  "proces-verbal.")

# ---------------------------------------------------------------- 9. Forța majoră
capitol("9. FORȚA MAJORĂ")
p("9.1. Forța majoră, constatată în condițiile legii, exonerează de răspundere partea care o invocă, "
  "dacă aceasta o anunță celeilalte părți în cel mult 5 zile de la apariție.")

# ---------------------------------------------------------------- 10. Litigii
capitol("10. LITIGII")
p("10.1. Părțile rezolvă pe cale amiabilă neînțelegerile apărute. Dacă nu reușesc, litigiul se soluționează "
  "de instanțele competente de la sediul Prestatorului.")

# ---------------------------------------------------------------- 11. Final
capitol("11. DISPOZIȚII FINALE")
p("11.1. Orice modificare a contractului se face prin act adițional semnat de ambele părți.")
p("11.2. Contractul a fost încheiat astăzi, {{ contract.data }}, în două exemplare originale, "
  "câte unul pentru fiecare parte.")

doc.add_paragraph()
tabel = doc.add_table(rows=4, cols=2)
tabel.alignment = WD_TABLE_ALIGNMENT.CENTER
randuri = [
    ("PRESTATOR", "BENEFICIAR"),
    ("{{ prestator.denumire }}", "{{ client.denumire }}"),
    ("prin {{ prestator.reprezentant }}", "prin {{ client.reprezentant }}"),
    ("Semnătura: ____________________", "Semnătura: ____________________"),
]
for i, (stanga, dreapta) in enumerate(randuri):
    for j, text in enumerate((stanga, dreapta)):
        celula = tabel.cell(i, j)
        par = celula.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = par.add_run(text)
        run.bold = i == 0
        if i == 3:
            par.paragraph_format.space_before = Pt(18)

DESTINATIE.parent.mkdir(exist_ok=True)
doc.save(DESTINATIE)
print(f"Model salvat: {DESTINATIE}")
