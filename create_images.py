"""
Membuat gambar placeholder untuk logo, tanda tangan, dan stempel.
Jalankan sekali untuk membuat gambar contoh di static/images/.

Cara pakai:
    python create_images.py

Ganti gambar yang dihasilkan dengan logo/ttd/stempel perusahaan Anda.
"""

from PIL import Image, ImageDraw, ImageFont
import os, math

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'images')
os.makedirs(OUT, exist_ok=True)


# ── Warna ──────────────────────────────────────────────────────────────────
BLUE_DARK  = (15,  78, 120)    # #0F4E78 – warna korporat
BLUE_MED   = (42, 114, 170)
BLUE_LIGHT = (209, 226, 243)   # #D1E2F3
WHITE      = (255, 255, 255)
GRAY       = (160, 160, 160)
TRANS      = (255, 255, 255, 0)


def try_font(size, bold=False):
    """Coba load font sistem, fallback ke default."""
    candidates = [
        'arialbd.ttf' if bold else 'arial.ttf',
        'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',
        'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf',
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()


# ══════════════════════════════════════════════════════════════════════════════
#  IMAGE 1 — LOGO (240 × 278 px, RGBA)
# ══════════════════════════════════════════════════════════════════════════════
def make_logo(path):
    W, H = 240, 278
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d   = ImageDraw.Draw(img)

    # Background lingkaran besar
    margin = 10
    d.ellipse([margin, margin, W - margin, H - margin],
              fill=(*BLUE_DARK, 255), outline=(*BLUE_MED, 255), width=3)

    # Lingkaran dalam (ring)
    inner = 28
    d.ellipse([inner, inner, W - inner, H - inner],
              fill=(0, 0, 0, 0), outline=(*BLUE_LIGHT, 180), width=2)

    # Ikon bintang/bulan sabit sederhana (simbol tour & travel)
    cx, cy = W // 2, H // 2 - 10

    # Bulan sabit
    d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38],
              fill=(*BLUE_LIGHT, 240))
    d.ellipse([cx - 18, cy - 42, cx + 48, cy + 34],
              fill=(*BLUE_DARK, 255))

    # Bintang kecil di samping bulan
    def star(draw, x, y, r, color):
        pts = []
        for i in range(10):
            angle = math.pi / 2 + i * 2 * math.pi / 10
            radius = r if i % 2 == 0 else r * 0.45
            pts.append((x + radius * math.cos(angle),
                        y - radius * math.sin(angle)))
        draw.polygon(pts, fill=color)

    star(d, cx + 50, cy - 32, 12, (*BLUE_LIGHT, 240))
    star(d, cx + 38, cy - 52, 7,  (*BLUE_LIGHT, 200))

    # Teks atas: nama
    fnt_lg = try_font(18, bold=True)
    fnt_sm = try_font(11)
    fnt_xs = try_font(9)

    line1 = 'TOUR & TRAVEL'
    line2 = 'INVOICE MANAGER'

    bbox1 = d.textbbox((0, 0), line1, font=fnt_lg)
    tw1   = bbox1[2] - bbox1[0]
    d.text(((W - tw1) // 2, H - 78), line1, font=fnt_lg, fill=WHITE)

    bbox2 = d.textbbox((0, 0), line2, font=fnt_xs)
    tw2   = bbox2[2] - bbox2[0]
    d.text(((W - tw2) // 2, H - 56), line2, font=fnt_xs, fill=(*BLUE_LIGHT, 210))

    # Label placeholder
    note = '[ GANTI LOGO ]'
    bnote = d.textbbox((0, 0), note, font=fnt_xs)
    tnw   = bnote[2] - bnote[0]
    d.text(((W - tnw) // 2, H - 36), note, font=fnt_xs, fill=(*GRAY, 180))

    img.save(path)
    print(f'  ✅ Logo     → {path}')


# ══════════════════════════════════════════════════════════════════════════════
#  IMAGE 2 — TANDA TANGAN (293 × 168 px, RGBA)
# ══════════════════════════════════════════════════════════════════════════════
def make_ttd(path):
    W, H = 293, 168
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d   = ImageDraw.Draw(img)

    # Simulasi tanda tangan dengan garis melengkung
    ink = (*BLUE_DARK, 220)
    lw  = 3

    # Baris 1 tanda tangan — kurva naik-turun
    pts1 = [
        (30, 90), (50, 60), (70, 95), (90, 55),
        (115, 100), (135, 65), (160, 95), (180, 70),
        (200, 90), (220, 75), (240, 88), (260, 78),
    ]
    d.line(pts1, fill=ink, width=lw, joint='curve')

    # Baris 2 — paraf bawah
    pts2 = [
        (30, 115), (55, 108), (80, 118), (110, 105),
        (140, 112), (170, 102), (200, 110), (230, 105),
    ]
    d.line(pts2, fill=(*BLUE_MED, 180), width=2, joint='curve')

    # Garis bawah (underline ttd)
    d.line([(25, 130), (265, 130)], fill=(*BLUE_DARK, 160), width=1)

    # Label
    fnt = try_font(9)
    note = '[ GANTI TANDA TANGAN ]'
    bn   = d.textbbox((0, 0), note, font=fnt)
    d.text(((W - (bn[2] - bn[0])) // 2, 142), note,
           font=fnt, fill=(*GRAY, 180))

    img.save(path)
    print(f'  ✅ Ttd      → {path}')


# ══════════════════════════════════════════════════════════════════════════════
#  IMAGE 3 — STEMPEL (510 × 490 px, RGBA)
# ══════════════════════════════════════════════════════════════════════════════
def make_stempel(path):
    W, H = 510, 490
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d   = ImageDraw.Draw(img)

    cx, cy = W // 2, H // 2
    r_out  = 230
    r_mid  = 200
    r_in   = 165
    r_logo = 110

    col_main  = (180, 0, 0, 210)    # merah stempel
    col_ring  = (180, 0, 0, 160)
    col_bg    = (255, 240, 240, 80)

    # Lingkaran luar tebal
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out],
              outline=col_main, width=6)
    # Lingkaran tengah tipis
    d.ellipse([cx - r_mid, cy - r_mid, cx + r_mid, cy + r_mid],
              outline=col_ring, width=2)
    # Lingkaran dalam
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in],
              outline=col_main, width=4)

    # Fill ringan
    d.ellipse([cx - r_in + 4, cy - r_in + 4, cx + r_in - 4, cy + r_in - 4],
              fill=col_bg)

    # Teks melingkar atas
    fnt_arc  = try_font(26, bold=True)
    fnt_mid  = try_font(30, bold=True)
    fnt_sm   = try_font(18)
    fnt_xs   = try_font(13)

    def draw_arc_text(text, radius, start_angle_deg, color, font, spacing=1.0):
        chars = list(text)
        n     = len(chars)
        total_width = sum(
            d.textbbox((0, 0), c, font=font)[2] - d.textbbox((0, 0), c, font=font)[0]
            for c in chars
        )
        arc_len      = total_width * spacing
        angle_span   = math.degrees(arc_len / radius)
        angle_start  = math.radians(start_angle_deg - angle_span / 2)

        used = 0
        for ch in chars:
            bx   = d.textbbox((0, 0), ch, font=font)
            cw   = bx[2] - bx[0]
            frac = (used + cw / 2) / (arc_len / spacing)
            angle = angle_start + math.radians(frac * angle_span)
            x = cx + radius * math.cos(angle - math.pi / 2)
            y = cy + radius * math.sin(angle - math.pi / 2)
            tmp = Image.new('RGBA', (cw + 4, 40), (0, 0, 0, 0))
            td  = ImageDraw.Draw(tmp)
            td.text((2, 0), ch, font=font, fill=color)
            rot_deg = math.degrees(angle)
            tmp_rot = tmp.rotate(-rot_deg, expand=True,
                                 resample=Image.BICUBIC)
            img.paste(tmp_rot,
                      (int(x - tmp_rot.width / 2),
                       int(y - tmp_rot.height / 2)),
                      tmp_rot)
            used += cw

    # Teks atas melengkung
    draw_arc_text('NAMA PERUSAHAAN', r_mid - 12, 270,
                  col_main, fnt_arc, spacing=1.4)

    # Teks bawah melengkung
    def draw_arc_text_bottom(text, radius, color, font, spacing=1.4):
        chars = list(text)
        total_width = sum(
            d.textbbox((0, 0), c, font=font)[2] - d.textbbox((0, 0), c, font=font)[0]
            for c in chars
        )
        arc_len    = total_width * spacing
        angle_span = math.degrees(arc_len / radius)
        angle_start = math.radians(90 - angle_span / 2)

        used = 0
        for ch in chars:
            bx  = d.textbbox((0, 0), ch, font=font)
            cw  = bx[2] - bx[0]
            frac = (used + cw / 2) / (arc_len / spacing)
            angle = angle_start + math.radians(frac * angle_span)
            x = cx + radius * math.cos(angle - math.pi / 2 + math.pi)
            y = cy + radius * math.sin(angle - math.pi / 2 + math.pi)
            tmp = Image.new('RGBA', (cw + 4, 40), (0, 0, 0, 0))
            td  = ImageDraw.Draw(tmp)
            td.text((2, 0), ch, font=font, fill=color)
            rot_deg = math.degrees(angle) + 180
            tmp_rot = tmp.rotate(-rot_deg, expand=True,
                                 resample=Image.BICUBIC)
            img.paste(tmp_rot,
                      (int(x - tmp_rot.width / 2),
                       int(y - tmp_rot.height / 2)),
                      tmp_rot)
            used += cw

    draw_arc_text_bottom('TOUR & TRAVEL', r_mid - 12, col_main, fnt_arc)

    # Teks tengah
    lines = ['PT.', 'PERUSAHAAN', 'ANDA']
    line_h = 38
    total_h = len(lines) * line_h
    for i, ln in enumerate(lines):
        fnt_use = fnt_mid if i == 1 else fnt_sm
        bx  = d.textbbox((0, 0), ln, font=fnt_use)
        tw  = bx[2] - bx[0]
        y   = cy - total_h // 2 + i * line_h + 6
        d.text((cx - tw // 2, y), ln, font=fnt_use, fill=col_main)

    # Label placeholder
    note = '[ GANTI STEMPEL ]'
    bn   = d.textbbox((0, 0), note, font=fnt_xs)
    d.text((cx - (bn[2] - bn[0]) // 2, cy + r_logo - 12),
           note, font=fnt_xs, fill=(*GRAY, 180))

    # Garis dekoratif kiri-kanan
    for angle_deg in [0, 180]:
        a = math.radians(angle_deg)
        x1 = cx + (r_in - 10) * math.cos(a)
        y1 = cy + (r_in - 10) * math.sin(a)
        x2 = cx + (r_in - 35) * math.cos(a)
        y2 = cy + (r_in - 35) * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=col_main, width=3)

    img.save(path)
    print(f'  ✅ Stempel  → {path}')


# ── Main ───────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print()
    print('Membuat gambar placeholder...')
    make_logo(    os.path.join(OUT, 'image1.png'))
    make_ttd(     os.path.join(OUT, 'image2.png'))
    make_stempel( os.path.join(OUT, 'image3.png'))
    print()
    print('Selesai! Ganti file di static/images/ dengan gambar asli perusahaan Anda.')
    print()

