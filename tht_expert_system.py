"""
Sistem Pakar Diagnosis Penyakit THT (Telinga Hidung Tenggorokan) pada Anak
Menggunakan Metode Certainty Factor (CF)

Penulis  : [Nama Mahasiswa]
Program  : Sistem Pakar
Metode   : Certainty Factor
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import textwrap
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox


# ===========================================================================
# DATA LAYER — Symptoms, Diseases, Rules
# ===========================================================================

@dataclass
class Symptom:
    """Representasi satu gejala penyakit."""
    code: str
    name: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.name}"


@dataclass
class Disease:
    """Representasi satu entitas penyakit."""
    code: str
    name: str
    description: str
    treatment: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.name}"


@dataclass
class Rule:
    """Satu aturan (rule) yang menghubungkan gejala ke penyakit dengan nilai CF pakar."""
    disease_code: str
    symptom_code: str
    cf_expert: float  # nilai CF dari pakar, rentang [0, 1]


# ---------------------------------------------------------------------------
# Base Knowledge — diambil langsung dari database sp_tht.db
# ---------------------------------------------------------------------------

SYMPTOMS: Dict[str, Symptom] = {
    "G001": Symptom("G001", "Hidung meler"),
    "G002": Symptom("G002", "Bersin"),
    "G003": Symptom("G003", "Gatal pada hidung, mata, atau tenggorokan"),
    "G004": Symptom("G004", "Hidung tersumbat"),
    "G005": Symptom("G005", "Sakit kepala"),
    "G006": Symptom("G006", "Mata berair"),
    "G007": Symptom("G007", "Nyeri pada telinga"),
    "G008": Symptom("G008", "Susah tidur"),
    "G009": Symptom("G009", "Mudah rewel dan menangis"),
    "G010": Symptom("G010", "Demam tinggi"),
    "G011": Symptom("G011", "Cairan kuning, bening, atau darah keluar dari telinga"),
    "G012": Symptom("G012", "Gangguan pendengaran"),
    "G013": Symptom("G013", "Mual dan muntah"),
    "G014": Symptom("G014", "Diare"),
    "G015": Symptom("G015", "Mulut berbau tak sedap"),
    "G016": Symptom("G016", "Batuk dan pilek"),
    "G017": Symptom("G017", "Lendir atau ingus berwarna kehijauan atau kekuningan"),
    "G018": Symptom("G018", "Tidak nafsu makan"),
    "G019": Symptom("G019", "Pembesaran kelenjar limfe leher"),
    "G020": Symptom("G020", "Air liur menetes"),
    "G021": Symptom("G021", "Mendengkur"),
    "G022": Symptom("G022", "Terdapat benjolan di dinding posterior faring"),
    "G023": Symptom("G023", "Sesak nafas"),
    "G024": Symptom("G024", "Demam"),
    "G025": Symptom("G025", "Kesulitan atau sakit saat menelan"),
    "G026": Symptom("G026", "Radang tenggorokan"),
    "G027": Symptom("G027", "Demam disertai menggigil"),
    "G028": Symptom("G028", "Leher kaku"),
    "G029": Symptom("G029", "Kesulitan membuka mulut"),
}

DISEASES: Dict[str, Disease] = {
    "P001": Disease(
        "P001", "Rhinitis Alergika",
        "Rhinitis alergi adalah reaksi berlebihan tubuh terhadap alergen yang terhirup, "
        "menyebabkan radang pada membran hidung. Dikenal juga sebagai hay fever atau alergi musiman.",
        "Bilas hidung dengan larutan garam (irigasi hidung). Gunakan obat antihistamin "
        "seperti chlorpheniramine, atau dekongestan seperti pseudoephedrine. "
        "Segera konsultasikan ke dokter jika gejala tidak mereda."
    ),
    "P002": Disease(
        "P002", "Otitis Media Akut",
        "Infeksi telinga tengah yang ditandai dengan penumpukan cairan dan lendir sehingga "
        "timbul peradangan, nyeri telinga, gangguan pendengaran, dan demam.",
        "Sebagian besar kasus sembuh sendiri dalam beberapa hari. "
        "Kompres hangat di area telinga untuk meredakan nyeri. "
        "Konsultasikan ke dokter jika nyeri tidak berkurang atau muncul cairan dari telinga."
    ),
    "P003": Disease(
        "P003", "Sinusitis",
        "Peradangan pada rongga sinus (di belakang tulang wajah) yang dapat disebabkan "
        "oleh virus, bakteri, atau jamur, ditandai dengan hidung tersumbat dan ingus kehijauan.",
        "Hirup uap air panas, bilas hidung dengan air garam, kompres air hangat di area hidung. "
        "Tidur dengan kepala lebih tinggi. Konsultasikan ke dokter jika tidak membaik dalam seminggu."
    ),
    "P004": Disease(
        "P004", "Tonsilitis",
        "Peradangan dan pembengkakan amandel (tonsil) yang umumnya disebabkan oleh infeksi "
        "virus atau bakteri, menular melalui kontak langsung.",
        "Istirahat cukup, perbanyak minum air putih, konsumsi minuman hangat dengan madu. "
        "Hindari paparan asap rokok. Konsultasikan ke dokter jika tidak membaik setelah 10 hari."
    ),
    "P005": Disease(
        "P005", "Abses Retrofaringeal",
        "Peradangan disertai pembentukan nanah (pus) pada daerah retrofaring (leher bagian dalam), "
        "umumnya bersumber dari infeksi hidung, adenoid, atau nasofaring.",
        "SEGERA periksakan ke dokter/IGD. Jika ada tanda sesak napas, posisikan kepala "
        "sedikit mendongak (sniffing position). Kondisi ini memerlukan penanganan medis segera."
    ),
}

RULES: List[Rule] = [
    # P001 — Rhinitis Alergika
    Rule("P001", "G001", 0.5),
    Rule("P001", "G002", 0.9),
    Rule("P001", "G003", 0.5),
    Rule("P001", "G004", 0.3),
    Rule("P001", "G005", 0.3),
    Rule("P001", "G006", 0.5),
    # P002 — Otitis Media Akut
    Rule("P002", "G001", 0.9),
    Rule("P002", "G007", 0.9),
    Rule("P002", "G008", 0.2),
    Rule("P002", "G009", 0.9),
    Rule("P002", "G010", 0.7),
    Rule("P002", "G011", 0.9),
    Rule("P002", "G012", 0.9),
    Rule("P002", "G013", 0.5),
    Rule("P002", "G014", 0.3),
    # P003 — Sinusitis
    Rule("P003", "G004", 0.4),
    Rule("P003", "G015", 0.5),
    Rule("P003", "G016", 0.2),
    Rule("P003", "G017", 0.8),
    Rule("P003", "G018", 0.8),
    Rule("P003", "G024", 0.4),
    # P004 — Tonsilitis
    Rule("P004", "G015", 0.5),
    Rule("P004", "G025", 0.8),
    Rule("P004", "G026", 0.1),
    Rule("P004", "G027", 0.5),
    Rule("P004", "G028", 0.4),
    Rule("P004", "G029", 0.2),
    # P005 — Abses Retrofaringeal
    Rule("P005", "G019", 0.3),
    Rule("P005", "G020", 0.5),
    Rule("P005", "G021", 0.7),
    Rule("P005", "G022", 0.8),
    Rule("P005", "G023", 0.6),
    Rule("P005", "G024", 0.9),
    Rule("P005", "G025", 0.8),
]


# ===========================================================================
# CERTAINTY FACTOR ENGINE
# ===========================================================================

class CertaintyFactorEngine:
    """
    Mesin inferensi menggunakan metode Certainty Factor (CF).

    Rumus CF Kombinasi:
        CF1 dan CF2 pertama kali digabungkan:
            CF_gabungan = CF_old + CF_new × (1 − CF_old)

    Referensi: Shortliffe & Buchanan (1975) via Giarratano & Riley.
    """

    def __init__(
        self,
        symptoms: Dict[str, Symptom],
        diseases: Dict[str, Disease],
        rules: List[Rule],
    ):
        self.symptoms = symptoms
        self.diseases = diseases
        self.rules = rules

        # Bangun indeks: disease_code → [(symptom_code, cf_expert)]
        self._rule_index: Dict[str, List[Tuple[str, float]]] = {}
        for rule in rules:
            self._rule_index.setdefault(rule.disease_code, []).append(
                (rule.symptom_code, rule.cf_expert)
            )

    @staticmethod
    def combine_cf(cf_old: float, cf_new: float) -> float:
        """
        Menggabungkan dua nilai CF menggunakan formula CF sequential:
            CF_combined = CF_old + CF_new × (1 − CF_old)
        """
        return cf_old + cf_new * (1.0 - cf_old)

    def diagnose(
        self, selected_symptom_codes: List[str]
    ) -> List[Tuple[Disease, float, List[str]]]:
        """
        Menghitung CF setiap penyakit berdasarkan gejala yang dipilih.

        Parameter:
            selected_symptom_codes: daftar kode gejala yang dipilih pengguna

        Mengembalikan:
            List of (Disease, cf_percentage, matched_symptoms) diurutkan
            dari CF terbesar ke terkecil.
        """
        selected_set = set(selected_symptom_codes)
        results: List[Tuple[Disease, float, List[str]]] = []

        for disease_code, disease in self.diseases.items():
            cf_combined = 0.0
            matched_symptoms: List[str] = []
            count = 0  # jumlah gejala yang cocok

            for symptom_code, cf_expert in self._rule_index.get(disease_code, []):
                if symptom_code in selected_set:
                    matched_symptoms.append(symptom_code)

                    if count == 0:
                        # Gejala pertama: CF gabungan = CF pakar
                        cf_combined = cf_expert
                    else:
                        # Gejala ke-2 dst: gunakan formula kombinasi
                        cf_combined = self.combine_cf(cf_combined, cf_expert)

                    count += 1

            results.append((disease, round(cf_combined * 100, 2), matched_symptoms))

        # Urutkan dari persentase terbesar
        results.sort(key=lambda x: x[1], reverse=True)
        return results


# ===========================================================================
# PRESENTATION / GUI (Tkinter)
# ===========================================================================

class THTPakarApp:
    """Aplikasi GUI Sistem Pakar Diagnosis Penyakit THT Anak menggunakan Tkinter."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sistem Pakar Diagnosis Penyakit THT Anak")
        self.root.geometry("900x650")
        
        # Initialize engine
        self.engine = CertaintyFactorEngine(SYMPTOMS, DISEASES, RULES)
        
        # Cache for symptom variables
        self.symptom_vars: Dict[str, tk.BooleanVar] = {}
        self.selected_codes: List[str] = []
        self.last_results: List[Tuple[Disease, float, List[str]]] = []
        
        # Configure style
        self.setup_styles()
        
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Create tabs
        self.create_diagnosis_tab()
        self.create_diseases_tab()
        self.create_symptoms_tab()

    def setup_styles(self):
        """Setup ttk styles for better appearance."""
        style = ttk.Style()
        style.theme_use('clam')

    def create_diagnosis_tab(self):
        """Tab 1: Diagnosis - Select symptoms and diagnose."""
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Diagnosis")
        
        # Title
        title = ttk.Label(frame, text="Pilih Gejala yan Dialami Anak", 
                         font=("Arial", 12, "bold"))
        title.pack(anchor="w", pady=(0, 10))
        
        # Symptom selection frame with scrollbar
        symptom_frame = ttk.Frame(frame)
        symptom_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        canvas = tk.Canvas(symptom_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(symptom_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Add symptom checkboxes
        sorted_syms = sorted(self.engine.symptoms.values(), key=lambda s: s.code)
        for sym in sorted_syms:
            var = tk.BooleanVar()
            self.symptom_vars[sym.code] = var
            chk = ttk.Checkbutton(scrollable_frame, text=f"[{sym.code}] {sym.name}", 
                                 variable=var)
            chk.pack(anchor="w", padx=10, pady=2)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Button frame
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(0, 10))
        
        diagnose_btn = ttk.Button(btn_frame, text="Diagnosa", 
                                 command=self.on_diagnose)
        diagnose_btn.pack(side="left", padx=5)
        
        clear_btn = ttk.Button(btn_frame, text="Bersihkan", 
                              command=self.on_clear_symptoms)
        clear_btn.pack(side="left", padx=5)
        
        # Results display
        results_label = ttk.Label(frame, text="HASIL DIAGNOSIS", 
                                 font=("Arial", 10, "bold"))
        results_label.pack(anchor="w", pady=(10, 5))
        
        self.results_text = scrolledtext.ScrolledText(frame, height=15, width=100, 
                                                     wrap=tk.WORD, state="disabled")
        self.results_text.pack(fill="both", expand=True, pady=(0, 10))
        
        # CF Trace button
        trace_btn = ttk.Button(frame, text="Tampilkan Detail Perhitungan CF", 
                              command=self.on_show_cf_trace)
        trace_btn.pack(anchor="w", padx=0)

    def create_diseases_tab(self):
        """Tab 2: View Diseases - List and detail view."""
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Lihat Penyakit")
        
        # Title
        title = ttk.Label(frame, text="DAFTAR PENYAKIT THT ANAK", 
                         font=("Arial", 12, "bold"))
        title.pack(anchor="w", pady=(0, 10))
        
        # Create two columns: listbox and detail
        content_frame = ttk.Frame(frame)
        content_frame.pack(fill="both", expand=True)
        
        # Left: Disease listbox
        list_frame = ttk.Frame(content_frame)
        list_frame.pack(side="left", fill="both", expand=False, padx=(0, 10))
        
        list_label = ttk.Label(list_frame, text="Penyakit:", font=("Arial", 9, "bold"))
        list_label.pack(anchor="w")
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.disease_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, 
                                         width=25, height=20)
        self.disease_listbox.pack(side="left", fill="both", expand=True)
        self.disease_listbox.bind("<<ListboxSelect>>", self.on_disease_select)
        scrollbar.config(command=self.disease_listbox.yview)
        
        # Populate disease listbox
        for disease in sorted(self.engine.diseases.values(), key=lambda d: d.code):
            self.disease_listbox.insert(tk.END, f"[{disease.code}] {disease.name}")
        
        # Right: Disease detail
        detail_frame = ttk.Frame(content_frame)
        detail_frame.pack(side="right", fill="both", expand=True)
        
        detail_label = ttk.Label(detail_frame, text="Detail:", font=("Arial", 9, "bold"))
        detail_label.pack(anchor="w", pady=(0, 5))
        
        self.disease_detail_text = scrolledtext.ScrolledText(detail_frame, height=20, 
                                                           wrap=tk.WORD, state="disabled")
        self.disease_detail_text.pack(fill="both", expand=True)

    def create_symptoms_tab(self):
        """Tab 3: View Symptoms - List of all symptoms."""
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Lihat Gejala")
        
        # Title
        title = ttk.Label(frame, text="DAFTAR GEJALA YANG TERSEDIA", 
                         font=("Arial", 12, "bold"))
        title.pack(anchor="w", pady=(0, 10))
        
        # Symptoms display
        text_frame = ttk.Frame(frame)
        text_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side="right", fill="y")
        
        symptoms_text = scrolledtext.ScrolledText(text_frame, height=20, wrap=tk.WORD, 
                                                 state="disabled", yscrollcommand=scrollbar.set)
        symptoms_text.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=symptoms_text.yview)
        
        # Populate symptoms
        symptoms_text.config(state="normal")
        sorted_syms = sorted(self.engine.symptoms.values(), key=lambda s: s.code)
        for i, sym in enumerate(sorted_syms, 1):
            symptoms_text.insert(tk.END, f"{i:2d}. [{sym.code}] {sym.name}\n")
        symptoms_text.config(state="disabled")

    def on_diagnose(self):
        """Handle Diagnose button click."""
        # Get selected symptoms
        self.selected_codes = [code for code, var in self.symptom_vars.items() if var.get()]
        
        if not self.selected_codes:
            messagebox.showwarning("Warning", "Silakan pilih minimal satu gejala.")
            return
        
        # Run diagnosis
        self.last_results = self.engine.diagnose(self.selected_codes)
        
        # Display results
        self.display_results_in_gui()

    def display_results_in_gui(self):
        """Format and display diagnosis results in the results text widget."""
        if not self.last_results:
            return
        
        # Clear previous results
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        
        # Header
        self.results_text.insert(tk.END, "=" * 70 + "\n")
        self.results_text.insert(tk.END, "HASIL DIAGNOSIS\n")
        self.results_text.insert(tk.END, "=" * 70 + "\n\n")
        
        # Selected symptoms
        self.results_text.insert(tk.END, "Gejala yang diinput:\n")
        for code in self.selected_codes:
            sym = self.engine.symptoms.get(code)
            if sym:
                self.results_text.insert(tk.END, f"  • [{code}] {sym.name}\n")
        
        self.results_text.insert(tk.END, "\n")
        self.results_text.insert(tk.END, "-" * 70 + "\n")
        self.results_text.insert(tk.END, "PERHITUNGAN CF PER PENYAKIT\n")
        self.results_text.insert(tk.END, "-" * 70 + "\n\n")
        
        # Results per disease
        for disease, cf_pct, matched in self.last_results:
            bar_len = int(cf_pct / 5)
            bar = "█" * bar_len + "░" * (20 - bar_len)
            matched_names = [self.engine.symptoms[c].name for c in matched 
                           if c in self.engine.symptoms]
            
            self.results_text.insert(tk.END, f"{disease.name}\n")
            self.results_text.insert(tk.END, f"  CF : {bar}  {cf_pct:.2f}%\n")
            
            if matched:
                self.results_text.insert(tk.END, f"  Cocok ({len(matched)} gejala):\n")
                for nm in matched_names:
                    self.results_text.insert(tk.END, f"    - {nm}\n")
            else:
                self.results_text.insert(tk.END, "  Tidak ada gejala yang cocok.\n")
            
            self.results_text.insert(tk.END, "\n")
        
        # Top diagnosis
        top_disease, top_cf, top_matched = self.last_results[0]
        self.results_text.insert(tk.END, "=" * 70 + "\n")
        
        if top_cf == 0.0:
            self.results_text.insert(tk.END, "Tidak ada penyakit yang cocok dengan gejala yang dipilih.\n")
        else:
            self.results_text.insert(tk.END, f"DIAGNOSIS UTAMA : {top_disease.name}\n")
            self.results_text.insert(tk.END, f"TINGKAT KEYAKINAN : {top_cf:.2f}%\n\n")
            
            self.results_text.insert(tk.END, "Deskripsi Penyakit:\n")
            self.results_text.insert(tk.END, f"  {top_disease.description}\n\n")
            
            self.results_text.insert(tk.END, "Saran Penanganan:\n")
            for line in top_disease.treatment.strip().split("\n"):
                self.results_text.insert(tk.END, f"  {line.strip()}\n")
            
            self.results_text.insert(tk.END, "\n")
        
        self.results_text.insert(tk.END, "=" * 70 + "\n")
        self.results_text.insert(tk.END, "PERINGATAN: Hasil ini bukan pengganti diagnosis dokter.\n")
        self.results_text.insert(tk.END, "Selalu konsultasikan kondisi anak Anda ke tenaga medis.\n")
        self.results_text.insert(tk.END, "=" * 70 + "\n")
        
        self.results_text.config(state="disabled")

    def on_show_cf_trace(self):
        """Show CF calculation trace for the top diagnosis."""
        if not self.last_results or not self.selected_codes:
            messagebox.showinfo("Info", "Lakukan diagnosis terlebih dahulu.")
            return
        
        top_disease = self.last_results[0][0]
        self.show_cf_trace_window(top_disease.code)

    def show_cf_trace_window(self, disease_code: str):
        """Display CF trace in a new window."""
        disease = self.engine.diseases.get(disease_code)
        if not disease:
            messagebox.showerror("Error", "Kode penyakit tidak ditemukan.")
            return
        
        # Create new window
        trace_window = tk.Toplevel(self.root)
        trace_window.title(f"CF Trace - {disease.name}")
        trace_window.geometry("700x500")
        
        # Text widget for trace
        trace_text = scrolledtext.ScrolledText(trace_window, wrap=tk.WORD, state="disabled")
        trace_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Generate trace
        trace_text.config(state="normal")
        
        trace_text.insert(tk.END, f"[TRACE CF] {disease.name}\n")
        trace_text.insert(tk.END, "-" * 70 + "\n\n")
        
        rules_for_disease = self.engine._rule_index.get(disease_code, [])
        selected_set = set(self.selected_codes)
        
        cf_combined = 0.0
        count = 0
        for sym_code, cf_expert in rules_for_disease:
            if sym_code in selected_set:
                sym_name = self.engine.symptoms[sym_code].name
                if count == 0:
                    cf_combined = cf_expert
                    trace_text.insert(tk.END, f"Gejala-1 [{sym_code}] {sym_name}\n")
                    trace_text.insert(tk.END, f"  CF_pakar         = {cf_expert}\n")
                    trace_text.insert(tk.END, f"  CF_gabungan      = {cf_combined:.4f}\n")
                else:
                    cf_new = cf_expert
                    cf_old = cf_combined
                    cf_combined = self.engine.combine_cf(cf_old, cf_new)
                    trace_text.insert(tk.END, f"\nGejala-{count+1} [{sym_code}] {sym_name}\n")
                    trace_text.insert(tk.END, f"  CF_pakar         = {cf_new}\n")
                    trace_text.insert(tk.END, f"  CF_lama          = {cf_old:.4f}\n")
                    trace_text.insert(tk.END, 
                                    f"  CF_baru = {cf_old:.4f} + {cf_new} × (1 - {cf_old:.4f})\n")
                    trace_text.insert(tk.END, 
                                    f"         = {cf_old:.4f} + {cf_new * (1 - cf_old):.4f}\n")
                    trace_text.insert(tk.END, f"         = {cf_combined:.4f}\n")
                count += 1
        
        trace_text.insert(tk.END, f"\n→ CF Final ({disease.name}) = {cf_combined:.4f} = {cf_combined*100:.2f}%\n")
        
        trace_text.config(state="disabled")

    def on_disease_select(self, event):
        """Handle disease listbox selection."""
        selection = self.disease_listbox.curselection()
        if not selection:
            return
        
        # Get selected disease code
        selected_text = self.disease_listbox.get(selection[0])
        disease_code = selected_text.split("]")[0][1:].strip()
        
        disease = self.engine.diseases.get(disease_code)
        if not disease:
            return
        
        # Display disease details
        self.disease_detail_text.config(state="normal")
        self.disease_detail_text.delete("1.0", tk.END)
        
        rules_count = len(self.engine._rule_index.get(disease_code, []))
        
        self.disease_detail_text.insert(tk.END, f"{disease.name}\n")
        self.disease_detail_text.insert(tk.END, "=" * 60 + "\n\n")
        
        self.disease_detail_text.insert(tk.END, "Deskripsi:\n")
        self.disease_detail_text.insert(tk.END, f"{disease.description}\n\n")
        
        self.disease_detail_text.insert(tk.END, "Saran Penanganan:\n")
        self.disease_detail_text.insert(tk.END, f"{disease.treatment}\n\n")
        
        self.disease_detail_text.insert(tk.END, f"Jumlah Gejala Rule: {rules_count}\n")
        
        self.disease_detail_text.config(state="disabled")

    def on_clear_symptoms(self):
        """Clear all symptom selections."""
        for var in self.symptom_vars.values():
            var.set(False)
        
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        self.results_text.config(state="disabled")
        
        self.selected_codes = []
        self.last_results = []


# ===========================================================================
# MAIN APPLICATION
# ===========================================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = THTPakarApp(root)
    root.mainloop()
