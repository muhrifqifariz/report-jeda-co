# Bangun PDF "Rekap Penjualan Tim" (untuk karyawan): hanya jumlah cup, TANPA nominal uang.
import sys, os
from metrics import *
from teks_wa import titip, teks_tim, cup_tim, urut_rider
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
SUB = st_('sub', fontSize=10.5, leading=13.5, textColor=ABU, spaceAfter=8)
H2S = st_('h2', fontName='FB', fontSize=12.5, leading=16, textColor=HTUA, spaceBefore=6, spaceAfter=4)
TC = st_('tc', fontSize=11, leading=13.5); TCR = st_('tcr', parent=TC, alignment=TA_RIGHT)
TH = st_('th', parent=TC, fontName='FB', textColor=colors.white); THR = st_('thr', parent=TH, alignment=TA_RIGHT)
NOTE = st_('note', fontSize=9.5, leading=12, textColor=ABU)

d = load(src); W = d['weeks']; w, p = W[-1], W[-2]
aktif = urut_rider(d, w); lain = [n for n in d['rider'] if n not in aktif]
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
    s = [('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4), ('LEFTPADDING', (0, 0), (-1, -1), 5),
         ('RIGHTPADDING', (0, 0), (-1, -1), 5), ('LINEBELOW', (0, 0), (-1, -1), 0.4, GARIS), ('BACKGROUND', (0, 0), (-1, 0), HIJAU)]
    s += [('BACKGROUND', (0, i), (-1, i), BG2) for i in range(2, len(rows), 2)]
    if total: s.append(('BACKGROUND', (0, -1), (-1, -1), H3))
    t = Table(rows, colWidths=widths, repeatRows=1); t.setStyle(TableStyle(s)); return t
def img(nama, wpt):
    from PIL import Image as PI
    x = PI.open(f'{TMP}/{nama}').size; return Image(f'{TMP}/{nama}', width=wpt, height=wpt * x[1] / x[0])
def dua(a, b):
    t = Table([[a, b]], colWidths=[CW / 2] * 2); t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 8)])); return t

lab = [f"{hari_singkat(x)} {D(x).day}/{D(x).month}" for x in hari_w]
C.cup_harian(lab, tim_w, tim_p, TMP + '/tim_hari.png')
C.rider_bar(aktif, [RN[n]['cup'] for n in aktif], [RP[n]['cup'] for n in aktif], TMP + '/tim_rider.png', h=2.25, xlab='cup')
C.cup_pekan(W, hist_tim, TMP + '/tim_pekan.png')
C.rider_tren(W, hist, TMP + '/tim_tren.png')
C.rider_harian(aktif, [hari_singkat(x) for x in hari_w], {n: list(RN[n]['per'].values()) for n in aktif}, {n: list(RP[n]['per'].values()) for n in aktif}, TMP + '/tim_rider_hari.png')

PW, PH = landscape(A4); M = 15 * mm; CW = PW - 2 * M
def header(c, doc):
    c.saveState()
    c.setFillColor(HIJAU); c.rect(0, PH - 15 * mm, PW, 15 * mm, stroke=0, fill=1)
    c.drawImage(logo, M, PH - 13 * mm, height=11 * mm, width=11 * mm * 247 / 256, mask='auto')
    c.setFillColor(colors.white); c.setFont('FB', 12); c.drawString(M + 15 * mm, PH - 9.3 * mm, 'Rekap Penjualan Tim Jeda.co')
    c.setFont('F', 10); c.drawRightString(PW - M, PH - 9.3 * mm, periode)
    c.setFillColor(ABU); c.setFont('F', 8.5); c.drawString(M, 8 * mm, 'Cup = cup + cookies + cup gratis kartu stamp'); c.drawRightString(PW - M, 8 * mm, f'Halaman {doc.page}')
    c.restoreState()
doc = BaseDocTemplate(out, pagesize=landscape(A4), leftMargin=M, rightMargin=M, title=f"Rekap Penjualan Tim Jeda.co {w['s']} s.d. {w['e']}", author='Jeda.co', keywords=titip(teks_tim(d)))
doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(M, 14 * mm, CW, PH - 35 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=header)])
st = []

# ---- 1. Pekan ini
i_top = max(range(7), key=lambda i: tim_w[i]); n_top = aktif[0]
st += [Paragraph('Penjualan pekan ini', H1), Paragraph(f"Dibandingkan pekan lalu ({p['label']})", SUB)]
def kpi(a, b, c): return [Paragraph(a, st_('a', fontSize=10, leading=12, textColor=ABU)), Paragraph(b, st_('b', fontName='FX', fontSize=18, leading=22, textColor=HTUA)), Paragraph(c, st_('c', fontSize=10, leading=12.5))]
k = Table([[kpi('Total tim', f'{angka(tot_w)} cup', f'{chg(tot_w, tot_p)} dari {angka(tot_p)} cup'), kpi('Rata-rata per hari', f'{angka(tot_w / 7)} cup', f'pekan lalu {angka(tot_p / 7)} cup'),
            kpi('Hari paling ramai', f"{HARI[D(hari_w[i_top]).weekday()]}", f'{tgl_pendek(hari_w[i_top])}, {angka(tim_w[i_top])} cup'), kpi('Cup terbanyak', n_top, f"{angka(RN[n_top]['cup'])} cup")]], colWidths=[CW / 4] * 4)
k.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), BG2), ('BOX', (0, 0), (-1, -1), 0.5, GARIS), ('INNERGRID', (0, 0), (-1, -1), 0.5, GARIS), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
st += [k, Spacer(1, 6)]
T = [['Rider'] + [f"{hari_singkat(x)}<br/>{D(x).day}/{D(x).month}" for x in hari_w] + ['Total', 'Pekan lalu', 'Naik / turun', 'Hari jualan', 'Rata² / hari jualan']]
for n in aktif:
    r = RN[n]
    T.append([f'<b>{n}</b>'] + [angka(v) if x not in r['libur'] else '–' for x, v in r['per'].items()] + [f"<b>{angka(r['cup'])}</b>", angka(RP[n]['cup']) if RP[n]['cup'] else '–', chg(r['cup'], RP[n]['cup']), r['hari_jual'], angka(r['rata'], 1)])
lw, lp = sum(RN[n]['cup'] for n in lain), sum(RP[n]['cup'] for n in lain)
if lw or lp: T.append(['Rider lain'] + [angka(sum(RN[n]['per'][x] for n in lain)) if sum(RN[n]['per'][x] for n in lain) else '–' for x in hari_w] + [angka(lw) if lw else '–', angka(lp) if lp else '–', '', '', ''])
T.append(['<b>Total tim</b>'] + [f'<b>{angka(v)}</b>' for v in tim_w] + [f'<b>{angka(tot_w)}</b>', f'<b>{angka(tot_p)}</b>', chg(tot_w, tot_p), '', ''])
st.append(tabel(T, [CW * .15] + [CW * .058] * 7 + [CW * .075, CW * .085, CW * .095, CW * .08, CW * .109], True))
st.append(Paragraph('Tanda – artinya tidak jualan di hari itu.' + (' Rider lain = rider yang sekarang sudah tidak berjualan.' if lw or lp else ''), NOTE))
st.append(dua([Paragraph('Cup tim per hari', H2S), img('tim_hari.png', CW * .47)], [Paragraph('Cup per rider', H2S), img('tim_rider.png', CW * .47)]))
st.append(PageBreak())

# ---- 2. Harian per rider
st += [Paragraph('Per hari: pekan ini dan pekan lalu', H1), Paragraph('Hari yang sama dibandingkan. Hijau tua = pekan ini, hijau muda = pekan lalu.', SUB), img('tim_rider_hari.png', CW)]
st.append(PageBreak())

# ---- 3. Histori 8 pekan
st += [Paragraph('8 pekan terakhir', H1), Paragraph('Jumlah cup per pekan (Sabtu–Jumat)', SUB)]
T = [['Rider'] + [x['label2'].replace('–', '–<br/>') for x in W] + ['Rata² / pekan']]
def rata(v): z = [x for x in v if x]; return angka(sum(z) / len(z)) if z else '–'
for n in aktif: T.append([f'<b>{n}</b>'] + [angka(v) if v else '–' for v in hist[n]] + [rata(hist[n])])
if any(hist_lain): T.append(['Rider lain'] + [angka(v) if v else '–' for v in hist_lain] + [rata(hist_lain)])
T.append(['<b>Total tim</b>'] + [f'<b>{angka(v)}</b>' for v in hist_tim] + [f'<b>{rata(hist_tim)}</b>'])
st += [tabel(T, [CW * .16] + [CW * .092] * 8 + [CW * .104], True), Paragraph('Rata-rata dihitung dari pekan yang ada penjualannya.' + (' Rider lain = rider yang sekarang sudah tidak berjualan.' if any(hist_lain) else ''), NOTE)]
st.append(dua([Paragraph('Total tim', H2S), img('tim_pekan.png', CW * .47)], [Paragraph('Per rider', H2S), img('tim_tren.png', CW * .47)]))
st.append(PageBreak())

# ---- 4. Target 1.000 cup
TG = {r['rider']: r for r in target_bulan(d)}; raw = {r['rider']: r for r in d['tmKini']['riders']}
ada = [x for r in raw.values() for x, v in r['perHari'].items() if v]
sd = max(ada) if ada else d['hariIni']; b = D(d['hariIni'])
st += [Paragraph(f'Menuju 1.000 cup, {BULAN_P[b.month - 1]} {b.year}', H1), Paragraph(f'Cup yang sudah terkumpul sampai {tgl_panjang(sd)}', SUB)]
T = [['Rider', 'Sudah terkumpul', 'Kurang ke 1.000', 'Sisa hari kerja', 'Rata² / hari jualan', 'Perlu jual per hari']]; G = []
for n in sorted((x for x in aktif if x in TG), key=lambda x: -TG[x]['total']):
    r = TG[n]; hj = [v for v in raw[n]['perHari'].values() if v]
    T.append([f'<b>{n}</b>', f"{angka(r['total'])} cup", 'tercapai' if r['total'] >= 1000 else f"{angka(1000 - r['total'])} cup", f"{r['sisa_hari']} hari", angka(sum(hj) / len(hj), 1) if hj else '–',
              'tercapai' if r['ph1'] == 0 else ('–' if r['ph1'] is None else f"<b>{r['ph1']} cup</b>")])
    G.append((n, r['total']))
st += [tabel(T, [CW * .2] + [CW * .16] * 5), Spacer(1, 10)]
C.cup_target(G, TMP + '/tim_target.png'); st.append(img('tim_target.png', CW * .85))
doc.build(st); open(os.path.splitext(out)[0] + '.txt', 'w').write(teks_tim(d)); print('PDF', out)
