import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import webbrowser, os
from PIL import Image, ImageTk

# =====================================================
# LIBRARY PDF (EXPORT NOTA)
# =====================================================
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


# ==========================
# WARNA TEMA (TKINTER UI)
# ==========================
BG_MAIN = "#F4F1EE"
CARD_BG = "#FFFFFF"

MAKANAN_CLR = "#FFE0B2"
MINUMAN_CLR = "#BBDEFB"
SNACK_CLR   = "#E1BEE7"

BTN_ADD = "#4CAF50"
BTN_NOTE = "#424242"
CASH_CLR = "#81C784"
QRIS_CLR = "#64B5F6"


# =====================================================
# ENCAPSULATION
# =====================================================
class Produk:
    def __init__(self, nama, harga, gambar):
        self.__nama = nama
        self.__harga = harga
        self.__gambar = gambar

    def get_nama(self):
        return self.__nama

    def get_harga(self):
        return self.__harga

    def get_gambar(self):
        return self.__gambar

    # POLYMORPHISM
    def hitung_subtotal(self, qty):
        return self.__harga * qty


# =====================================================
# INHERITANCE
# =====================================================
class Makanan(Produk): pass
class Minuman(Produk): pass
class Snack(Produk): pass


# =====================================================
# APLIKASI KASIR
# =====================================================
class KasirApp:
    def __init__(self, root):
        self.root = root
        root.title("Kasir Mahasiswa Multi-Item")
        root.geometry("1200x780")
        root.configure(bg=BG_MAIN)

        self.cart = []
        self.metode = tk.StringVar(value="Cash")

        self.setup_ui()
        self.setup_menu()

    # ==========================
    # UI
    # ==========================
    def setup_ui(self):
        tk.Label(self.root, text="APLIKASI KASIR MULTI ITEM",
                 font=("Segoe UI", 18, "bold"), bg=BG_MAIN).pack(pady=10)

        tk.Label(self.root, text="Nama Pemesan",
                 font=("Segoe UI", 11, "bold"), bg=BG_MAIN).pack()

        self.entry_nama = tk.Entry(self.root, width=30)
        self.entry_nama.pack(pady=5)

        self.frame_menu = tk.Frame(self.root, bg=BG_MAIN)
        self.frame_menu.pack(pady=10)

        self.frame_pay = tk.LabelFrame(self.root, text="Metode Pembayaran",
                                       font=("Segoe UI", 11, "bold"), bg=BG_MAIN)
        self.frame_pay.pack(pady=15)

        self.btn_cash = tk.Button(self.frame_pay, text="CASH",
                                  width=18, height=4,
                                  font=("Segoe UI", 14, "bold"),
                                  bg=CASH_CLR,
                                  command=lambda: self.pilih_metode("Cash"))
        self.btn_cash.grid(row=0, column=0, padx=20)

        self.btn_qris = tk.Button(self.frame_pay, text="QRIS",
                                  width=18, height=4,
                                  font=("Segoe UI", 14, "bold"),
                                  bg="#E0E0E0",
                                  command=lambda: self.pilih_metode("QRIS"))
        self.btn_qris.grid(row=0, column=1, padx=20)

        tk.Button(self.root, text="BUAT NOTA (HTML + PDF)",
                  font=("Segoe UI", 12, "bold"),
                  bg=BTN_NOTE, fg="white",
                  width=28, height=2,
                  command=self.buat_nota).pack(pady=15)

    # ==========================
    # MENU
    # ==========================
    def setup_menu(self):
        self.makanan = {
            "Nasi Goreng": Makanan("Nasi Goreng", 15000, "Nasi Goreng.jpg"),
            "Mie Goreng": Makanan("Mie Goreng", 13000, "Mie goreng.jpeg"),
            "Ayam Geprek": Makanan("Ayam Geprek", 18000, "Ayam Geprek.jpeg"),
            "Bakso": Makanan("Bakso", 12000, "Bakso.jpeg"),
            "Nasi Pecel": Makanan("Nasi Pecel", 10000, "Nasi Pecel.jpeg"),
            "Siomay": Makanan("Siomay", 12000, "Siomay.jpeg")
        }

        self.minuman = {
            "Air Mineral": Minuman("Air Mineral", 5000, "Air Mineral.jpeg"),
            "Es Teh": Minuman("Es Teh", 5000, "Es Teh.jpeg"),
            "Es Jeruk": Minuman("Es Jeruk", 7000, "Es Jeruk.jpeg"),
            "Kopi": Minuman("Kopi", 10000, "Kopi.jpeg"),
            "Jus Alpukat": Minuman("Jus Alpukat", 12000, "Jus Alpukat.jpeg"),
            "Susu Coklat": Minuman("Susu Coklat", 8000, "Susu Coklat.jpeg")
        }

        self.snack = {
            "Donat": Snack("Donat", 8000, "Donat.jpeg"),
            "Pisang Keju": Snack("Pisang Keju", 10000, "Pisang Keju.jpeg")
        }

        self.create_card("Makanan", self.makanan, MAKANAN_CLR, 0)
        self.create_card("Minuman", self.minuman, MINUMAN_CLR, 1)
        self.create_card("Snack", self.snack, SNACK_CLR, 2)

    # ==========================
    # CARD MENU PRODUK
    # ==========================
    def create_card(self, title, data, color, col):
        card = tk.Frame(self.frame_menu, bg=CARD_BG,
                        highlightbackground=color, highlightthickness=3)
        card.grid(row=0, column=col, padx=15)

        tk.Label(card, text=title,
                 font=("Segoe UI", 12, "bold"), bg=color).pack(fill="x")

        var = tk.StringVar(value=list(data.keys())[0])
        tk.OptionMenu(card, var, *data.keys()).pack(pady=5)

        lbl_img = tk.Label(card, bg=CARD_BG)
        lbl_img.pack()

        entry_qty = tk.Entry(card, width=5, justify="center")
        entry_qty.pack(pady=4)

        tk.Button(card, text="Tambah",
                  bg=BTN_ADD, fg="white",
                  font=("Segoe UI", 10, "bold"),
                  command=lambda: self.tambah_item(data, var, entry_qty)
                  ).pack(pady=6)

        def update_img(*args):
            try:
                img = Image.open(data[var.get()].get_gambar()).resize((140, 100))
                img = ImageTk.PhotoImage(img)
                lbl_img.config(image=img)
                lbl_img.image = img
            except:
                lbl_img.config(text="No Image")

        var.trace_add("write", update_img)
        update_img()

    # ==========================
    # MENAMBAHKAN ITEM KE KERANJANG
    # ==========================
    def tambah_item(self, data, var, entry):
        try:
            qty = int(entry.get())
            self.cart.append((data[var.get()], qty))
            entry.delete(0, tk.END)
            messagebox.showinfo("Sukses", "Item ditambahkan")
        except:
            messagebox.showerror("Error", "Jumlah tidak valid")

    def pilih_metode(self, metode):
        self.metode.set(metode)
        self.btn_cash.config(bg=CASH_CLR if metode == "Cash" else "#E0E0E0")
        self.btn_qris.config(bg=QRIS_CLR if metode == "QRIS" else "#E0E0E0")

    # ==========================
    # NOTA HTML + PDF
    # ==========================
    def buat_nota(self):
        if not self.cart:
            messagebox.showwarning("Peringatan", "Belum ada item")
            return

        total = 0
        data_pdf = [["Item", "Jumlah", "Harga", "Subtotal"]]

        for p, q in self.cart:
            subtotal = p.hitung_subtotal(q)
            total += subtotal
            data_pdf.append([
                p.get_nama(),
                q,
                f"Rp {p.get_harga():,}",
                f"Rp {subtotal:,}"
            ])

        data_pdf.append(["", "", "TOTAL", f"Rp {total:,}"])

        # ================= PDF =================
        filename = "nota.pdf"
        pdf = SimpleDocTemplate(filename, pagesize=A4)
        styles = getSampleStyleSheet()

        elements = []
        elements.append(Paragraph("<b>NOTA PEMBELIAN</b>", styles["Title"]))
        elements.append(Paragraph(f"Nama: {self.entry_nama.get()}", styles["Normal"]))
        elements.append(Paragraph(
            f"Tanggal: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", styles["Normal"]))
        elements.append(Paragraph(f"Metode: {self.metode.get()}", styles["Normal"]))
        elements.append(Paragraph("<br/>", styles["Normal"]))

        table = Table(data_pdf, colWidths=[150, 50, 120, 120])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.grey),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 1, colors.black),
            ("ALIGN", (1,1), (-1,-1), "RIGHT"),
            ("BACKGROUND", (0,-1), (-1,-1), colors.lightgrey)
        ]))

        elements.append(table)
        pdf.build(elements)

        webbrowser.open(os.path.abspath(filename))
        self.cart.clear()


# ==========================
# MAIN PROGRAM UTAMA
# ==========================
root = tk.Tk()
KasirApp(root)
root.mainloop()
