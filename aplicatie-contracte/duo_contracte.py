"""Duo SSM · Contracte

Aplicație simplă: completezi datele clientului (sau le iei de la ANAF după CUI),
bifezi serviciile, pui prețul și apeși „Generează contractul”.
Contractul .docx apare în dosarul „contracte”.

Pornire: dublu-clic pe porneste.bat (Windows) sau: python duo_contracte.py
"""

import datetime
import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import anaf
import generator as gen

ALBASTRU = "#0F2B4C"
GALBEN = "#FFB81C"

CAMPURI_CLIENT = [
    ("denumire", "Denumire firmă *"),
    ("reg_com", "Nr. Registrul Comerțului"),
    ("adresa", "Adresă sediu *"),
    ("reprezentant", "Reprezentant legal (nume) *"),
    ("functie", "Funcția reprezentantului"),
    ("nr_angajati", "Număr de angajați *"),
    ("telefon", "Telefon"),
    ("email", "E-mail"),
    ("iban", "IBAN"),
    ("banca", "Banca"),
]

CAMPURI_FIRMA_MEA = [
    ("denumire", "Denumire"),
    ("cui", "CUI"),
    ("reg_com", "Nr. Registrul Comerțului"),
    ("adresa", "Adresă sediu"),
    ("reprezentant", "Reprezentant legal (nume)"),
    ("functie", "Funcția"),
    ("iban", "IBAN"),
    ("banca", "Banca"),
    ("telefon", "Telefon"),
    ("email", "E-mail"),
    ("abilitare", "Nr. certificat abilitare SSM"),
]

VIZITE = ["o dată pe lună", "de două ori pe lună", "o dată la două luni", "o dată pe trimestru"]
DURATE = ["12 luni", "24 de luni", "6 luni"]


def azi():
    return datetime.date.today().strftime("%d.%m.%Y")


def deschide(cale):
    """Deschide un fișier sau un dosar cu programul implicit al sistemului."""
    try:
        if sys.platform.startswith("win"):
            os.startfile(cale)  # noqa: S606 (doar Windows)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(cale)], check=False)
        else:
            subprocess.run(["xdg-open", str(cale)], check=False)
    except OSError:
        pass


class Aplicatie(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Duo SSM · Contracte")
        self.geometry("760x700")
        self.minsize(680, 560)
        self._stiluri()

        self.var_cui = tk.StringVar()
        self.var_client = {cheie: tk.StringVar() for cheie, _ in CAMPURI_CLIENT}
        self.var_servicii = {cheie: tk.BooleanVar(value=cheie in ("ssm", "psi")) for cheie, _ in gen.SERVICII}
        self.var_contract = {
            "numar": tk.StringVar(),
            "data": tk.StringVar(),
            "data_inceput": tk.StringVar(),
            "durata": tk.StringVar(),
            "tarif": tk.StringVar(),
            "termen_plata": tk.StringVar(),
            "vizite": tk.StringVar(),
        }
        self.var_firma_mea = {cheie: tk.StringVar() for cheie, _ in CAMPURI_FIRMA_MEA}
        self.var_tva = tk.BooleanVar()
        self.var_stare = tk.StringVar(value="Completează datele clientului sau caută-l după CUI.")

        self._antet()
        self._bara_jos()  # înaintea tab-urilor, ca să rămână vizibilă și pe ecrane mici
        carnet = ttk.Notebook(self)
        carnet.pack(fill="both", expand=True, padx=12, pady=(0, 6))
        carnet.add(self._tab_client(carnet), text="  1. Client  ")
        carnet.add(self._tab_servicii(carnet), text="  2. Servicii și preț  ")
        carnet.add(self._tab_firma_mea(carnet), text="  Datele mele (Duo SSM)  ")

        self._incarca_firma_mea()
        self.client_nou()

    # ------------------------------------------------------------------ aspect
    def _stiluri(self):
        stil = ttk.Style(self)
        if "vista" in stil.theme_names():
            stil.theme_use("vista")
        elif "clam" in stil.theme_names():
            stil.theme_use("clam")
        font = ("Segoe UI", 10) if sys.platform.startswith("win") else ("TkDefaultFont", 10)
        self.option_add("*Font", font)
        stil.configure("Titlu.TLabel", font=(font[0], 15, "bold"), foreground=ALBASTRU)
        stil.configure("Sub.TLabel", foreground="#555")
        stil.configure("Sectiune.TLabelframe.Label", font=(font[0], 10, "bold"), foreground=ALBASTRU)

    def _antet(self):
        cadru = ttk.Frame(self)
        cadru.pack(fill="x", padx=12, pady=(10, 6))
        ttk.Label(cadru, text="Duo SSM · Contracte", style="Titlu.TLabel").pack(anchor="w")
        ttk.Label(cadru, text="Completezi, bifezi, apeși „Generează contractul”. Câmpurile cu * sunt obligatorii.",
                  style="Sub.TLabel").pack(anchor="w")

    def _rand(self, parinte, rand, eticheta, variabila, latime=48):
        ttk.Label(parinte, text=eticheta).grid(row=rand, column=0, sticky="w", padx=(0, 10), pady=3)
        camp = ttk.Entry(parinte, textvariable=variabila, width=latime)
        camp.grid(row=rand, column=1, sticky="we", pady=3)
        return camp

    def _tab_client(self, parinte):
        tab = ttk.Frame(parinte, padding=12)
        tab.columnconfigure(0, weight=1)

        cautare = ttk.LabelFrame(tab, text="Caută firma după CUI", style="Sectiune.TLabelframe", padding=10)
        cautare.grid(row=0, column=0, sticky="we")
        ttk.Label(cautare, text="CUI *").pack(side="left")
        camp_cui = ttk.Entry(cautare, textvariable=self.var_cui, width=18)
        camp_cui.pack(side="left", padx=8)
        camp_cui.bind("<Return>", lambda _e: self.cauta_anaf())
        self.buton_anaf = ttk.Button(cautare, text="Caută la ANAF", command=self.cauta_anaf)
        self.buton_anaf.pack(side="left")
        ttk.Label(cautare, text="completează denumirea, adresa și nr. Reg. Com.", style="Sub.TLabel").pack(
            side="left", padx=8)

        date = ttk.LabelFrame(tab, text="Datele clientului", style="Sectiune.TLabelframe", padding=10)
        date.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        date.columnconfigure(1, weight=1)
        for i, (cheie, eticheta) in enumerate(CAMPURI_CLIENT):
            self._rand(date, i, eticheta, self.var_client[cheie])

        rand = len(CAMPURI_CLIENT)
        ttk.Label(date, text="Puncte de lucru\n(câte unul pe rând)").grid(row=rand, column=0, sticky="nw", pady=3)
        self.text_puncte = tk.Text(date, height=4, width=48, relief="solid", borderwidth=1, wrap="word")
        self.text_puncte.grid(row=rand, column=1, sticky="we", pady=3)
        ttk.Label(date, text="Administratorul și numărul de angajați nu sunt la ANAF: îi iei din certificatul ONRC "
                             "și din extrasul REVISAL.", style="Sub.TLabel", wraplength=600).grid(
            row=rand + 1, column=0, columnspan=2, sticky="w", pady=(6, 0))
        return tab

    def _tab_servicii(self, parinte):
        tab = ttk.Frame(parinte, padding=12)
        tab.columnconfigure(0, weight=1)

        servicii = ttk.LabelFrame(tab, text="Servicii contractate", style="Sectiune.TLabelframe", padding=10)
        servicii.grid(row=0, column=0, sticky="we")
        for cheie, eticheta in gen.SERVICII:
            ttk.Checkbutton(servicii, text=eticheta, variable=self.var_servicii[cheie]).pack(anchor="w", pady=2)

        contract = ttk.LabelFrame(tab, text="Contract", style="Sectiune.TLabelframe", padding=10)
        contract.grid(row=1, column=0, sticky="we", pady=(10, 0))
        contract.columnconfigure(1, weight=1)
        v = self.var_contract
        self._rand(contract, 0, "Număr contract", v["numar"], 12)
        self._rand(contract, 1, "Data contractului", v["data"], 12)
        self._rand(contract, 2, "Începe la data", v["data_inceput"], 12)
        ttk.Label(contract, text="Durata").grid(row=3, column=0, sticky="w", pady=3)
        ttk.Combobox(contract, textvariable=v["durata"], values=DURATE, width=20).grid(row=3, column=1, sticky="w")
        self._rand(contract, 4, "Preț lunar (lei) *", v["tarif"], 12)
        self._rand(contract, 5, "Termen de plată (zile)", v["termen_plata"], 12)
        ttk.Label(contract, text="Vizite la client").grid(row=6, column=0, sticky="w", pady=3)
        ttk.Combobox(contract, textvariable=v["vizite"], values=VIZITE, width=28).grid(row=6, column=1, sticky="w")
        ttk.Label(contract, text="Observații\n(apar ca art. 2.4)").grid(row=7, column=0, sticky="nw", pady=3)
        self.text_observatii = tk.Text(contract, height=3, width=48, relief="solid", borderwidth=1, wrap="word")
        self.text_observatii.grid(row=7, column=1, sticky="we", pady=3)
        return tab

    def _tab_firma_mea(self, parinte):
        tab = ttk.Frame(parinte, padding=12)
        tab.columnconfigure(0, weight=1)
        cadru = ttk.LabelFrame(tab, text="Datele Duo SSM din contract (le completezi o singură dată)",
                               style="Sectiune.TLabelframe", padding=10)
        cadru.grid(row=0, column=0, sticky="we")
        cadru.columnconfigure(1, weight=1)
        for i, (cheie, eticheta) in enumerate(CAMPURI_FIRMA_MEA):
            self._rand(cadru, i, eticheta, self.var_firma_mea[cheie])
        ttk.Checkbutton(cadru, text="Duo SSM este plătitoare de TVA (prețul apare „plus TVA”)",
                        variable=self.var_tva).grid(row=len(CAMPURI_FIRMA_MEA), column=1, sticky="w", pady=6)
        ttk.Button(cadru, text="Salvează datele mele", command=self.salveaza_firma_mea).grid(
            row=len(CAMPURI_FIRMA_MEA) + 1, column=1, sticky="w", pady=(6, 0))
        return tab

    def _bara_jos(self):
        ttk.Label(self, textvariable=self.var_stare, style="Sub.TLabel", padding=(12, 0, 12, 8)).pack(
            side="bottom", anchor="w")
        bara = ttk.Frame(self, padding=(12, 4, 12, 4))
        bara.pack(side="bottom", fill="x")
        ttk.Button(bara, text="Client nou", command=self.client_nou).pack(side="left")
        ttk.Button(bara, text="Deschide client salvat…", command=self.deschide_client).pack(side="left", padx=6)
        ttk.Button(bara, text="Salvează clientul", command=self.salveaza_client).pack(side="left")
        tk.Button(bara, text="  Generează contractul  ", command=self.genereaza, bg=GALBEN, fg=ALBASTRU,
                  activebackground="#e6a512", relief="flat", font=("Segoe UI", 11, "bold"),
                  cursor="hand2").pack(side="right")

    # ------------------------------------------------------------------ date
    def _incarca_firma_mea(self):
        date = gen.incarca_firma_mea()
        for cheie, var in self.var_firma_mea.items():
            var.set(date.get(cheie, ""))
        self.var_tva.set(bool(date.get("platitor_tva")))

    def _firma_mea(self):
        date = {cheie: var.get().strip() for cheie, var in self.var_firma_mea.items()}
        date["platitor_tva"] = self.var_tva.get()
        return date

    def salveaza_firma_mea(self):
        gen.salveaza_firma_mea(self._firma_mea())
        self.var_stare.set("Datele Duo SSM au fost salvate.")

    def _colecteaza(self):
        client = {cheie: var.get().strip() for cheie, var in self.var_client.items()}
        client["cui"] = anaf.curata_cui(self.var_cui.get())
        return {
            "client": client,
            "servicii": {cheie: var.get() for cheie, var in self.var_servicii.items()},
            "contract": {cheie: var.get().strip() for cheie, var in self.var_contract.items()}
            | {"observatii": self.text_observatii.get("1.0", "end").strip()},
            "puncte_lucru": self.text_puncte.get("1.0", "end").strip().splitlines(),
        }

    def _aplica(self, date):
        client = date.get("client", {})
        self.var_cui.set(client.get("cui", ""))
        for cheie, var in self.var_client.items():
            var.set(client.get(cheie, ""))
        for cheie, var in self.var_servicii.items():
            var.set(bool(date.get("servicii", {}).get(cheie)))
        for cheie, var in self.var_contract.items():
            var.set(date.get("contract", {}).get(cheie, ""))
        self.text_observatii.delete("1.0", "end")
        self.text_observatii.insert("1.0", date.get("contract", {}).get("observatii", ""))
        self.text_puncte.delete("1.0", "end")
        self.text_puncte.insert("1.0", "\n".join(date.get("puncte_lucru", [])))

    def client_nou(self):
        self._aplica({
            "client": {"functie": "Administrator"},
            "servicii": {"ssm": True, "psi": True},
            "contract": {
                "numar": str(gen.urmatorul_numar()),
                "data": azi(),
                "data_inceput": azi(),
                "durata": DURATE[0],
                "termen_plata": "15",
                "vizite": VIZITE[0],
            },
        })
        self.var_stare.set("Client nou. Începe cu CUI-ul și „Caută la ANAF”.")

    def salveaza_client(self):
        date = self._colecteaza()
        if not date["client"]["denumire"]:
            messagebox.showwarning("Lipsește denumirea", "Completează măcar denumirea firmei.")
            return
        fisier = gen.salveaza_client(date)
        self.var_stare.set(f"Client salvat: {fisier.name}")

    def deschide_client(self):
        gen.DOSAR_CLIENTI.mkdir(parents=True, exist_ok=True)
        fisier = filedialog.askopenfilename(initialdir=gen.DOSAR_CLIENTI, title="Alege clientul",
                                            filetypes=[("Client Duo SSM", "*.json")])
        if not fisier:
            return
        try:
            date = gen.incarca_client(fisier)
        except (OSError, ValueError) as e:
            messagebox.showerror("Nu pot deschide fișierul", str(e))
            return
        self._aplica(date)
        self.var_contract["numar"].set(str(gen.urmatorul_numar()))
        self.var_contract["data"].set(azi())
        self.var_stare.set(f"Deschis: {os.path.basename(fisier)} (număr și dată de contract noi)")

    # ------------------------------------------------------------------ ANAF
    def cauta_anaf(self):
        cui = anaf.curata_cui(self.var_cui.get())
        if not anaf.cui_valid(cui):
            messagebox.showwarning("CUI greșit", "CUI-ul nu pare corect. Verifică cifrele.")
            return
        self.buton_anaf.state(["disabled"])
        self.var_stare.set(f"Caut CUI {cui} la ANAF…")
        threading.Thread(target=self._cauta_in_fundal, args=(cui,), daemon=True).start()

    def _cauta_in_fundal(self, cui):
        try:
            rezultat, eroare = anaf.cauta_firma(cui), None
        except anaf.EroareAnaf as e:
            rezultat, eroare = None, str(e)
        self.after(0, self._rezultat_anaf, rezultat, eroare)

    def _rezultat_anaf(self, firma, eroare):
        self.buton_anaf.state(["!disabled"])
        if eroare:
            self.var_stare.set(eroare)
            messagebox.showwarning("ANAF", eroare)
            return
        self.var_cui.set(firma["cui"])
        for cheie in ("denumire", "reg_com", "adresa"):
            if firma.get(cheie):
                self.var_client[cheie].set(firma[cheie])
        if firma.get("telefon") and not self.var_client["telefon"].get():
            self.var_client["telefon"].set(firma["telefon"])
        self.var_stare.set(f"Găsit: {firma['denumire']}. Verifică datele și completează administratorul.")
        if firma["radiata"] or firma["inactiv"]:
            stare = "RADIATĂ" if firma["radiata"] else "INACTIVĂ fiscal"
            messagebox.showwarning("Atenție", f"Conform ANAF, firma este {stare}. Verifică înainte de contract.")

    # ------------------------------------------------------------------ contract
    def genereaza(self):
        date = self._colecteaza()
        client, contract = date["client"], date["contract"]

        lipsa = [eticheta.rstrip(" *") for cheie, eticheta in CAMPURI_CLIENT
                 if eticheta.endswith("*") and not client.get(cheie)]
        if not client["cui"]:
            lipsa.insert(0, "CUI")
        if not contract["tarif"]:
            lipsa.append("Preț lunar")
        if not any(date["servicii"].values()):
            lipsa.append("cel puțin un serviciu bifat")
        if lipsa:
            messagebox.showwarning("Lipsesc date", "Completează:\n• " + "\n• ".join(lipsa))
            return

        firma_mea = self._firma_mea()
        ramase = gen.placeholdere_ramase(firma_mea)
        if ramase and not messagebox.askyesno(
                "Datele Duo SSM nu sunt complete",
                "În tab-ul „Datele mele” au rămas câmpuri necompletate (" + ", ".join(ramase) + ").\n\n"
                "Generez contractul oricum?"):
            return

        try:
            fisier = gen.genereaza_contract(firma_mea, client, date["servicii"], contract, date["puncte_lucru"])
        except PermissionError:
            messagebox.showerror("Fișier deschis", "Contractul cu acest nume e deschis în Word. Închide-l și reîncearcă.")
            return
        except Exception as e:  # noqa: BLE001 (arătăm orice eroare omului, nu doar în consolă)
            messagebox.showerror("Eroare la generare", f"Nu am putut genera contractul:\n{e}")
            return

        gen.salveaza_client(date)
        self.var_stare.set(f"Contract generat: {fisier.name}")
        if messagebox.askyesno("Gata", f"Contractul a fost salvat în dosarul „contracte”:\n{fisier.name}\n\n"
                                       "Îl deschid acum în Word?"):
            deschide(fisier)
        self.var_contract["numar"].set(str(gen.urmatorul_numar()))


if __name__ == "__main__":
    Aplicatie().mainloop()
