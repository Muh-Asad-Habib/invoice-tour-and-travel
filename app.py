from flask import Flask, render_template, request, redirect, url_for, flash
from openpyxl import load_workbook
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-secret-key-in-env')

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE = os.path.join(BASE_DIR, os.environ.get('EXCEL_FILE', 'invoice_data.xlsx'))

# ─── Company config (from .env) ─────────────────────────────────────────────
COMPANY = {
    'name':           os.environ.get('COMPANY_NAME',     'NAMA TOUR & TRAVEL'),
    'short_name':     os.environ.get('COMPANY_SHORT',    'PT. PERUSAHAAN'),
    'address_1':      os.environ.get('COMPANY_ADDRESS_1',''),
    'address_2':      os.environ.get('COMPANY_ADDRESS_2',''),
    'phone':          os.environ.get('COMPANY_PHONE',    ''),
    'city':           os.environ.get('COMPANY_CITY',     'KOTA ANDA'),
    'bank_bsi_name':  os.environ.get('BANK_BSI_NAME',   ''),
    'bank_bsi_no':    os.environ.get('BANK_BSI_NO',     ''),
    'bank_bri_name':  os.environ.get('BANK_BRI_NAME',   ''),
    'bank_bri_no':    os.environ.get('BANK_BRI_NO',     ''),
    'director_name':  os.environ.get('DIRECTOR_NAME',   ''),
    'director_title': os.environ.get('DIRECTOR_TITLE',  'DIREKTUR UMUM'),
}

@app.context_processor
def inject_company():
    """Inject COMPANY config & EXCEL filename into every template automatically."""
    return dict(company=COMPANY, excel_file=os.path.basename(EXCEL_FILE))

BULAN_ROM = {1:'I', 2:'II', 3:'III', 4:'IV', 5:'V', 6:'VI',
             7:'VII', 8:'VIII', 9:'IX', 10:'X', 11:'XI', 12:'XII'}
BULAN_IND = ['Januari','Februari','Maret','April','Mei','Juni',
             'Juli','Agustus','September','Oktober','November','Desember']


# ─── Helpers ────────────────────────────────────────────────────────────────

def fmt_tanggal(dt):
    if not dt:
        return ''
    if isinstance(dt, datetime):
        return f"{dt.day} {BULAN_IND[dt.month-1]} {dt.year}"
    return str(dt)

def fmt_rupiah(val):
    if val is None:
        return 'Rp 0'
    try:
        return 'Rp {:,.0f}'.format(int(val)).replace(',', '.')
    except Exception:
        return str(val)

def fmt_rp(val, negate=False):
    """Return (currency_symbol, number_str) for accounting-style display.
    negate=True → flip sign (used for DISKON, SISA per Excel formula)."""
    try:
        v = int(val or 0)
        if negate:
            v = -v
    except Exception:
        return ('Rp', '0')
    n = abs(v)
    num_str = f"{n:,}".replace(',', '.')
    cur = '-Rp' if v < 0 else 'Rp'
    return (cur, num_str)

def to_date_str(dt):
    if isinstance(dt, datetime):
        return dt.strftime('%Y-%m-%d')
    return str(dt) if dt else ''

def parse_int(val, default=0):
    try:
        return int(str(val).replace('.', '').replace(',', '').strip())
    except Exception:
        return default

def parse_date(s):
    if not s:
        return None
    if isinstance(s, datetime):
        return s
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
        try:
            return datetime.strptime(s.strip(), fmt)
        except Exception:
            pass
    return None

def invoice_no_str(inv):
    """Format nomor invoice: No. 001/PT. NAMA/VI/2026"""
    tgl = inv.get('tanggal')
    bulan = BULAN_ROM.get(tgl.month, '') if isinstance(tgl, datetime) else ''
    tahun = tgl.year if isinstance(tgl, datetime) else ''
    return f"No. {inv.get('no_surat','')}/{COMPANY['short_name']}/{bulan}/{tahun}"


# ─── Data Layer ─────────────────────────────────────────────────────────────

def read_all_data():
    wb = load_workbook(EXCEL_FILE, data_only=True)
    ws_data = wb['Data Invoice']
    ws_book = wb['Detail Booking Seat']
    ws_pel  = wb['Detail Pelunasan']

    # ---- booking items per invoice ----
    booking_by = {}
    for row in ws_book.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        try:
            no = int(row[0])
        except Exception:
            continue
        booking_by.setdefault(no, []).append({
            'no_urut':   row[1],
            'tanggal':   row[2],
            'deskripsi': row[3] or '',
            'kuantitas': row[4] or 0,
            'harga':     row[5] or 0,
            'jumlah':    (row[4] or 0) * (row[5] or 0),
        })

    # ---- pelunasan items per invoice ----
    pel_by = {}
    for row in ws_pel.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        try:
            no = int(row[0])
        except Exception:
            continue
        pel_by.setdefault(no, []).append({
            'no_urut':             row[1],
            'tanggal':             row[2],
            'waktu':               row[3] or '',
            'no_invoice_transfer': row[4] or '',
            'sumber_dana':         row[5] or '',
            'tujuan_transfer':     row[6] or '',
            'jumlah':              row[7] or 0,
        })

    # ---- main invoices ----
    invoices = []
    for row in ws_data.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        try:
            no = int(row[0])
        except Exception:
            continue
        bookings   = booking_by.get(no, [])
        pelunasans = pel_by.get(no, [])
        diskon     = parse_int(row[12], 0)
        total_harga   = sum(b['jumlah'] for b in bookings)
        total_dibayar = sum(p['jumlah'] for p in pelunasans)
        sisa = total_harga - diskon - total_dibayar

        invoices.append({
            'no':           no,
            'tanggal':      row[1],
            'no_surat':     row[2] or '',
            'nama':         row[5] or '',
            'no_hp':        row[6] or '',
            'keberangkatan':row[7] or '',
            'paket':        row[8] or '',
            'program':      row[9] or '',
            'agen':         row[10] or '',
            'tanggal_cetak':row[11],
            'diskon':       diskon,
            'total_harga':  total_harga,
            'total_dibayar':total_dibayar,
            'sisa':         sisa,
            'status':       'LUNAS' if sisa <= 0 else 'BELUM LUNAS',
            'bookings':     bookings,
            'pelunasans':   pelunasans,
        })

    wb.close()
    return invoices


def get_invoice(no):
    return next((inv for inv in read_all_data() if inv['no'] == no), None)


def get_next_no():
    data = read_all_data()
    return max((inv['no'] for inv in data), default=0) + 1


def save_to_excel(data):
    wb   = load_workbook(EXCEL_FILE)
    ws_d = wb['Data Invoice']
    ws_b = wb['Detail Booking Seat']
    ws_p = wb['Detail Pelunasan']

    no            = int(data['no'])
    tanggal       = parse_date(data.get('tanggal')) or datetime.now()
    tanggal_cetak = parse_date(data.get('tanggal_cetak')) or datetime.now()
    diskon        = parse_int(data.get('diskon', 0))

    # ── Data Invoice row ──────────────────────────────────────────────
    d_row = None
    first_empty = None
    for row in ws_d.iter_rows(min_row=2):
        v = row[0].value
        if v is not None:
            try:
                if int(v) == no:
                    d_row = row[0].row
                    break
            except Exception:
                pass
        elif first_empty is None:
            first_empty = row[0].row

    if d_row is None:
        d_row = first_empty or (ws_d.max_row + 1)

    def wc(col, val):
        ws_d.cell(d_row, col).value = val

    wc(1,  no)
    wc(2,  tanggal)
    wc(3,  data.get('no_surat', ''))
    # col 4 (Bulan) & 5 (Tahun) – formula already in pre-allocated rows
    wc(6,  data.get('nama', ''))
    wc(7,  data.get('no_hp', ''))
    wc(8,  data.get('keberangkatan', ''))
    wc(9,  data.get('paket', ''))
    wc(10, data.get('program', ''))
    wc(11, data.get('agen', ''))
    wc(12, tanggal_cetak)
    wc(13, diskon)
    # cols 14-17: formulas, leave untouched

    # ── Detail Booking Seat ───────────────────────────────────────────
    existing_b = []
    for row in ws_b.iter_rows(min_row=2):
        if row[0].value is not None:
            try:
                if int(row[0].value) == no:
                    existing_b.append(row[0].row)
            except Exception:
                pass

    bookings = data.get('bookings', [])
    for i, bk in enumerate(bookings):
        tgl = parse_date(bk.get('tanggal'))
        qty   = parse_int(bk.get('kuantitas', 1), 1)
        harga = parse_int(bk.get('harga', 0))

        if i < len(existing_b):
            r = existing_b[i]
        else:
            r = None
            for row in ws_b.iter_rows(min_row=2):
                if row[0].value is None:
                    r = row[0].row
                    break
            if r is None:
                r = ws_b.max_row + 1

        ws_b.cell(r, 1).value = no
        ws_b.cell(r, 2).value = i + 1
        ws_b.cell(r, 3).value = tgl
        ws_b.cell(r, 4).value = bk.get('deskripsi', '')
        ws_b.cell(r, 5).value = qty
        ws_b.cell(r, 6).value = harga
        # col 7 = formula, keep existing

    # clear excess booking rows
    for i in range(len(bookings), len(existing_b)):
        r = existing_b[i]
        for c in range(1, 7):
            ws_b.cell(r, c).value = None

    # ── Detail Pelunasan ──────────────────────────────────────────────
    existing_p = []
    for row in ws_p.iter_rows(min_row=2):
        if row[0].value is not None:
            try:
                if int(row[0].value) == no:
                    existing_p.append(row[0].row)
            except Exception:
                pass

    pelunasans = data.get('pelunasans', [])
    for i, pel in enumerate(pelunasans):
        tgl   = parse_date(pel.get('tanggal'))
        jumlah = parse_int(pel.get('jumlah', 0))

        if i < len(existing_p):
            r = existing_p[i]
        else:
            r = None
            for row in ws_p.iter_rows(min_row=2):
                if row[0].value is None:
                    r = row[0].row
                    break
            if r is None:
                r = ws_p.max_row + 1

        ws_p.cell(r, 1).value = no
        ws_p.cell(r, 2).value = i + 1
        ws_p.cell(r, 3).value = tgl
        ws_p.cell(r, 4).value = pel.get('waktu', '')
        ws_p.cell(r, 5).value = pel.get('no_invoice_transfer', '')
        ws_p.cell(r, 6).value = pel.get('sumber_dana', '')
        ws_p.cell(r, 7).value = pel.get('tujuan_transfer', '')
        ws_p.cell(r, 8).value = jumlah

    # clear excess pelunasan rows
    for i in range(len(pelunasans), len(existing_p)):
        r = existing_p[i]
        for c in range(1, 9):
            ws_p.cell(r, c).value = None

    wb.save(EXCEL_FILE)
    wb.close()


def parse_form(form):
    bookings = []
    i = 0
    while form.get(f'booking_deskripsi_{i}') is not None:
        desk = form.get(f'booking_deskripsi_{i}', '').strip()
        if desk:
            bookings.append({
                'tanggal':  form.get(f'booking_tanggal_{i}', ''),
                'deskripsi':desk,
                'kuantitas':form.get(f'booking_kuantitas_{i}', '1'),
                'harga':    form.get(f'booking_harga_{i}', '0'),
            })
        i += 1

    pelunasans = []
    i = 0
    while form.get(f'pel_jumlah_{i}') is not None:
        jml = form.get(f'pel_jumlah_{i}', '').strip()
        if jml:
            pelunasans.append({
                'tanggal':             form.get(f'pel_tanggal_{i}', ''),
                'waktu':               form.get(f'pel_waktu_{i}', ''),
                'no_invoice_transfer': form.get(f'pel_no_invoice_{i}', ''),
                'sumber_dana':         form.get(f'pel_sumber_{i}', ''),
                'tujuan_transfer':     form.get(f'pel_tujuan_{i}', ''),
                'jumlah':              jml,
            })
        i += 1

    return {
        'no':            form.get('no', '1'),
        'tanggal':       form.get('tanggal', ''),
        'no_surat':      form.get('no_surat', ''),
        'nama':          form.get('nama', ''),
        'no_hp':         form.get('no_hp', ''),
        'keberangkatan': form.get('keberangkatan', ''),
        'paket':         form.get('paket', ''),
        'program':       form.get('program', ''),
        'agen':          form.get('agen', ''),
        'tanggal_cetak': form.get('tanggal_cetak', ''),
        'diskon':        form.get('diskon', '0'),
        'bookings':      bookings,
        'pelunasans':    pelunasans,
    }


# ─── Rekap Data ──────────────────────────────────────────────────────────────

def rekap_data():
    invoices = read_all_data()
    total_inv    = len(invoices)
    lunas_list   = [v for v in invoices if v['status'] == 'LUNAS']
    belum_list   = [v for v in invoices if v['status'] == 'BELUM LUNAS']

    total_harga   = sum(v['total_harga'] for v in invoices)
    total_dibayar = sum(v['total_dibayar'] for v in invoices)
    total_sisa    = sum(max(v['sisa'], 0) for v in invoices)
    total_diskon  = sum(v['diskon'] for v in invoices)

    # ── Per bulan ──────────────────────────────────────
    monthly = {}
    for inv in invoices:
        tgl = inv['tanggal']
        if isinstance(tgl, datetime):
            key = (tgl.year, tgl.month)
            if key not in monthly:
                monthly[key] = {
                    'label': f"{BULAN_IND[tgl.month-1]} {tgl.year}",
                    'count': 0, 'harga': 0, 'dibayar': 0, 'diskon': 0,
                    'lunas': 0, 'belum': 0,
                }
            monthly[key]['count']  += 1
            monthly[key]['harga']  += inv['total_harga']
            monthly[key]['dibayar']+= inv['total_dibayar']
            monthly[key]['diskon'] += inv['diskon']
            if inv['status'] == 'LUNAS':
                monthly[key]['lunas'] += 1
            else:
                monthly[key]['belum'] += 1
    monthly_list = [v for _, v in sorted(monthly.items())]

    # ── Per paket ──────────────────────────────────────
    by_paket = {}
    for inv in invoices:
        p = inv['paket'] or '—'
        by_paket.setdefault(p, {'count':0,'harga':0,'lunas':0,'belum':0})
        by_paket[p]['count']  += 1
        by_paket[p]['harga']  += inv['total_harga']
        by_paket[p]['lunas' if inv['status']=='LUNAS' else 'belum'] += 1
    by_paket_list = sorted(by_paket.items(), key=lambda x: x[1]['count'], reverse=True)

    # ── Per agen ──────────────────────────────────────
    by_agen = {}
    for inv in invoices:
        a = inv['agen'] or '—'
        by_agen.setdefault(a, {'count':0,'harga':0})
        by_agen[a]['count'] += 1
        by_agen[a]['harga'] += inv['total_harga']
    by_agen_list = sorted(by_agen.items(), key=lambda x: x[1]['count'], reverse=True)

    return {
        'total_inv':    total_inv,
        'lunas_count':  len(lunas_list),
        'belum_count':  len(belum_list),
        'total_harga':  total_harga,
        'total_dibayar':total_dibayar,
        'total_sisa':   total_sisa,
        'total_diskon': total_diskon,
        'monthly':      monthly_list,
        'by_paket':     by_paket_list,
        'by_agen':      by_agen_list,
        'invoices':     invoices,
    }


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    invoices = read_all_data()
    lunas  = sum(1 for v in invoices if v['status'] == 'LUNAS')
    belum  = sum(1 for v in invoices if v['status'] == 'BELUM LUNAS')
    tot_h  = sum(v['total_harga'] for v in invoices)
    tot_s  = sum(max(v['sisa'], 0) for v in invoices)
    tot_d  = sum(v['diskon'] for v in invoices)
    tot_db = sum(v['total_dibayar'] for v in invoices)
    return render_template('index.html', invoices=invoices,
                           lunas=lunas, belum=belum,
                           tot_harga=tot_h, tot_sisa=tot_s,
                           tot_diskon=tot_d, tot_dibayar=tot_db,
                           fmt_tanggal=fmt_tanggal, fmt_rupiah=fmt_rupiah)


@app.route('/rekap')
def rekap():
    data = rekap_data()
    return render_template('rekap.html', d=data,
                           fmt_rupiah=fmt_rupiah,
                           fmt_tanggal=fmt_tanggal)


@app.route('/invoice/new', methods=['GET', 'POST'])
def new_invoice():
    if request.method == 'POST':
        data = parse_form(request.form)
        try:
            save_to_excel(data)
            flash('✅ Invoice berhasil disimpan ke Excel!', 'success')
            return redirect(url_for('view_invoice', no=int(data['no'])))
        except Exception as e:
            flash(f'❌ Gagal menyimpan: {e}', 'danger')

    next_no   = get_next_no()
    today_str = datetime.now().strftime('%Y-%m-%d')
    return render_template('form_invoice.html',
                           invoice=None,
                           next_no=next_no,
                           next_surat=f'{next_no:03d}',
                           today=today_str,
                           to_date_str=to_date_str)


@app.route('/invoice/<int:no>')
def view_invoice(no):
    inv = get_invoice(no)
    if not inv:
        flash('Invoice tidak ditemukan.', 'warning')
        return redirect(url_for('index'))
    return render_template('view_invoice.html', inv=inv,
                           fmt_tanggal=fmt_tanggal,
                           fmt_rupiah=fmt_rupiah,
                           fmt_rp=fmt_rp,
                           invoice_no_str=invoice_no_str)


@app.route('/invoice/<int:no>/edit', methods=['GET', 'POST'])
def edit_invoice(no):
    if request.method == 'POST':
        data = parse_form(request.form)
        data['no'] = no
        try:
            save_to_excel(data)
            flash('✅ Invoice berhasil diperbarui!', 'success')
            return redirect(url_for('view_invoice', no=no))
        except Exception as e:
            flash(f'❌ Gagal memperbarui: {e}', 'danger')

    inv = get_invoice(no)
    if not inv:
        flash('Invoice tidak ditemukan.', 'warning')
        return redirect(url_for('index'))
    return render_template('form_invoice.html',
                           invoice=inv,
                           next_no=no,
                           next_surat=inv['no_surat'],
                           today=to_date_str(inv['tanggal']),
                           to_date_str=to_date_str)


@app.route('/invoice/<int:no>/delete', methods=['POST'])
def delete_invoice(no):
    wb   = load_workbook(EXCEL_FILE)
    ws_d = wb['Data Invoice']
    ws_b = wb['Detail Booking Seat']
    ws_p = wb['Detail Pelunasan']

    for row in ws_d.iter_rows(min_row=2):
        if row[0].value is not None:
            try:
                if int(row[0].value) == no:
                    for c in [1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 13]:
                        ws_d.cell(row[0].row, c).value = None
                    break
            except Exception:
                pass

    for row in ws_b.iter_rows(min_row=2):
        if row[0].value is not None:
            try:
                if int(row[0].value) == no:
                    for c in range(1, 7):
                        ws_b.cell(row[0].row, c).value = None
            except Exception:
                pass

    for row in ws_p.iter_rows(min_row=2):
        if row[0].value is not None:
            try:
                if int(row[0].value) == no:
                    for c in range(1, 9):
                        ws_p.cell(row[0].row, c).value = None
            except Exception:
                pass

    wb.save(EXCEL_FILE)
    wb.close()
    flash(f'🗑️ Invoice #{no} berhasil dihapus.', 'success')
    return redirect(url_for('index'))


if __name__ == '__main__':
    print('=' * 55)
    print(f'  {COMPANY["name"]} — Invoice Manager')
    print('  Buka browser: http://127.0.0.1:5000')
    print('=' * 55)
    app.run(debug=True, port=5000)
