# Bangun PDF "Rekap Penjualan Tim" (untuk karyawan): hanya jumlah cup, TANPA nominal uang.
import sys, os
import math
from metrics import *
from teks_wa import titip, teks_tim, cup_tim
import charts as C
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

src, out, logo = sys.argv[1:4]
TMP = os.path.join(os.path.dirname(out) or '.', '_chart'); os.makedirs(TMP, exist_ok=True)
FD = '/usr/share/fonts/truetype/google-fonts/ofl/firasans/'
for n, f in [('F', 'Regular'), ('FB', 'SemiBold'), ('FX', 'Bold')]: pdfmetrics.registerFont(TTFont(n, FD + f'FiraSans-{f}.ttf'))
pdfmetrics.registerFont(TTFont('DJ', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
addMapping('F', 0, 0, 'F'); addMapping('F', 1, 0, 'FB')
hx = colors.HexColor
HIJAU, HTUA, H3, BG2, GARIS, ABU, TEKS = hx('#627427'), hx('#3F4D17'), hx('#E8EDD9'), hx('#F7F8F3'), hx('#E5E7EB'), hx('#6B7280'), hx('#1F2A1A')
P = ParagraphStyle('p', fontName='F', fontSize=11, leading=14.5, textColor=TEKS)
def st_(n, **k): return ParagraphStyle(n, parent=k.pop('parent', P), **k)
H1 = st_('h1', fontName='FX', fontSize=17, leading=21, textColor=HTUA, spaceAfter=2)
SUB = st_('sub', fontSize=10, leading=13, textColor=ABU, spaceAfter=8)
H2S = st_('h2', fontName='FB', fontSize=12.5, leading=16, textColor=HTUA, spaceBefore=6, spaceAfter=4)
TC = st_('tc', fontSize=10, leading=12.5); TCR = st_('tcr', parent=TC, alignment=TA_RIGHT)
TH = st_('th', parent=TC, fontName='FB', textColor=colors.white); THR = st_('thr', parent=TH, alignment=TA_RIGHT)
BUL = st_('bul', leftIndent=12, bulletIndent=0, spaceAfter=3.5)
NOTE = st_('note', fontSize=9, leading=11.5, textColor=ABU)

d = load(src); W = d['weeks']; w, p = W[-1], W[-2]
aktif = list(d['riderAktif']); lain = [n for n in d['rider'] if n not in aktif]
RN = {n: rider_minggu(d, n, w) for n in d['rider']}; RP = {n: rider_minggu(d, n, p) for n in d['rider']}
hari_w = [x for x in d['hariList'] if w['s'] <= x <= w['e']]; hari_p = [x for x in d['hariList'] if p['s'] <= x <= p['e']]
tim_w = [sum(RN[n]['per'][x] for n in d['rider']) for x in hari_w]; tim_p = [sum(RP[n]['per'][x] for n in d['rider']) for x in hari_p]
tot_w, tot_p = sum(tim_w), sum(tim_p)
hist = {n: [rider_minggu(d, n, x)['cup'] for x in W] for n in aktif}
hist_lain = [sum(rider_minggu(d, n, x)['cup'] for n in lain) for x in W]
hist_tim = [cup_tim(d, x) for x in W]
periode = f"{tgl_panjang(w['s'])} – {tgl_panjang(w['e'])}"

def chg(a, b):
    c = pct(a, b)
    if c is None: return '<font color="#6B7280">baru</font>' if a else '–'
    if abs(c) < 0.5: return '<font color="#6B7280">sama</font>'
    return f'<font color="{"#627427" if c > 0 else "#C2410C"}"><font name="DJ" size="7">{"▲" if c > 0 else "▼"}</font> {angka(abs(c))}%</font>'

def tabel(data, widths, total=False):
    rows = [[Paragraph(str(c), (TH if j == 0 else THR) if i == 0 else (TC if j == 0 else TCR)) for j, c in enumerate(r)] for i, r in enumerate(data)]
    s = [('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('TOPPADDING', (0, 0), (-1, -1), 3.2), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.2), ('LEFTPADDING', (0, 0), (-1, -1), 5),
         ('RIGHTPADDING', (0, 0), (-1, -1), 5), ('LINEBELOW', (0, 0), (-1, -1), 0.4, GARIS), ('BACKGROUND', (0, 0), (-1, 0), HIJAU)]
    s += [('BACKGROUND', (0, i), (-1, i), BG2) for i in range(2, len(rows), 2)]
    if total: s.append(('BACKGROUND', (0, -1), (-1, -1), H3))
    t = Table(rows, colWidths=widths, repeatRows=1); t.setStyle(TableStyle(s)); return t
def img(nama, wpt):
    from PIL import Image as PI
    x = PI.open(f'{TMP}/{nama}').size; return Image(f'{TMP}/{nama}', width=wpt, height=wpt * x[1] / x[0])
def dua(a, b):
    t = Table([[a, b]], colWidths=[CW / 2] * 2); t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 8)])); return t


# ---- target: rata-rata & proyeksi memakai hari jualan (rider yang baru mulai tidak dirugikan)
raw = {r['rider']: r for r in d['tmKini']['riders']}
TG = []
for r in target_bulan(d):
    hj = [v for v in raw[r['rider']]['perHari'].values() if v]
    r['rata'] = sum(hj) / len(hj) if hj else 0; r['proyeksi'] = round(r['total'] + r['rata'] * r['sisa_hari']); TG.append(r)
bl = D(d['hariIni']); bulan = f"{BULAN_P[bl.month - 1]} {bl.year}"
hr = sorted(zip(hari_w, tim_w), key=lambda kv: kv[1]); sepi, ramai = hr[0], hr[-1]
nh = lambda x: f"{HARI[D(x).weekday()]} {tgl_pendek(x)}"
top = max(aktif, key=lambda n: RN[n]['cup'])

# ---- temuan & saran (tanpa nominal uang)
c = pct(tot_w, tot_p) or 0
naik = [n for n in aktif if RP[n]['cup'] and RN[n]['cup'] > RP[n]['cup']]; turun = [n for n in aktif if RN[n]['cup'] < RP[n]['cup']]
on = [r for r in TG if r['proyeksi'] >= 1000]

# ---- grafik
C.rider_bar(aktif, [RN[n]['cup'] for n in aktif], [RP[n]['cup'] for n in aktif], TMP + '/tim_rider.png')
C.rider_tren(W, hist, TMP + '/tim_tren.png')
C.rider_harian(aktif, [hari_singkat(x) for x in hari_w], {n: list(RN[n]['per'].values()) for n in aktif}, {n: list(RP[n]['per'].values()) for n in aktif}, TMP + '/tim_rider_hari.png')
C.target(TG, TMP + '/tim_target.png', labels=('1.000 cup', '2.000 cup'))

PW, PH = landscape(A4); M = 15 * mm; CW = PW - 2 * M
def header(c, doc):
    c.saveState()
    c.setFillColor(HIJAU); c.rect(0, PH - 15 * mm, PW, 15 * mm, stroke=0, fill=1)
    c.drawImage(logo, M, PH - 13 * mm, height=11 * mm, width=11 * mm * 247 / 256, mask='auto')
    c.setFillColor(colors.white); c.setFont('FB', 12); c.drawString(M + 15 * mm, PH - 9.3 * mm, 'Laporan Mingguan Tim Jeda.co')
    c.setFont('F', 10); c.drawRightString(PW - M, PH - 9.3 * mm, periode)
    c.setFillColor(ABU); c.setFont('F', 8.5); c.drawString(M, 8 * mm, f"Data per {tgl_panjang(d['hariIni'])} · hanya penjualan rider"); c.drawRightString(PW - M, 8 * mm, f'Halaman {doc.page}')
    c.restoreState()
doc = BaseDocTemplate(out, pagesize=landscape(A4), leftMargin=M, rightMargin=M, title=f"Laporan Mingguan Tim Jeda.co {w['s']} s.d. {w['e']}", author='Jeda.co', keywords=titip(teks_tim(d)))
doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(M, 14 * mm, CW, PH - 35 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=header)])
st = []
NL = 'Rider lain = rider yang sekarang sudah tidak berjualan.'

# ============ 1: Ringkasan singkat + Penjualan per karyawan
st += [Paragraph('Penjualan per karyawan', H1), Paragraph(f"Cup = cup + cookies + cup gratis kartu stamp. Dibandingkan pekan lalu ({p['label']}).", SUB)]
ring = [f"Total tim <b>{angka(tot_w)} cup</b>, {'naik' if c >= 0 else 'turun'} {angka(abs(c))}% dari pekan lalu ({angka(tot_p)} cup). Paling ramai {nh(ramai[0])} ({angka(ramai[1])} cup), paling sepi {nh(sepi[0])} ({angka(sepi[1])} cup).",
        f"Cup terbanyak: <b>{top}</b> ({angka(RN[top]['cup'])} cup)." + (f" Naik dari pekan lalu: {', '.join(naik)}." if naik else '') + (f" Turun dari pekan lalu: {', '.join(turun)}." if turun else '')]
if on: ring.append(f"Target {BULAN_P[bl.month - 1]}: " + ', '.join(f"{r['rider']} sudah tembus 1.000 cup ({angka(r['total'])})" if r['total'] >= 1000 else f"{r['rider']} tinggal {angka(1000 - r['total'])} cup lagi ke 1.000" for r in on) + '.')
kotak = Table([[[Paragraph(x, st_('rk', fontSize=10, leading=13, leftIndent=10), bulletText='•') for x in ring]]], colWidths=[CW])
kotak.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), H3), ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 6), ('LEFTPADDING', (0, 0), (-1, -1), 8)]))
st += [kotak, Spacer(1, 7)]
T = [['Karyawan'] + [f"{hari_singkat(x)}<br/>{D(x).day}/{D(x).month}" for x in hari_w] + ['Total cup', 'Pekan lalu', 'vs pekan lalu', 'Hari jualan', 'Rata²/hari', 'Gratis', 'Pecah']]
strip = lambda v: angka(v) if v else '–'
for n in aktif:
    r = RN[n]
    T.append([f'<b>{n}</b>'] + [angka(v) if x not in r['libur'] else '–' for x, v in r['per'].items()] + [f"<b>{angka(r['cup'])}</b>", strip(RP[n]['cup']), chg(r['cup'], RP[n]['cup']), f"{r['hari_jual']}/7", angka(r['rata'], 1), angka(r['gratis']), angka(r['pecah'])])
lw, lp = sum(RN[n]['cup'] for n in lain), sum(RP[n]['cup'] for n in lain)
if lw or lp: T.append(['Rider lain'] + [strip(sum(RN[n]['per'][x] for n in lain)) for x in hari_w] + [strip(lw), strip(lp)] + [''] * 5)
T.append(['<b>Total</b>'] + [f'<b>{angka(v)}</b>' for v in tim_w] + [f'<b>{angka(tot_w)}</b>', f'<b>{angka(tot_p)}</b>', chg(tot_w, tot_p)] + [''] * 4)
st += [tabel(T, [CW * .13] + [CW * .054] * 7 + [CW * .07, CW * .075, CW * .085, CW * .07, CW * .08, CW * .056, CW * .056], True), Spacer(1, 3), Paragraph('“–” = tidak jualan di hari itu. ' + (NL if lw or lp else ''), NOTE)]
st += [dua([Paragraph('Cup pekan ini vs pekan lalu', H2S), img('tim_rider.png', CW * .43)], [Paragraph('Tren cup 8 pekan', H2S), img('tim_tren.png', CW * .43)]), PageBreak()]

# ============ 2: Harian per rider + histori
st += [Paragraph('Perbandingan harian & histori 8 pekan', H1), Paragraph('Hijau tua = pekan ini, hijau muda = pekan lalu di hari yang sama', SUB), img('tim_rider_hari.png', CW)]
def rata(v): z = [x for x in v if x]; return angka(sum(z) / len(z)) if z else '–'
T = [['Cup per pekan'] + [x['label2'] for x in W] + ['Rata²']]
for n in aktif: T.append([f'<b>{n}</b>'] + [strip(v) for v in hist[n]] + [rata(hist[n])])
if any(hist_lain): T.append(['Rider lain'] + [strip(v) for v in hist_lain] + [rata(hist_lain)])
T.append(['<b>Total</b>'] + [f'<b>{angka(v)}</b>' for v in hist_tim] + [f'<b>{rata(hist_tim)}</b>'])
st += [Paragraph('Histori 8 pekan', H2S), tabel(T, [CW * .13] + [CW * .1] * 8 + [CW * .07], True), Paragraph('Rata² dihitung dari pekan yang ada penjualannya. ' + (NL if any(hist_lain) else ''), NOTE), PageBreak()]

# ============ 3: Target
st += [Paragraph(f'Progres target {bulan}', H1), Paragraph(f"Target harian = sisa cup ÷ sisa hari kerja mulai hari ini ({tgl_pendek(d['hariIni'])}) sampai akhir periode.", SUB)]
T = [['Rider', 'Cup terkumpul', 'Rata²/hari jualan', 'Sisa hari kerja', 'Target/hari ke 1.000', 'Target/hari ke 2.000', 'Proyeksi akhir bulan', 'Prediksi']]
ph = lambda v: '<b>tercapai</b>' if v == 0 else ('–' if v is None else str(v))
for r in TG:
    pr = r['proyeksi']; pred = 'Tembus 2.000' if pr >= 2000 else 'Tembus 1.000' if pr >= 1000 else 'Perlu dikejar' if pr >= 800 else 'Belum tercapai'
    T.append([f"<b>{r['rider']}</b>", angka(r['total']), angka(r['rata'], 1), r['sisa_hari'], ph(r['ph1']), ph(r['ph2']), angka(pr), f"<font color=\"{'#627427' if pr >= 1000 else '#C2410C'}\">{pred}</font>"])
st += [tabel(T, [CW * .13, CW * .11, CW * .125, CW * .11, CW * .135, CW * .135, CW * .135, CW * .12]), Spacer(1, 6), img('tim_target.png', CW * .8), Paragraph('Proyeksi = cup terkumpul + rata-rata cup per hari jualan × sisa hari kerja.', NOTE)]
doc.build(st); open(os.path.splitext(out)[0] + '.txt', 'w').write(teks_tim(d)); print('PDF', out)
