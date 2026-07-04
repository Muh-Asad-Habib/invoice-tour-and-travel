# 🕌 Invoice Manager — Tour & Travel

Aplikasi web manajemen invoice berbasis **Python Flask**.
Data disimpan langsung ke file Excel — tidak memerlukan database tambahan.

> **Repositori:** [github.com/Muh-Asad-Habib/invoice-tour-and-travel](https://github.com/Muh-Asad-Habib/invoice-tour-and-travel)

> **Catatan:** Semua informasi sensitif (nomor rekening, nomor telepon, nama direktur, data pelanggan)
> **tidak disertakan** di repositori ini. Lihat bagian [Konfigurasi `.env`](#️-konfigurasi-env) di bawah.

---

## ✨ Fitur

| Fitur | Keterangan |
|---|---|
| **Dashboard** | Statistik invoice (total, lunas, belum lunas, sisa piutang, diskon) + progress bar pelunasan + pencarian real-time |
| **Rekap & Laporan** | Ringkasan keuangan, rekap per bulan, per paket, per agen; termasuk kolom diskon |
| **Buat Invoice** | Form dengan 4 langkah: Info → Booking Seat → Pelunasan → Simpan |
| **Edit Invoice** | Ubah semua data yang sudah tersimpan |
| **Lihat & Cetak** | Tampilan invoice persis seperti Excel; cetak ke printer atau simpan PDF |
| **Hapus Invoice** | Hapus data permanen dari Excel |
| **Sidebar Collapsible** | Sidebar bisa diperkecil menjadi ikon saja (status tersimpan di browser) |

---

## 🚀 Cara Menjalankan

### ✅ Cara Termudah — Double-click `jalankan.bat`
1. Salin `.env.example` → `.env` lalu isi dengan data asli (lihat [Konfigurasi `.env`](#️-konfigurasi-env))
2. Letakkan file Excel data (`invoice_data.xlsx`) di folder ini
3. Double-click file **`jalankan.bat`**
4. Browser otomatis terbuka di `http://127.0.0.1:5000`

> `jalankan.bat` otomatis mengecek Python dan menginstall dependencies.

---

### 🔧 Cara Manual (Terminal / CMD)

**1. Salin dan isi konfigurasi:**
```bash
copy .env.example .env
# lalu edit .env dengan data asli perusahaan Anda
```

**2. Install dependencies:**
```bash
pip install -r requirements.txt
```

**3. Jalankan server:**
```bash
python app.py
```

**4. Buka browser:**
```
http://127.0.0.1:5000
```

---

## 🔐 Konfigurasi `.env`

File `.env` berisi semua informasi sensitif dan **tidak di-commit ke GitHub**.  
Buat file `.env` dengan menyalin `.env.example`:

```bash
copy .env.example .env   # Windows
cp .env.example .env     # Linux/Mac
```

Kemudian isi nilai sebenarnya:

| Variabel | Keterangan |
|---|---|
| `SECRET_KEY` | Flask secret key (gunakan string acak yang panjang) |
| `COMPANY_NAME` | Nama lengkap perusahaan |
| `COMPANY_SHORT` | Nama singkat untuk nomor invoice (misal: `PT. NAMA`) |
| `COMPANY_ADDRESS_1` | Alamat baris 1 |
| `COMPANY_ADDRESS_2` | Alamat baris 2 (kota, provinsi, kode pos) |
| `COMPANY_PHONE` | Nomor telepon perusahaan |
| `BANK_BSI_NAME` | Nama pemilik rekening BSI |
| `BANK_BSI_NO` | Nomor rekening BSI |
| `BANK_BRI_NAME` | Nama pemilik rekening BRI |
| `BANK_BRI_NO` | Nomor rekening BRI (kosongkan jika tidak ada) |
| `DIRECTOR_NAME` | Nama penandatangan invoice |
| `DIRECTOR_TITLE` | Jabatan penandatangan |

> 💡 **Generate SECRET_KEY yang kuat:**
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

---

## 📊 File Data Excel

File Excel (`invoice_data.xlsx`) berisi **data pelanggan nyata** sehingga  
**dikecualikan dari repositori** (lihat `.gitignore`).

**Backup data:**
- Cukup salin/copy file Excel data Anda
- Simpan di Google Drive, OneDrive, atau media penyimpanan lain
- **Jangan** upload ke GitHub publik

---

## 📋 Persyaratan

- **Python 3.9+**
- Library (otomatis diinstall via `requirements.txt`):
  - `flask`
  - `openpyxl`
  - `python-dotenv`
  - `Pillow` (untuk membuat gambar placeholder)

---

## 🖼️ Gambar Logo, Tanda Tangan & Stempel

Gambar yang disertakan di repositori adalah **placeholder generik** (tanpa identitas perusahaan).  
Ganti dengan gambar asli perusahaan Anda:

| File | Ukuran | Keterangan |
|---|---|---|
| `static/images/image1.png` | 240 × 278 px | Logo perusahaan |
| `static/images/image2.png` | 293 × 168 px | Tanda tangan direktur |
| `static/images/image3.png` | 510 × 490 px | Stempel perusahaan |

> Format: **PNG dengan background transparan (RGBA)** agar tampil rapi di invoice.

Untuk membuat ulang gambar placeholder:
```bash
python create_images.py
```

---

## 📁 Struktur Proyek

```
Invoice/
│
├── app.py                    ← Server Flask (logika utama)
├── invoice_data.xlsx         ← Template Excel kosong (siap pakai)
├── create_template.py        ← Script buat ulang template Excel kosong
├── create_images.py          ← Script buat gambar placeholder logo/ttd/stempel
│
├── .env.example              ← Contoh konfigurasi (salin ke .env)
├── .env                      ← Konfigurasi sensitif (TIDAK di-commit)
├── requirements.txt          ← Daftar dependencies Python
├── jalankan.bat              ← Launcher Windows (double-click)
├── .gitignore
│
├── templates/
│   ├── base.html             ← Layout utama (sidebar, topbar)
│   ├── index.html            ← Dashboard & daftar invoice
│   ├── form_invoice.html     ← Form tambah / edit invoice
│   ├── rekap.html            ← Halaman rekap & laporan
│   └── view_invoice.html     ← Tampilan cetak invoice
│
└── static/
    └── images/
        ├── image1.png        ← Logo perusahaan (placeholder — ganti dengan asli)
        ├── image2.png        ← Tanda tangan (placeholder — ganti dengan asli)
        └── image3.png        ← Stempel perusahaan (placeholder — ganti dengan asli)
```

---

## 💾 Struktur Data Excel

File `invoice_data.xlsx` (template kosong yang disertakan) memiliki 4 sheet:

| Sheet | Kolom Utama |
|---|---|
| **Data Invoice** | No, Tanggal, No Surat, Nama, HP, Keberangkatan, Paket, Program, Agen, Tanggal Cetak, Diskon |
| **Detail Booking Seat** | No Invoice, No Urut, Tanggal, Deskripsi, Kuantitas, Harga, Jumlah |
| **Detail Pelunasan** | No Invoice, No Urut, Tanggal, Waktu, No Invoice Transfer, Sumber Dana, Tujuan Transfer, Jumlah |
| **INVOICE** | Sheet referensi (tidak digunakan langsung oleh aplikasi) |

> Untuk membuat ulang template kosong: `python create_template.py`

---

## 🖥️ Halaman Aplikasi

### Dashboard (`/`)
- 4 stat card: Total Invoice · Lunas · Belum Lunas · Sisa Piutang
- Mini-stats: Total Harga · Diskon · Dibayar · Sisa Piutang
- Progress bar pelunasan (warna dinamis)
- Tabel invoice dengan pencarian real-time
- Kolom: Tanggal, No. Surat, Nama, Keberangkatan, Paket, Harga, Diskon, Dibayar, Sisa, Status

### Rekap & Laporan (`/rekap`)
- Ringkasan keuangan: Total Harga · **Diskon** · Dibayar · Sisa
- Progress pembayaran global (termasuk diskon)
- Rekap per bulan (dengan kolom diskon)
- Rekap per paket & per agen
- Daftar invoice belum lunas (dengan kolom diskon)

### Form Invoice (`/invoice/new`, `/invoice/<n>/edit`)
- **Step 1** — Info dasar (nama, tanggal, paket, agen, diskon, dll.)
- **Step 2** — Detail Booking Seat (min. 3 baris, bisa tambah tak terbatas)
- **Step 3** — Keterangan Pelunasan (min. 3 baris, bisa tambah tak terbatas)
- **Step 4** — Ringkasan otomatis (kalkulasi real-time)

### Cetak Invoice (`/invoice/<n>`)
- Layout persis seperti template Excel
- Font Times New Roman, ukuran dan warna sesuai aslinya
- Logo, stempel, dan tanda tangan otomatis tampil
- Status **LUNAS** / **BELUM LUNAS** dengan warna merah/hijau

---

## ⚠️ Catatan Penting

- Jangan buka `invoice_data.xlsx` di Excel **bersamaan** dengan server yang berjalan — data bisa konflik
- **Backup** cukup copy file `invoice_data.xlsx`
- Kalkulasi **sisa** = Total Harga − Diskon − Total Dibayar
- Invoice berstatus **LUNAS** jika sisa ≤ 0

---

## 🛠️ Tech Stack

| Komponen | Teknologi |
|---|---|
| Backend | Python 3, Flask |
| Penyimpanan Data | openpyxl (baca/tulis Excel) |
| Frontend | HTML5, Bootstrap 5.3, Bootstrap Icons |
| Font | Inter (Google Fonts) |
| Deployment | Localhost (development server) |
