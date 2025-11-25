import sqlite3
import tkinter as tk
import tkinter.messagebox as msg
from tkinter import ttk

def koneksi():
    return sqlite3.connect("prediksi.db")

def create_table():
    con = koneksi()
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS nilai_siswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            biologi INTEGER,
            fisika INTEGER,
            inggris INTEGER,
            prediksi TEXT
        )
    """)
    con.commit()
    con.close()

def insert_siswa(nama, bio, fis, ing, prediksi):
    con = koneksi()
    cur = con.cursor()
    cur.execute("""
        INSERT INTO nilai_siswa (nama, biologi, fisika, inggris, prediksi)
        VALUES (?, ?, ?, ?, ?)
    """, (nama, bio, fis, ing, prediksi))
    con.commit()
    rowid = cur.lastrowid
    con.close()
    return rowid

def update_siswa(id_siswa, nama, bio, fis, ing, prediksi):
    con = koneksi()
    cur = con.cursor()
    cur.execute("""
        UPDATE nilai_siswa 
        SET nama=?, biologi=?, fisika=?, inggris=?, prediksi=? 
        WHERE id=?
    """, (nama, bio, fis, ing, prediksi, id_siswa))
    con.commit()
    con.close()

def delete_siswa(id_siswa):
    con = koneksi()
    cur = con.cursor()
    cur.execute("DELETE FROM nilai_siswa WHERE id=?", (id_siswa,))
    con.commit()
    con.close()

def read_siswa():
    con = koneksi()
    cur = con.cursor()
    cur.execute("SELECT id, nama, biologi, fisika, inggris, prediksi FROM nilai_siswa ORDER BY id")
    rows = cur.fetchall()
    con.close()
    return rows

create_table()

class PrediksiFakultas(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Aplikasi Prediksi Fakultas - CRUD")
        self.geometry("750x520")
        self.configure(bg="white")

        self.selected_id = None  # id row yg dipilih

        frm = tk.Frame(self, bg="white", padx=12, pady=12)
        frm.pack(padx=16, pady=12, fill="x")

        tk.Label(frm, text="Nama:", bg="white").grid(row=0, column=0, sticky="w")
        self.ent_nama = tk.Entry(frm, width=30)
        self.ent_nama.grid(row=0, column=1, padx=6, pady=6)

        tk.Label(frm, text="Biologi:", bg="white").grid(row=1, column=0, sticky="w")
        self.ent_bio = tk.Entry(frm, width=30)
        self.ent_bio.grid(row=1, column=1, padx=6, pady=6)

        tk.Label(frm, text="Fisika:", bg="white").grid(row=2, column=0, sticky="w")
        self.ent_fis = tk.Entry(frm, width=30)
        self.ent_fis.grid(row=2, column=1, padx=6, pady=6)

        tk.Label(frm, text="Inggris:", bg="white").grid(row=3, column=0, sticky="w")
        self.ent_ing = tk.Entry(frm, width=30)
        self.ent_ing.grid(row=3, column=1, padx=6, pady=6)

        btn_frame = tk.Frame(frm, bg="white")
        btn_frame.grid(row=4, column=0, columnspan=2, pady=(6, 0))

        tk.Button(btn_frame, text="Submit", width=10, command=self.insert_data).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Refresh", width=10, command=self.read_data).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Update", width=10, command=self.update_data).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Delete", width=10, command=self.delete_data).pack(side="left", padx=6)

        cols = ("id", "nama", "bio", "fis", "ing", "prediksi")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=12)

        for col in cols:
            self.tree.heading(col, text=col.upper())

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("nama", width=180)
        self.tree.column("bio", width=80, anchor="center")
        self.tree.column("fis", width=80, anchor="center")
        self.tree.column("ing", width=80, anchor="center")
        self.tree.column("prediksi", width=120)

        self.tree.pack(padx=16, pady=(0, 12), fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        self.read_data()

    def clear_inputs(self):
        self.ent_nama.delete(0, tk.END)
        self.ent_bio.delete(0, tk.END)
        self.ent_fis.delete(0, tk.END)
        self.ent_ing.delete(0, tk.END)

    def validate_inputs(self):
        nama = self.ent_nama.get().strip()
        bio = self.ent_bio.get().strip()
        fis = self.ent_fis.get().strip()
        ing = self.ent_ing.get().strip()

        if not nama or not bio or not fis or not ing:
            msg.showwarning("Peringatan", "Semua data harus diisi.")
            return None
        try:
            bio = int(bio)
            fis = int(fis)
            ing = int(ing)
        except:
            msg.showerror("Error", "Nilai harus berupa angka.")
            return None

        return nama, bio, fis, ing

    def insert_data(self):
        val = self.validate_inputs()
        if not val:
            return
        
        nama, bio, fis, ing = val

        if bio > fis and bio > ing:
            pred = "Kedokteran"
        elif fis > bio and fis > ing:
            pred = "Teknik"
        else:
            pred = "Bahasa"

        new_id = insert_siswa(nama, bio, fis, ing, pred)
        msg.showinfo("Berhasil", f"Data berhasil disimpan! (ID = {new_id})")

        self.read_data()
        self.clear_inputs()


    def on_tree_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return

        item = self.tree.item(sel[0])
        id_siswa, nama, bio, fis, ing, _ = item["values"]

        self.selected_id = id_siswa

        self.clear_inputs()
        self.ent_nama.insert(0, nama)
        self.ent_bio.insert(0, bio)
        self.ent_fis.insert(0, fis)
        self.ent_ing.insert(0, ing)


    def read_data(self):
        for x in self.tree.get_children():
            self.tree.delete(x)

        rows = read_siswa()
        for r in rows:
            self.tree.insert("", tk.END, values=r)


    def update_data(self):
        if not self.selected_id:
            msg.showwarning("Peringatan", "Pilih data terlebih dahulu.")
            return

        val = self.validate_inputs()
        if not val:
            return

        nama, bio, fis, ing = val

        if bio > fis and bio > ing:
            pred = "Kedokteran"
        elif fis > bio and fis > ing:
            pred = "Teknik"
        elif ing > bio and ing > fis:
            pred = "Bahasa"
        else:
            pred = "Belum Dapat Di Prediksi"

        update_siswa(self.selected_id, nama, bio, fis, ing, pred)

        msg.showinfo("Berhasil", "Data berhasil diupdate!")

        self.selected_id = None
        self.read_data()
        self.clear_inputs()


    def delete_data(self):
        if not self.selected_id:
            msg.showwarning("Peringatan", "Pilih data yang ingin dihapus.")
            return

        if msg.askyesno("Konfirmasi", "Yakin ingin menghapus data ini?"):
            delete_siswa(self.selected_id)

            msg.showinfo("Berhasil", "Data berhasil dihapus!")
            self.selected_id = None
            self.read_data()
            self.clear_inputs()

if __name__ == "__main__":
    app = PrediksiFakultas()
    app.mainloop()
