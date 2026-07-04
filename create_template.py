"""
Jalankan script ini untuk membuat file template Excel kosong.
Gunakan template ini sebagai data awal aplikasi.

Cara pakai:
    python create_template.py
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import os

HEADER_FILL  = PatternFill(start_color='D9E2F3', end_color='D9E2F3', fill_type='solid')
HEADER_FONT  = Font(bold=True, name='Calibri', size=11)
HEADER_ALIGN = Alignment(horizontal='center', vertical='center', wrap_text=True)
THIN_BORDER  = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'),  bottom=Side(style='thin')
)


def style_header_row(ws, col_widths=None):
    for cell in ws[1]:
        cell.font  = HEADER_FONT
        cell.fill  = HEADER_FILL
        cell.alignment = HEADER_ALIGN
        cell.border = THIN_BORDER
    ws.row_dimensions[1].height = 30
    if col_widths:
        for col_letter, width in col_widths.items():
            ws.column_dimensions[col_letter].width = width


def create_template(filename='invoice_data.xlsx'):
    wb = Workbook()
    wb.remove(wb.active)  # Hapus sheet default

    # ── Sheet 1: Data Invoice ─────────────────────────────────────────────────
    ws1 = wb.create_sheet('Data Invoice')
    ws1.append([
        'No', 'Tanggal', 'No Surat', 'Bulan', 'Tahun',
        'Nama', 'HP', 'Keberangkatan', 'Paket', 'Program',
        'Agen', 'Tanggal Cetak', 'Diskon'
    ])
    style_header_row(ws1, {
        'A': 5, 'B': 14, 'C': 14, 'D': 10, 'E': 7,
        'F': 25, 'G': 15, 'H': 18, 'I': 18, 'J': 18,
        'K': 18, 'L': 14, 'M': 14,
    })
    ws1.freeze_panes = 'A2'

    # ── Sheet 2: Detail Booking Seat ─────────────────────────────────────────
    ws2 = wb.create_sheet('Detail Booking Seat')
    ws2.append([
        'No Invoice', 'No Urut', 'Tanggal',
        'Deskripsi', 'Kuantitas', 'Harga', 'Jumlah'
    ])
    style_header_row(ws2, {
        'A': 12, 'B': 10, 'C': 14,
        'D': 30, 'E': 12, 'F': 16, 'G': 16,
    })
    ws2.freeze_panes = 'A2'

    # ── Sheet 3: Detail Pelunasan ─────────────────────────────────────────────
    ws3 = wb.create_sheet('Detail Pelunasan')
    ws3.append([
        'No Invoice', 'No Urut', 'Tanggal', 'Waktu',
        'No Invoice Transfer', 'Sumber Dana', 'Tujuan Transfer', 'Jumlah'
    ])
    style_header_row(ws3, {
        'A': 12, 'B': 10, 'C': 14, 'D': 10,
        'E': 22, 'F': 18, 'G': 22, 'H': 16,
    })
    ws3.freeze_panes = 'A2'

    # ── Sheet 4: INVOICE (referensi kosong) ───────────────────────────────────
    ws4 = wb.create_sheet('INVOICE')
    ws4['A1'] = 'Template INVOICE — dikelola oleh aplikasi web'
    ws4['A1'].font = Font(italic=True, color='808080')

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    wb.save(path)
    print(f'✅ Template berhasil dibuat: {path}')
    print()
    print('Langkah selanjutnya:')
    print(f'  1. Salin .env.example → .env')
    print(f'  2. Set EXCEL_FILE={filename} di .env')
    print(f'  3. Jalankan python app.py')


if __name__ == '__main__':
    create_template()

