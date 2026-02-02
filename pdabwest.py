# pdab.py — Versi diperbaiki untuk UI yang lebih kemas dan teratur.
# Perubahan utama:
# - Menggunakan grid untuk susun atur bar atas (topbar).
# - Menyesuaikan saiz dan padding untuk elemen-elemen UI.
# - Tulisan pada tab kini dapat dibaca sepenuhnya.

import customtkinter as ctk
import json, os, traceback, sys
from tkinter import messagebox, filedialog, Toplevel
from datetime import datetime

# ------------------------- Fungsi untuk PyInstaller -------------------------
def resource_path(relative_path):
    """
    Dapatkan laluan sumber yang betul. Untuk fail data, ia akan sentiasa
    menggunakan direktori kerja. Untuk fail-fail lain (cth: ikon), ia akan
    menggunakan laluan PyInstaller.
    """
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    else:
        return os.path.join(os.path.abspath("."), relative_path)

# ------------------------- Popup Util -------------------------
def show_total_popup(root, total):
    """
    Paparkan popup jumlah saman menggunakan CustomTkinter.
    Dipanggil selepas pengiraan 'akhir' siap.
    """
    try:
        win = ctk.CTkToplevel(root)
    except Exception:
        # fallback jika CTkToplevel tiada
        win = Toplevel(root)
    win.title("Jumlah Saman")
    win.geometry("360x160")
    win.transient(root)
    win.grab_set()

    lbl = ctk.CTkLabel(win, text=f"Jumlah Akhir: RM {total:.2f}", font=("Helvetica", 20, "bold"), text_color="#2C3E50")
    lbl.pack(expand=True)
    ctk.CTkButton(win, text="OK", command=win.destroy, corner_radius=15).pack(pady=10)
    try:
        win.update_idletasks()
        x = root.winfo_rootx() + (root.winfo_width()//2 - win.winfo_width()//2)
        y = root.winfo_rooty() + (root.winfo_height()//2 - win.winfo_height()//2)
        win.geometry(f"+{x}+{y}")
    except Exception:
        pass

def show_result_popup(root, detail_lines, anggota, jumlah_asal, gst, jumlah_akhir):
    """
    Popup ringkasan selepas pengiraan.
    Tunjuk senarai saman ditandakan, bilangan anggota, harga asal, GST, jumlah akhir.
    """
    try:
        win = ctk.CTkToplevel(root)
    except Exception:
        win = Toplevel(root)
    win.title("Ringkasan Kiraan")
    win.geometry("520x560")
    win.transient(root)
    win.grab_set()

    header = ctk.CTkLabel(win, text="Ringkasan Kiraan", font=("Helvetica", 18, "bold"), text_color="#333333")
    header.pack(pady=(14, 6))

    body = ctk.CTkScrollableFrame(win, corner_radius=12, height=360, fg_color="#F0F0F0")
    body.pack(fill="both", expand=True, padx=14, pady=8)

    if detail_lines:
        for ln in detail_lines:
            ctk.CTkLabel(body, text=ln, anchor="w", justify="left", font=("Helvetica", 11), text_color="#444444").pack(fill="x", padx=8, pady=2)
    else:
        ctk.CTkLabel(body, text="Tiada saman dipilih.", text_color="#ff0000").pack(pady=8)

    footer = ctk.CTkFrame(win, corner_radius=12, fg_color="#FFFFFF", border_color="#CCCCCC", border_width=2)
    footer.pack(fill="x", padx=14, pady=10)

    def _stat(parent, title, value):
        card = ctk.CTkFrame(parent, corner_radius=10, fg_color="#FFFFFF", border_color="#DDDDDD", border_width=1)
        card.pack(side="left", expand=True, fill="x", padx=6, pady=8)
        ctk.CTkLabel(card, text=title, font=("Helvetica", 11), text_color="#555555").pack(pady=(8, 2))
        ctk.CTkLabel(card, text=value, font=("Helvetica", 14, "bold"), text_color="#000000").pack(pady=(2, 10))
        return card

    _stat(footer, "Bil. Anggota", f"{anggota}")
    _stat(footer, "Harga Asal", f"RM {jumlah_asal:.2f}")
    _stat(footer, "GST (10%)", f"RM {gst:.2f}")
    _stat(footer, "Lepas GST", f"RM {jumlah_akhir:.2f}")

    ctk.CTkButton(win, text="OK", command=win.destroy, height=40, corner_radius=20,
                  fg_color="#3498DB", hover_color="#2980B9", text_color="#FFFFFF").pack(pady=(2, 14))

    try:
        win.update_idletasks()
        x = root.winfo_rootx() + (root.winfo_width()//2 - win.winfo_width()//2)
        y = root.winfo_rooty() + (root.winfo_height()//2 - win.winfo_height()//2)
        win.geometry(f"+{x}+{y}")
    except Exception:
        pass

# ------------------------- Fail data -------------------------
# Fail data kini disimpan di direktori kerja (work directory)
SAMAN_FILE = "saman.json"
SAMAN_SPECIAL = "saman_special.json"
SAMAN_NARKOTIK_FILE = "saman_narkotik.json"
SAMAN_JENAYAH_FILE = "saman_jenayah.json"
SAMAN_CUSTOM_FILE = "saman_custom.json"
REKOD_FILE = "rekod.json"
AUDIT_FILE = "audit.json"
NOTA_FILE = "nota.txt"

# ------------------------- JSON util (Autocreate) -------------------------
def json_ensure(path, default):
    """
    Memastikan fail JSON wujud. Jika tiada, ia akan mencipta fail baharu.
    Mengembalikan data dari fail.
    """
    if not os.path.exists(path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(default, f, indent=2, ensure_ascii=False)
            print(f"INFO: Fail {path} tidak wujud. Fail baharu telah dicipta.")
        except Exception as e:
            print(f"ERROR: Gagal mencipta fail {path}. Ralat: {e}")
            messagebox.showerror("Ralat Fail", f"Gagal mencipta fail {path}. Sila pastikan anda mempunyai izin menulis. Ralat: {e}")
            return default
    
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"ERROR: Gagal memuatkan fail {path}. Fail mungkin rosak. Ralat: {e}")
        try:
            os.remove(path)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(default, f, indent=2, ensure_ascii=False)
            print(f"INFO: Fail rosak {path} dihapuskan dan fail baharu telah dicipta.")
            messagebox.showwarning("Fail Rosak", f"Fail {path} didapati rosak dan telah digantikan dengan kandungan lalai.")
            return default
        except Exception as e2:
            print(f"ERROR: Gagal membaiki fail {path}. Ralat: {e2}")
            messagebox.showerror("Ralat Fail", f"Gagal membaiki fail rosak {path}. Ralat: {e2}")
            return default

def json_save(path, data):
    """
    Menyimpan data ke fail JSON dengan pengendalian ralat.
    """
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"INFO: Data berjaya disimpan ke {path}.")
        return True
    except Exception as e:
        messagebox.showerror("Ralat Simpan Fail", f"Gagal menyimpan data ke {os.path.basename(path)}. Sila semak izin akses. Ralat: {e}")
        print(f"ERROR: Gagal menyimpan data ke {path}. Ralat: {e}")
        return False

# ------------------------- Loader data -------------------------
def load_saman_special():
    sample = [   
        {"nama": "Breaking SOP beserta (500) Community Service", "harga": 5000, "fixed": True},
        {"nama": "Menggangu Penjawat Awam beserta (20) Community Service", "harga": 2000, "fixed": True},
        {"nama": "Mencuri Kenderaan Kerajaan berserta (50) Community Service", "harga": 5000, "fixed": True},
        {"nama": "Mencuri Kenderaan di Kawasan GreenZone berserta (40) Community Service", "harga": 5000, "fixed": True},
        {"nama": "Mencuri Kenderaan di Kawasan WhiteZone (40) Community Service", "harga": 2000, "fixed": True},
        {"nama": "Tidak memiliki Kad Pengenalan Diri", "harga": 200, "fixed": True},
        {"nama": "Provokasi Anggota Polis", "harga": 5000, "fixed": True},
        {"nama": "Samun berserta (20) Community Service", "harga": 5000, "fixed": True},
        {"nama": "Membunuh Orang Awam / NPC / AI berserta (300) Community Service", "harga": 1000, "fixed": True},
    ]
    return json_ensure(SAMAN_SPECIAL, sample)

def load_saman_list():
    sample = [
        {"nama": "Jamin Rompakan ATM", "harga": 6000, "fixed": True},
        {"nama": "Jamin Rompakan ATM (Bersubahat)", "harga": 3000, "fixed": True},
        {"nama": "Melakukan Rompakan ATM beserta (30) Community Service", "harga": 3000, "fixed": True},
        {"nama": "Bersubahat Melakukan Rompakan ATM beserta (15) Community Service", "harga": 1500, "fixed": True},
        {"nama": "Memiliki Barang Rompakan ATM di Dalam Badan", "harga": 300, "fixed": True},
        {"nama": "Tidak Memakai Helmet", "harga": 300, "fixed": False},
        {"nama": "Kejar Mengejar (Amaran 1)", "harga": 1000, "fixed": True},
        {"nama": "Kejar Mengejar (Amaran 2)", "harga": 2000, "fixed": True},
        {"nama": "Kejar Mengejar (Amaran 3)", "harga": 3000, "fixed": True},
        {"nama": "Melanggar Traffic Light", "harga": 300, "fixed": False},
        {"nama": "Perkataan Buruk Pada Nombor Kenderaan", "harga": 20000, "fixed": True},
        {"nama": "Kenderaan Tidak Berdaftar (Termasuk Cukai Jalan)", "harga": 1300, "fixed": True},
        {"nama": "Cukai Jalan Tamat Tempoh", "harga": 200, "fixed": True},
        {"nama": "Tidak Memiliki Lesen Kenderaan", "harga": 500, "fixed": True},
        {"nama": "Lesen Tamat Tempoh", "harga": 300, "fixed": True},
        {"nama": "Bawa Lebih Penumpang", "harga": 300, "fixed": True},
    ]
    return json_ensure(SAMAN_FILE, sample)

def load_saman_narkotik():
    sample = [
        {"nama": "Berada di Kawasan Dadah (Zon Merah)", "harga": 200, "fixed": True},
        {"nama": "Memiliki Morphine /PCS +30 Community Service", "harga": 200, "fixed": False},
        {"nama": "Memiliki Weedbud /PCS", "harga": 20, "fixed": False},
        {"nama": "Memiliki Daun Ganja Bersih /PCS", "harga": 50, "fixed": False},
        {"nama": "Memiliki Sepaket Ganja /PCS", "harga": 200, "fixed": False},
        {"nama": "Memiliki Weed Joint /PCS + 30 Community Service", "harga": 200, "fixed": False},
        {"nama": "Memiliki Daun Poppy /PCS", "harga": 20, "fixed": False},
        {"nama": "Memiliki Hydro Acid /PCS", "harga": 20, "fixed": False},
        {"nama": "Memiliki Crack /PCS", "harga": 50, "fixed": False},
        {"nama": "Memiliki Ammonium Chlorite /PCS", "harga": 50, "fixed": False},
        {"nama": "Memiliki Heroin /PCS + 30 Community Service", "harga": 200, "fixed": False},
        {"nama": "Memiliki Daun Coke Leaf /PCS", "harga": 20, "fixed": False},
        {"nama": "Memiliki Pure Coke /PCS", "harga": 50, "fixed": False},
        {"nama": "Memiliki Pill Coke atau Cocaine /PCS +30CS", "harga": 200, "fixed": False},
        {"nama": "Memiliki Pure Meth /PCS", "harga": 20, "fixed": False},
        {"nama": "Memiliki Ace Tone /PCS", "harga": 500, "fixed": False},
        {"nama": "Memiliki Ephedrine /PCS", "harga": 500, "fixed": False},
    ]
    return json_ensure(SAMAN_NARKOTIK_FILE, sample)

def load_saman_jenayah():
    sample = [
        {"nama": "Jamin Rompakan ABMart", "harga": 3000, "fixed": True},
        {"nama": "Jamin Rompakan Vangelico", "harga": 3000, "fixed": True},
        {"nama": "Jamin Rompakan Bank Besar", "harga": 3000, "fixed": True},
        {"nama": "Rompakan ABMart", "harga": 2000, "fixed": True},
        {"nama": "Rompakan Vangelico", "harga": 1000, "fixed": True},
        {"nama": "Rompakan Bank Besar", "harga": 1000, "fixed": True},
        {"nama": "Barang Rompakan (Kira 1 Sahaja)", "harga": 500, "fixed": True},
        {"nama": "Pistol /PCS", "harga": 500, "fixed": False},
        {"nama": "Peluru /PCS", "harga": 20, "fixed": False},
        {"nama": "Kotak Peluru", "harga": 800, "fixed": False},
    ]
    return json_ensure(SAMAN_JENAYAH_FILE, sample)

def load_custom_saman():
    return json_ensure(SAMAN_CUSTOM_FILE, [])

def save_custom_saman(data):
    json_save(SAMAN_CUSTOM_FILE, data)

def load_rekod():
    return json_ensure(REKOD_FILE, [])

def save_rekod(data):
    json_save(REKOD_FILE, data)

def load_audit():
    return json_ensure(AUDIT_FILE, [])

def save_audit(data):
    json_save(AUDIT_FILE, data)

def load_nota():
    if not os.path.exists(NOTA_FILE):
        try:
            with open(NOTA_FILE, "w", encoding="utf-8") as f:
                f.write("")
            print("INFO: Fail nota.txt tidak wujud. Fail baharu telah dicipta.")
        except Exception as e:
            print(f"ERROR: Gagal mencipta fail {NOTA_FILE}. Ralat: {e}")
            messagebox.showerror("Ralat Fail", f"Gagal mencipta fail {NOTA_FILE}. Sila pastikan anda mempunyai izin menulis. Ralat: {e}")
            return ""
    
    try:
        with open(NOTA_FILE, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"ERROR: Gagal memuatkan fail {NOTA_FILE}. Ralat: {e}")
        messagebox.showerror("Ralat Fail", f"Gagal memuatkan nota dari {NOTA_FILE}. Ralat: {e}")
        return ""

def save_nota(content):
    try:
        with open(NOTA_FILE, "w", encoding="utf-8") as f:
            f.write(content)
        print("INFO: Nota telah disimpan secara automatik.")
    except Exception as e:
        messagebox.showerror("Nota", f"Gagal simpan nota. Sila semak izin akses. Ralat: {e}")

# ------------------------- App -------------------------
class SamanApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Kalkulator Saman")
        self.geometry("1000x940")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        try:
            ctk.set_appearance_mode("light")
            ctk.set_default_color_theme("blue")
        except Exception:
            pass
        
        try:
            self.iconbitmap(resource_path("logo.ico"))
        except Exception:
            pass

        # Load data (dengan fungsi yang telah diperbaiki)
        self.saman_special_list = load_saman_special()
        self.saman_list = load_saman_list()
        self.narkotik_list = load_saman_narkotik()
        self.jenayah_list = load_saman_jenayah()
        self.custom_saman = load_custom_saman()
        self.history_records = load_rekod()
        self.audit_log = load_audit()
        self.nota_content = load_nota()

        # UI variables
        self.total_asal_var = ctk.StringVar(value="RM 0.00")
        self.total_akhir_var = ctk.StringVar(value="RM 0.00")
        self.per_member_var = ctk.StringVar(value="RM 0.00")
        
        # UI build
        self.build_ui()
        
    def build_ui(self):
        topbar = ctk.CTkFrame(self, corner_radius=10, fg_color="#F0F0F0")
        topbar.grid(row=0, column=0, sticky="ew", padx=12, pady=8)
        topbar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(topbar, text="PDAB WEST", font=("Helvetica", 16, "bold")).grid(row=0, column=0, padx=(12, 6), pady=6, sticky="w")
        
        self.global_search_entry = ctk.CTkEntry(topbar, placeholder_text=" Cari semua saman...", corner_radius=12, fg_color="#E0E0E0", text_color="#333333")
        self.global_search_entry.grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        self.global_search_entry.bind("<KeyRelease>", self.global_search)
        
        self.theme_switch = ctk.CTkSwitch(topbar, text="Dark Mode", command=self.toggle_theme)
        self.theme_switch.grid(row=0, column=2, padx=(6, 12), pady=6, sticky="e")

        self.tabs = ctk.CTkTabview(self, width=800, height=580, corner_radius=12, fg_color="#E0E0E0")
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)
        
        self.tabs.add("Saman Special")
        self.tabs.add("Saman Trafik")
        self.tabs.add("Saman Narkotik")
        self.tabs.add("Saman Jenayah")
        self.tabs.add("Saman Custom")
        self.tabs.add("Rekod Transaksi")
        self.tabs.add("Kalkulator Biasa")
        self.tabs.add("Nota")
        self.tabs.add("Hasil Carian") # Tab Hasil Carian dikekalkan

        self.setup_tab_special()
        self.setup_tab_trafik()
        self.setup_tab_narkotik()
        self.setup_tab_jenayah()
        self.setup_tab_custom()
        self.setup_tab_history()
        self.setup_tab_calculator()
        self.setup_tab_nota()
        self.setup_search_results_tab()

        self.bottom_bar_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_bar_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 10))
        self.build_bottom_bar()

        footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        footer_frame.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 8))
        ctk.CTkLabel(footer_frame, text="© Created by John Bubi", font=("Helvetica", 10), text_color="#777777").pack(pady=4)

        self.render_history()

    def toggle_theme(self):
        try:
            ctk.set_appearance_mode("dark" if self.theme_switch.get() else "light")
        except Exception:
            pass

    def build_bottom_bar(self):
        wrapper = ctk.CTkFrame(self.bottom_bar_frame, corner_radius=14, fg_color="#E0E0E0")
        wrapper.pack(fill="x", padx=12, pady=10)

        left = ctk.CTkFrame(wrapper, corner_radius=12, fg_color="#FFFFFF")
        left.pack(side="left", padx=10, pady=10, fill="x")
        ctk.CTkLabel(left, text="Jumlah Anggota", font=("Helvetica", 12, "bold"), text_color="#333333").pack(pady=(10, 4))
        self.anggota_entry = ctk.CTkEntry(left, width=120, placeholder_text="Bil", justify="center", fg_color="#F0F0F0", border_color="#CCCCCC", text_color="#333333")
        self.anggota_entry.insert(0, "1")
        self.anggota_entry.pack(padx=10, pady=(0, 12))

        mid = ctk.CTkFrame(wrapper, corner_radius=12, fg_color="#E0E0E0")
        mid.pack(side="left", expand=True, fill="x", padx=10, pady=10)
        self._stat_chip(mid, "Harga Asal", self.total_asal_var, fg_color="#d4edda", title_color="#155724", value_color="#155724")
        self._stat_chip(mid, "Jumlah Akhir", self.total_akhir_var, fg_color="#d1ecf1", title_color="#0c5460", value_color="#0c5460")
        self._stat_chip(mid, "Bahagi/Anggota", self.per_member_var, fg_color="#fff3cd", title_color="#856404", value_color="#856404")

        right = ctk.CTkFrame(wrapper, corner_radius=12, fg_color="#E0E0E0")
        right.pack(side="right", padx=10, pady=10)
        ctk.CTkButton(right, text="Kira Jumlah", command=self.kira_semua_tab,
                      height=48, corner_radius=24, font=("Helvetica", 14, "bold"),
                      fg_color="#007BFF", hover_color="#0056B3", text_color="#FFFFFF").pack(padx=12, pady=12)

    def _stat_chip(self, master, title, var, fg_color="#FFFFFF", title_color="#555555", value_color="#000000"):
        card = ctk.CTkFrame(master, corner_radius=12, fg_color=fg_color, border_color="#CCCCCC", border_width=2)
        card.pack(side="left", expand=True, fill="x", padx=8, pady=8)
        ctk.CTkLabel(card, text=title, font=("Helvetica", 12, "bold"), text_color=title_color).pack(pady=(10, 2))
        ctk.CTkLabel(card, textvariable=var, font=("Helvetica", 14, "bold"), text_color=value_color).pack(pady=(2, 10))
        return card

    def _setup_tab_generic(self, tab_title, key_name, saman_list, editable=False, show_add=False):
        root = self.tabs.tab(tab_title)
        frm = ctk.CTkFrame(root, corner_radius=12, fg_color="#F0F0F0")
        frm.pack(fill="both", expand=True, padx=10, pady=10)

        if show_add:
            self._build_add_custom(frm)

        container = ctk.CTkScrollableFrame(frm, corner_radius=12, fg_color="#FFFFFF")
        container.pack(fill="both", expand=True, padx=8, pady=6)
        setattr(self, f"{key_name}_container", container)

        setattr(self, f"chk_vars_{key_name}", [])
        setattr(self, f"qty_vars_{key_name}", [])
        setattr(self, f"mode_vars_{key_name}", [])

        self._render_saman_list(key_name, saman_list, editable)
    
    def global_search(self, event=None):
        query = self.global_search_entry.get().strip().lower()
        if not query:
            return
            
        results = []
        all_saman_lists = {
            "Saman Special": self.saman_special_list,
            "Saman Trafik": self.saman_list,
            "Saman Narkotik": self.narkotik_list,
            "Saman Jenayah": self.jenayah_list,
            "Saman Custom": self.custom_saman,
        }

        for key_name, saman_list in all_saman_lists.items():
            for saman in saman_list:
                if query in saman.get("nama", "").lower():
                    results.append({"saman": saman, "category": key_name})
        
        self.render_search_results(results)
        self.tabs.set("Hasil Carian")

    def setup_search_results_tab(self):
        root = self.tabs.tab("Hasil Carian")
        self.search_results_container = ctk.CTkScrollableFrame(root, corner_radius=12, fg_color="#F0F0F0")
        self.search_results_container.pack(fill="both", expand=True, padx=10, pady=10)

        self.chk_vars_search = []
        self.qty_vars_search = []
        self.mode_vars_search = []

    def render_search_results(self, results):
        for w in self.search_results_container.winfo_children():
            w.destroy()

        self.chk_vars_search.clear()
        self.qty_vars_search.clear()
        self.mode_vars_search.clear()
        
        if not results:
            ctk.CTkLabel(self.search_results_container, text="Tiada hasil ditemui.", font=("Helvetica", 14), text_color="#777777").pack(pady=20)
            return

        for result in results:
            saman = result["saman"]
            category = result["category"]
            
            frame = ctk.CTkFrame(self.search_results_container, corner_radius=10, fg_color="#FFFFFF")
            frame.pack(fill="x", pady=6, padx=8)

            var = ctk.BooleanVar(value=False)
            qty = ctk.IntVar(value=1)

            ctk.CTkCheckBox(frame, variable=var, text=f"[{category}] - {saman.get('nama', 'Untitled')}", text_color="#333333").pack(side="left", padx=8, pady=8)
            ctk.CTkLabel(frame, text=f"RM {float(saman.get('harga', 0)):.2f}", font=("Helvetica", 11, "bold"), text_color="#000000").pack(side="left", padx=8)

            ent = ctk.CTkEntry(frame, textvariable=qty, width=80, justify="center", corner_radius=8, fg_color="#F0F0F0", text_color="#333333")
            ent.pack(side="right", padx=6)

            mode = ctk.CTkSwitch(frame, text="Fixed", onvalue="Fixed", offvalue="Bilangan", text_color="#333333")
            if saman.get("fixed", False):
                mode.select()
                ent.configure(state="disabled")
            else:
                mode.deselect()
                ent.configure(state="normal")
            
            def _toggle_mode(m=mode, e=ent):
                try:
                    if m.get() == "Fixed":
                        e.configure(state="disabled")
                    else:
                        e.configure(state="normal")
                except Exception:
                    pass
            mode.configure(command=_toggle_mode)
            mode.pack(side="right", padx=6)

            self.chk_vars_search.append((var, saman))
            self.qty_vars_search.append(qty)
            self.mode_vars_search.append(mode)

    def _render_saman_list(self, key_name, saman_list, editable=False):
        container = getattr(self, f"{key_name}_container")
        for w in container.winfo_children():
            w.destroy()
        getattr(self, f"chk_vars_{key_name}").clear()
        getattr(self, f"qty_vars_{key_name}").clear()
        getattr(self, f"mode_vars_{key_name}").clear()

        data = list(saman_list)

        for saman in data:
            frame = ctk.CTkFrame(container, corner_radius=10, fg_color="#F0F0F0")
            frame.pack(fill="x", pady=6, padx=8)

            var = ctk.BooleanVar(value=False)
            qty = ctk.IntVar(value=1)

            ctk.CTkCheckBox(frame, variable=var, text=saman.get("nama", "Untitled"), text_color="#333333").pack(side="left", padx=8, pady=8)
            ctk.CTkLabel(frame, text=f"RM {float(saman.get('harga', 0)):.2f}", font=("Helvetica", 11, "bold"), text_color="#000000").pack(side="left", padx=8)

            ent = ctk.CTkEntry(frame, textvariable=qty, width=80, justify="center", corner_radius=8, fg_color="#FFFFFF", text_color="#333333")
            ent.pack(side="right", padx=6)

            mode = ctk.CTkSwitch(frame, text="Fixed", onvalue="Fixed", offvalue="Bilangan", text_color="#333333")
            if saman.get("fixed", False):
                mode.select()
                ent.configure(state="disabled")
            else:
                mode.deselect()
                ent.configure(state="normal")
            def _toggle_mode(m=mode, e=ent):
                try:
                    if m.get() == "Fixed":
                        e.configure(state="disabled")
                    else:
                        e.configure(state="normal")
                except Exception:
                    pass
            mode.configure(command=_toggle_mode)
            mode.pack(side="right", padx=6)

            if editable:
                ctk.CTkButton(frame, text="🗑️ Padam", fg_color="red", hover_color="#8B0000", text_color="white",
                              command=lambda s=saman: self._padam_custom(s)).pack(side="right", padx=6, pady=4)

            getattr(self, f"chk_vars_{key_name}").append((var, saman))
            getattr(self, f"qty_vars_{key_name}").append(qty)
            getattr(self, f"mode_vars_{key_name}").append(mode)

    def _padam_custom(self, saman_to_delete):
        try:
            for idx, saman in enumerate(self.custom_saman):
                if saman["nama"] == saman_to_delete["nama"]:
                    del self.custom_saman[idx]
                    save_custom_saman(self.custom_saman)
                    self._render_saman_list("custom", self.custom_saman, editable=True)
                    return
        except Exception:
            traceback.print_exc()

    def setup_tab_special(self):
        self._setup_tab_generic("Saman Special", "special", self.saman_special_list, editable=False)

    def setup_tab_trafik(self):
        self._setup_tab_generic("Saman Trafik", "trafik", self.saman_list, editable=False)

    def setup_tab_narkotik(self):
        self._setup_tab_generic("Saman Narkotik", "narkotik", self.narkotik_list, editable=False)

    def setup_tab_jenayah(self):
        self._setup_tab_generic("Saman Jenayah", "jenayah", self.jenayah_list, editable=False)

    def setup_tab_custom(self):
        root = self.tabs.tab("Saman Custom")
        frm = ctk.CTkFrame(root, corner_radius=12, fg_color="#F0F0F0")
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        
        self._build_add_custom(frm)
        
        container = ctk.CTkScrollableFrame(frm, corner_radius=12, fg_color="#FFFFFF")
        container.pack(fill="both", expand=True, padx=8, pady=6)
        setattr(self, "custom_container", container)

        setattr(self, "chk_vars_custom", [])
        setattr(self, "qty_vars_custom", [])
        setattr(self, "mode_vars_custom", [])
        self._render_saman_list("custom", self.custom_saman, editable=True)

    def _build_add_custom(self, parent):
        add_frame = ctk.CTkFrame(parent, corner_radius=10, fg_color="#FFFFFF", border_color="#CCCCCC", border_width=1)
        add_frame.pack(fill="x", padx=6, pady=6)
        ctk.CTkLabel(add_frame, text="Tambah Saman Custom:", font=("Helvetica", 12, "bold"), text_color="#333333").pack(side="left", padx=6)
        self.custom_name_entry = ctk.CTkEntry(add_frame, placeholder_text="Nama saman baru", width=260, corner_radius=8, fg_color="#F0F0F0", text_color="#333333")
        self.custom_name_entry.pack(side="left", padx=6, pady=6)
        self.custom_price_entry = ctk.CTkEntry(add_frame, placeholder_text="Harga (RM)", width=120, corner_radius=8, fg_color="#F0F0F0", text_color="#333333")
        self.custom_price_entry.pack(side="left", padx=6, pady=6)
        self.custom_fixed_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(add_frame, text="Fixed", variable=self.custom_fixed_var, text_color="#333333").pack(side="left", padx=6)
        ctk.CTkButton(add_frame, text="➕ Tambah", command=self.add_custom_saman,
                      height=36, corner_radius=18, fg_color="#4CAF50", hover_color="#45a049", text_color="#FFFFFF").pack(side="left", padx=8)

    def add_custom_saman(self):
        nama = self.custom_name_entry.get().strip()
        harga_text = self.custom_price_entry.get().strip()
        if not nama:
            messagebox.showerror("Ralat", "Sila masukkan nama saman.")
            return
        try:
            harga = float(harga_text)
        except Exception:
            messagebox.showerror("Ralat", "Harga mesti nombor (cth: 150.00).")
            return
        fixed = bool(self.custom_fixed_var.get())
        self.custom_saman.append({"nama": nama, "harga": harga, "fixed": fixed})
        save_custom_saman(self.custom_saman)
        self.custom_name_entry.delete(0, "end")
        self.custom_price_entry.delete(0, "end")
        self.custom_fixed_var.set(False)
        self._render_saman_list("custom", self.custom_saman, editable=True)
        messagebox.showinfo("Berjaya", f"Saman '{nama}' ditambah.")

    def kira_semua_tab(self):
        tab_keys = ["special", "trafik", "narkotik", "jenayah", "custom", "search"]
        jumlah = 0.0
        detail = []
        summary = {"Saman Special": 0, "Saman Trafik": 0, "Saman Narkotik": 0, "Saman Jenayah": 0, "Saman Custom": 0, "Kategori Lain": 0}

        for key_name in tab_keys:
            try:
                chk_vars = getattr(self, f"chk_vars_{key_name}")
                qty_vars = getattr(self, f"qty_vars_{key_name}")
                mode_vars = getattr(self, f"mode_vars_{key_name}", [])
            except AttributeError:
                continue
            
            for i, ((var, saman), qty_var) in enumerate(zip(chk_vars, qty_vars)):
                if var.get():
                    try:
                        mode = mode_vars[i].get() if i < len(mode_vars) else "Bilangan"
                    except Exception:
                        mode = "Bilangan"
                    try:
                        bil = int(qty_var.get())
                    except Exception:
                        bil = 1
                    harga = float(saman.get("harga", 0))
                    if mode == "Fixed":
                        subtotal = harga
                        bil_used = 1
                    else:
                        bil_used = max(1, bil)
                        subtotal = harga * bil_used
                    jumlah += subtotal
                    detail.append(f"- {saman.get('nama')} [{key_name.replace('search', 'Hasil Carian').capitalize()}] x{bil_used} : RM {subtotal:.2f}")
                    
                    category = saman.get("category", key_name)
                    if category in summary:
                        summary[category] += subtotal
                    else:
                        summary["Kategori Lain"] += subtotal

        if not detail:
            messagebox.showerror("Ralat", "Tiada saman dipilih dari mana-mana tab.")
            return

        gst = jumlah * 0.10
        akhir = jumlah - gst

        try:
            anggota = int(self.anggota_entry.get())
            if anggota <= 0:
                anggota = 1
        except Exception:
            anggota = 1
        bahagi = akhir / anggota

        self.total_asal_var.set(f"RM {jumlah:.2f}")
        self.total_akhir_var.set(f"RM {akhir:.2f}")
        self.per_member_var.set(f"RM {bahagi:.2f}")

        show_result_popup(self, detail, anggota, jumlah, gst, akhir)

        rec_text = (
            f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            + "\n".join(detail)
            + f"\n--------------------------\n"
            + f"Jumlah Asal: RM {jumlah:.2f}\n"
            + f"Jumlah GST : RM {gst:.2f}\n"
            + f"Jumlah Akhir: RM {akhir:.2f}\n"
            + f"Bahagi/anggota: RM {bahagi:.2f} ({anggota} org)"
        )
        self.history_records.append(rec_text)
        save_rekod(self.history_records)
        self.render_history()

        for key_name in tab_keys:
            try:
                for var, _ in getattr(self, f"chk_vars_{key_name}"):
                    var.set(False)
                for qty in getattr(self, f"qty_vars_{key_name}"):
                    qty.set(1)
            except Exception:
                pass

    def setup_tab_history(self):
        frm = ctk.CTkFrame(self.tabs.tab("Rekod Transaksi"), corner_radius=12, fg_color="#F0F0F0")
        frm.pack(fill="both", expand=True, padx=10, pady=10)

        dash = ctk.CTkFrame(frm, corner_radius=12, fg_color="#F0F0F0")
        dash.pack(fill="x", padx=10, pady=6)
        self.card_total = self._stat_card(dash, "📊 Jumlah Rekod", "0")
        self.card_total.pack(side="left", expand=True, fill="x", padx=6)
        self.card_sum = self._stat_card(dash, "💰 Jumlah Keseluruhan", "RM 0.00")
        self.card_sum.pack(side="left", expand=True, fill="x", padx=6)
        self.card_avg = self._stat_card(dash, "📈 Purata / Rekod", "RM 0.00")
        self.card_avg.pack(side="left", expand=True, fill="x", padx=6)

        search_frame = ctk.CTkFrame(frm, corner_radius=12, fg_color="#FFFFFF")
        search_frame.pack(fill="x", padx=10, pady=6)
        ctk.CTkLabel(search_frame, text="🔎 Cari:", font=("Helvetica", 12), text_color="#333333").pack(side="left", padx=6)
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Taip kata kunci...", corner_radius=10, fg_color="#F0F0F0", text_color="#333333")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=6)
        self.search_entry.bind("<KeyRelease>", lambda e: self.render_history())

        self.history_container = ctk.CTkScrollableFrame(frm, corner_radius=12, fg_color="#FFFFFF")
        self.history_container.pack(fill="both", expand=True, padx=10, pady=10)

        btn_frame = ctk.CTkFrame(frm, corner_radius=12, fg_color="#F0F0F0")
        btn_frame.pack(pady=6)
        ctk.CTkButton(btn_frame, text="📥 Export CSV", command=self.export_csv, height=36, corner_radius=18, fg_color="#28a745", hover_color="#218838", text_color="#FFFFFF").pack(side="left", padx=6)
        ctk.CTkButton(btn_frame, text="🗑️ Clear Semua", command=self.clear_history, fg_color="red", text_color="white", height=36, corner_radius=18).pack(side="left", padx=6)
        ctk.CTkButton(btn_frame, text="↩ Undo Padam", command=self.undo_delete, height=36, corner_radius=18, fg_color="#ffc107", hover_color="#e0a800", text_color="#333333").pack(side="left", padx=6)
        ctk.CTkButton(btn_frame, text="📜 Lihat Audit Log", command=self.show_audit, height=36, corner_radius=18, fg_color="#17a2b8", hover_color="#138496", text_color="#FFFFFF").pack(side="left", padx=6)

    def _stat_card(self, master, title, value):
        card = ctk.CTkFrame(master, corner_radius=12, fg_color="#FFFFFF", border_color="#CCCCCC", border_width=1)
        ctk.CTkLabel(card, text=title, font=("Helvetica", 12), text_color="#555555").pack(pady=(10, 4))
        lbl = ctk.CTkLabel(card, text=value, font=("Helvetica", 16, "bold"), text_color="#000000")
        lbl.pack(pady=(4, 12))
        lbl.container = card
        return lbl

    def update_dashboard(self):
        total = len(self.history_records)
        amounts = [self._parse_resit_amount(r) for r in self.history_records]
        ssum = sum(amounts)
        avg = (ssum / total) if total > 0 else 0.0
        try:
            self.card_total.configure(text=str(total))
            self.card_sum.configure(text=f"RM {ssum:.2f}")
            self.card_avg.configure(text=f"RM {avg:.2f}")
        except Exception:
            pass

    def render_history(self):
        for w in self.history_container.winfo_children():
            w.destroy()

        query = self.search_entry.get().strip().lower() if hasattr(self, "search_entry") else ""
        for idx, rec in enumerate(self.history_records):
            if query and query not in rec.lower():
                continue
            amt = self._parse_resit_amount(rec)
            if amt < 1000:
                fg = "#28a745"
            elif amt < 3000:
                fg = "#ffc107"
            else:
                fg = "#dc3545"

            card = ctk.CTkFrame(self.history_container, corner_radius=12, fg_color="#F8F9FA", border_color="#E9ECEF", border_width=1)
            card.pack(fill="x", pady=6, padx=10)

            left = ctk.CTkFrame(card, fg_color="transparent")
            left.pack(side="left", fill="both", expand=True, padx=8, pady=8)
            ctk.CTkLabel(left, text=rec, justify="left", anchor="w", text_color="#495057").pack(fill="x", padx=6, pady=4)

            right = ctk.CTkFrame(card, width=140, fg_color="transparent")
            right.pack(side="right", padx=8, pady=8)
            ctk.CTkLabel(right, text=f"RM {amt:.2f}", text_color=fg, font=("Helvetica", 14, "bold")).pack(pady=(6, 6))
            ctk.CTkButton(right, text="❌ Padam", width=90, fg_color="red", text_color="white",
                          command=lambda i=idx: self.delete_record(i)).pack(pady=4)
        self.update_dashboard()

    def _parse_resit_amount(self, rec_text):
        for ln in rec_text.splitlines():
            if "Jumlah Akhir" in ln or "Jumlah:" in ln:
                parts = ln.replace(",", "").split("RM")
                if len(parts) >= 2:
                    try:
                        return float(parts[-1].strip())
                    except:
                        continue
        for ln in rec_text.splitlines()[::-1]:
            if "RM" in ln:
                try:
                    return float(ln.split("RM")[-1].strip())
                except:
                    continue
        return 0.0

    def delete_record(self, idx):
        if 0 <= idx < len(self.history_records):
            if not messagebox.askyesno("Pasti?", "Padam rekod ini?"):
                return
            rec = self.history_records[idx]
            self.audit_log.append({"rekod": rec, "masa": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            save_audit(self.audit_log)
            del self.history_records[idx]
            save_rekod(self.history_records)
            self.render_history()

    def undo_delete(self):
        if not self.audit_log:
            messagebox.showinfo("Undo", "Tiada rekod untuk dipulihkan.")
            return
        last = self.audit_log.pop()
        rec = last.get("rekod", "")
        if rec:
            self.history_records.append(rec)
            save_rekod(self.history_records)
            save_audit(self.audit_log)
            self.render_history()
            messagebox.showinfo("Undo", "Rekod dipulihkan semula.")

    def show_audit(self):
        win = Toplevel(self)
        win.title("Audit Log")
        win.geometry("720x480")
        frame = ctk.CTkScrollableFrame(win, corner_radius=12, fg_color="#F0F0F0")
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        if not self.audit_log:
            ctk.CTkLabel(frame, text="Tiada rekod audit.", font=("Helvetica", 12), text_color="#333333").pack(pady=10)
            return
        for item in reversed(self.audit_log):
            card = ctk.CTkFrame(frame, corner_radius=10, fg_color="#FFFFFF", border_color="#CCCCCC", border_width=1)
            card.pack(fill="x", pady=6, padx=6)
            header = item.get("masa", "-")
            ctk.CTkLabel(card, text=header, font=("Helvetica", 11, "bold"), text_color="#555555").pack(anchor="w", padx=6, pady=(6, 0))
            ctk.CTkLabel(card, text=item.get("rekod", ""), justify="left", anchor="w", text_color="#495057").pack(fill="x", padx=6, pady=(2, 8))

    def clear_history(self):
        if not messagebox.askyesno("Pasti?", "Padam semua rekod?"):
            return
        for rec in self.history_records:
            self.audit_log.append({"rekod": rec, "masa": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
        save_audit(self.audit_log)
        self.history_records.clear()
        save_rekod(self.history_records)
        self.render_history()
        messagebox.showinfo("Clear", "Semua rekod dipindahkan ke Audit Log dan dihapuskan.")

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                for rec in self.history_records:
                    f.write(rec.replace("\n", ", ") + "\n")
            messagebox.showinfo("Export CSV", "Rekod berjaya dieksport sebagai CSV.")
        except Exception as e:
            messagebox.showerror("Export CSV", f"Gagal eksport: {e}")

    def setup_tab_calculator(self):
        frm = ctk.CTkFrame(self.tabs.tab("Kalkulator Biasa"), corner_radius=12, fg_color="#F0F0F0")
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        self.calc_var = ctk.StringVar(value="")
        self.calc_display = ctk.CTkEntry(frm, textvariable=self.calc_var, font=("Helvetica", 22), justify="right", corner_radius=10, fg_color="#FFFFFF", text_color="#000000")
        self.calc_display.pack(fill="x", padx=10, pady=8)
        grid = ctk.CTkFrame(frm, corner_radius=10, fg_color="#F0F0F0")
        grid.pack(padx=10, pady=6, fill="both", expand=True)

        buttons = [
            ("7", 0, 0), ("8", 0, 1), ("9", 0, 2), ("/", 0, 3),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("*", 1, 3),
            ("1", 2, 0), ("2", 2, 1), ("3", 2, 2), ("-", 2, 3),
            ("0", 3, 0), (".", 3, 1), ("C", 3, 2), ("+", 3, 3),
            ("=", 4, 0, 4),
        ]
        for btn in buttons:
            text = btn[0]; row = btn[1]; col = btn[2]
            colspan = btn[3] if len(btn) == 4 else 1
            b = ctk.CTkButton(grid, text=text, height=60, corner_radius=10, command=lambda t=text: self.calc_click(t), fg_color="#E0E0E0", hover_color="#CCCCCC", text_color="#333333")
            b.grid(row=row, column=col, columnspan=colspan, padx=6, pady=6, sticky="nsew")
        
        eq_button = grid.winfo_children()[-1]
        eq_button.configure(fg_color="#007BFF", hover_color="#0056B3", text_color="#FFFFFF")

        for i in range(4):
            grid.columnconfigure(i, weight=1)

    def calc_click(self, key):
        if key == "C":
            self.calc_var.set("")
        elif key == "=":
            expr = self.calc_var.get()
            try:
                result = str(eval(expr))
                self.calc_var.set(result)
            except Exception:
                self.calc_var.set("Error")
        else:
            self.calc_var.set(self.calc_var.get() + key)

    def setup_tab_nota(self):
        frm = ctk.CTkFrame(self.tabs.tab("Nota"), corner_radius=12, fg_color="#F0F0F0")
        frm.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(frm, text="Nota", font=("Helvetica", 13, "bold"), text_color="#333333").pack(anchor="w", padx=8, pady=(2, 6))
        self.nota_text = ctk.CTkTextbox(frm, corner_radius=10, height=600, fg_color="#FFFFFF", text_color="#000000", border_color="#CCCCCC", border_width=1)
        self.nota_text.pack(fill="both", expand=True, padx=8, pady=8)

        self.nota_text.insert("1.0", self.nota_content)
        
        self._nota_job = None
        def on_key(_e=None):
            if self._nota_job:
                self.after_cancel(self._nota_job)
            self._nota_job = self.after(800, lambda: save_nota(self.nota_text.get("1.0", "end-1c")))
        self.nota_text.bind("<KeyRelease>", on_key)

# ------------------------- Run -------------------------
if __name__ == "__main__":
    app = SamanApp()
    app.mainloop()