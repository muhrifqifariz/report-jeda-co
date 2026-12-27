# Bangun PDF Laporan Mingguan Jeda.co dari weekly.json
import sys, os, datetime as dt
from metrics import *
from teks_wa import titip, teks_owner
import charts as C
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

src, out, logo = sys.argv[1], sys.argv[2], sys.argv[3]
TMP = os.path.join(os.path.dirname(out) or '.', '_chart'); os.makedirs(TMP, exist_ok=True)
FD = '/usr/share/fonts/truetype/google-fonts/ofl/firasans/'
pdfmetrics.registerFont(TTFont('F', FD + 'FiraSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('FB', FD + 'FiraSans-SemiBold.ttf'))
pdfmetrics.registerFont(TTFont('FX', FD + 'FiraSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('FI', FD + 'FiraSans-Italic.ttf'))
pdfmetrics.registerFont(TTFont('DJ', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
from reportlab.lib.fonts import addMapping
addMapping('F', 0, 0, 'F'); addMapping('F', 1, 0, 'FB'); addMapping('F', 0, 1, 'FI'); addMapping('F', 1, 1, 'FB')

HIJAU = colors.HexColor('#627427'); HTUA = colors.HexColor('#3F4D17'); H2 = colors.HexColor('#A9B97A'); H3 = colors.HexColor('#E8EDD9')
BG2 = colors.HexColor('#F7F8F3'); GARIS = colors.HexColor('#E5E7EB'); ABU = colors.HexColor('#6B7280'); TEKS = colors.HexColor('#1F2A1A')
MERAH = colors.HexColor('#C2410C'); KUNING = colors.HexColor('#B45309'); KBG = colors.HexColor('#FEF3C7'); MBG = colors.HexColor('#FDECE4')

S = lambda name, **kw: ParagraphStyle(name, fontName='F', fontSize=11, leading=14.5, textColor=TEKS, **kw)
P = S('p'); PS = S('ps', spaceAfter=0); PK = ParagraphStyle('pk', parent=P, fontSize=10, leading=13)
H1 = ParagraphStyle('h1', parent=P, fontName='FX', fontSize=17, leading=21, textColor=HTUA, spaceAfter=2)
SUB = ParagraphStyle('sub', parent=P, fontSize=10, leading=13, textColor=ABU, spaceAfter=8)
H2S = ParagraphStyle('h2', parent=P, fontName='FB', fontSize=12.5, leading=16, textColor=HTUA, spaceBefore=6, spaceAfter=4)
BUL = ParagraphStyle('bul', parent=P, leftIndent=12, bulletIndent=0, spaceAfter=3.5)
TC = ParagraphStyle('tc', parent=P, fontSize=10, leading=12.5)
TCR = ParagraphStyle('tcr', parent=TC, alignment=TA_RIGHT)
TH = ParagraphStyle('th', parent=TC, fontName='FB', textColor=colors.white)
THR = ParagraphStyle('thr', parent=TH, alignment=TA_RIGHT)
NOTE = ParagraphStyle('note', parent=P, fontSize=9, leading=11.5, textColor=ABU)

d = load(src); W = d['weeks']; w, p = W[-1], W[-2]
W4 = W[-5:-1]
avg4 = lambda k: sum(x[k] for x in W4) / len(W4)
periode = f"{tgl_panjang(w['s'])} – {tgl_panjang(w['e'])}"
hariIni = d['hariIni']

def chg(a, b, naik_baik=True, satuan='%'):
    c = pct(a, b)
    if c is None: return '<font color="#6B7280">–</font>'
    warna = '#627427' if (c >= 0) == naik_baik else '#C2410C'
    if abs(c) < 0.5: warna = '#6B7280'
    panah = '▲' if c > 0 else ('▼' if c < 0 else '■')
    return f'<font color="{warna}"><font name="DJ" size="7">{panah}</font> {"&gt;999" if abs(c) > 999 else angka(abs(c), 0)}%</font>'

def tabel(data, widths, header=True, kanan=(), zebra=True, extra=None, fs=10):
    rows = []
    for i, r in enumerate(data):
        row = []
        for j, c in enumerate(r):
            if isinstance(c, (Paragraph, Image, Table)): row.append(c); continue
            st = (THR if j in kanan else TH) if (header and i == 0) else (TCR if j in kanan else TC)
            row.append(Paragraph(str(c), st))
        rows.append(row)
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    sty = [('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('TOPPADDING', (0, 0), (-1, -1), 3.2), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.2),
           ('LEFTPADDING', (0, 0), (-1, -1), 5), ('RIGHTPADDING', (0, 0), (-1, -1), 5), ('LINEBELOW', (0, 0), (-1, -1), 0.4, GARIS)]
    if header: sty += [('BACKGROUND', (0, 0), (-1, 0), HIJAU)]
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if (i % 2 == 0): sty.append(('BACKGROUND', (0, i), (-1, i), BG2))
    if extra: sty += extra
    t.setStyle(TableStyle(sty)); return t

def img(path, wpt):
    from PIL import Image as PI
    im = PI.open(path); r = im.size[1] / im.size[0]
    return Image(path, width=wpt, height=wpt * r)

# ------------------------------------------------------------------ angka utama
kritis, minus, pantau = stok_kritis(d)
riders = [n for n in d['riderAktif']]
RN = {n: rider_minggu(d, n, w) for n in riders}; RP = {n: rider_minggu(d, n, p) for n in riders}
OW = {n: owner_minggu(d, n, w) for n in ['Rifqi', 'Rana']}; OP = {n: owner_minggu(d, n, p) for n in ['Rifqi', 'Rana']}
TG = target_bulan(d)
cup_now = w['cup'] + w['cookies']; cup_prev = p['cup'] + p['cookies']
hari_w = [x for x in d['hariList'] if w['s'] <= x <= w['e']]; hari_p = [x for x in d['hariList'] if p['s'] <= x <= p['e']]
pj_now = [d['harian'][x]['penjualan'] for x in hari_w]; pj_prev = [d['harian'][x]['penjualan'] for x in hari_p]
hutang = d['hutangTerbuka']; tot_hutang = sum(h['total'] for h in hutang)
piutang = d['piutang']; tot_piutang = sum(x['total'] for x in piutang)

# streak penurunan penjualan
streak = 0
for i in range(len(W) - 1, 0, -1):
    if W[i]['pb'] < W[i - 1]['pb']: streak += 1
    else: break
puncak = max(W, key=lambda x: x['pb'])

# ------------------------------------------------------------------ temuan & saran (berbasis aturan)
temuan, saran = [], []
c_pb = pct(w['pb'], p['pb'])
t = f"<b>Penjualan bersih {rp(w['pb'])}</b>, {'naik' if c_pb >= 0 else 'turun'} {angka(abs(c_pb))}% dari pekan lalu ({rp(p['pb'])})"
if streak >= 2: t += f", dan sudah <b>{streak} pekan berturut-turut turun</b>. Dibanding pekan tertinggi dalam 8 pekan ({puncak['label']}, {rp(puncak['pb'])}), selisihnya {angka(abs(pct(w['pb'], puncak['pb'])))}%."
else: t += f". Rata-rata 4 pekan sebelumnya {rp(avg4('pb'))}."
temuan.append(t)
c_lb = pct(w['lb'], p['lb'])
# penyebab perubahan laba terbesar
drv = {'turunnya penjualan': w['pb'] - p['pb'], 'HPP': -(w['hpp'] - p['hpp'])}
for k in set(w['opex_lines']) | set(p['opex_lines']): drv[k.replace('OPEX - ', '')] = -(w['opex_lines'].get(k, 0) - p['opex_lines'].get(k, 0))
neg = sorted([(k, v) for k, v in drv.items() if v < 0], key=lambda kv: kv[1])[:2]
t = f"<b>Laba bersih {rp(w['lb'])}</b> (margin {angka(w['lb'] / w['pb'] * 100 if w['pb'] else 0)}%), {'naik' if (c_lb or 0) >= 0 else 'turun'} {angka(abs(c_lb or 0))}% dari {rp(p['lb'])}. Margin kotor tetap sehat di {angka(w['lk'] / w['pb'] * 100)}%."
if neg: t += " Penekan laba terbesar: " + '; '.join(f"{k} ({rp(v)})" for k, v in neg) + "."
gr = {n: OW[n]['gratis'] for n in OW if OW[n]['gratis'] >= 20}
if any(k == 'Marketing/KOL' for k, v in neg) and gr: t += " Biaya marketing berasal dari produk gratis/tester owner: " + ', '.join(f"{n} {angka(v)} produk" for n, v in gr.items()) + "."
temuan.append(t)
# hari
sorted_days = sorted(zip(hari_w, pj_now), key=lambda kv: kv[1])
temuan.append(f"Hari terbaik <b>{HARI[D(sorted_days[-1][0]).weekday()]} {tgl_pendek(sorted_days[-1][0])}</b> ({rp(sorted_days[-1][1])}); terlemah <b>{HARI[D(sorted_days[0][0]).weekday()]} {tgl_pendek(sorted_days[0][0])}</b> ({rp(sorted_days[0][1])}). "
              f"Rata-rata Sabtu–Minggu {rp((pj_now[0] + pj_now[1]) / 2)}/hari vs Senin–Jumat {rp(sum(pj_now[2:]) / 5)}/hari.")
# rider
naik = [n for n in riders if RN[n]['cup'] > RP[n]['cup']]; turun = [n for n in riders if RN[n]['cup'] < RP[n]['cup']]
top = max(riders, key=lambda n: RN[n]['cup'])
t = f"Cup tertinggi: <b>{top}</b> ({angka(RN[top]['cup'])} cup)."
if turun: t += " Turun dari pekan lalu: " + ', '.join(f"{n} ({angka(RP[n]['cup'])}→{angka(RN[n]['cup'])})" for n in turun) + "."
tanpa = {n: [x for x, v in RN[n]['libur'].items() if v == 'Tanpa keterangan'] for n in riders}
tanpa = {n: v for n, v in tanpa.items() if v}
if tanpa: t += " Hari tanpa setoran & tanpa keterangan absensi: " + '; '.join(f"{n} {', '.join(tgl_pendek(x) for x in v)}" for n, v in tanpa.items()) + "."
temuan.append(t)
on = [r['rider'] for r in TG if r['proyeksi'] >= 1000]; off = [r for r in TG if r['proyeksi'] < 1000]
t = "Target bulan ini: " + (f"<b>{', '.join(on)}</b> diproyeksikan tembus 1.000 cup" if on else "<b>belum ada rider</b> yang diproyeksikan tembus 1.000 cup")
if off: t += "; " + ', '.join(f"{r['rider']} perlu {r['ph1']} cup/hari (kini rata-rata {angka(r['rata'])})" for r in off) + "."
temuan.append(t)
temuan.append(f"Kas: arus kas bersih pekan ini <b>{rp(w['kas_net'], True)}</b>; saldo kas sistem akhir pekan {rp(w['saldo_akhir'])}. "
              f"Hutang belum lunas {rp(tot_hutang)} ({len(hutang)} transaksi) dan piutang penjualan owner {rp(tot_piutang)} ({len(piutang)} transaksi).")
if kritis or minus:
    temuan.append(f"Stok: <b>{len(kritis)} bahan</b> sisa &lt; 7 hari ({', '.join(r['bahan'] for r in kritis) or '–'}) dan <b>{len(minus)} bahan</b> tercatat minus di sistem "
                  f"({', '.join(r['bahan'] for r in minus)}) — kemungkinan besar masalah pencatatan, bukan stok fisik.")

lemah = [HARI[D(x).weekday()] for x, v in sorted_days[:3]]
if sum(pj_now[2:]) / 5 < (pj_now[0] + pj_now[1]) / 2 * 0.6:
    saran.append(f"Hari kerja jauh lebih sepi dari akhir pekan (terlemah: {', '.join(lemah)}). Uji satu perubahan khusus hari kerja (mis. lokasi mangkal pagi dekat kantor/sekolah, atau promo jam sepi) dan bandingkan hasilnya di laporan pekan depan.")
if tanpa:
    saran.append("Pastikan setiap hari tanpa setoran dicatat di Jeda Admin &gt; HR &gt; Kehadiran (Libur/Sakit/Absen) — supaya target harian & hari kerja dihitung benar: " + '; '.join(f"{n} ({', '.join(tgl_pendek(x) for x in v)})" for n, v in tanpa.items()) + ".")
if off:
    saran.append("Kirim target harian baru ke rider yang tertinggal: " + ', '.join(f"{r['rider']} {r['ph1']} cup/hari" for r in off) + " sampai akhir bulan untuk mencapai 1.000 cup.")
if minus or d['satuanTakCocok']:
    s = f"Lakukan stock opname untuk {', '.join(r['bahan'] for r in minus)}"
    if d['satuanTakCocok']: s += "; cek juga satuan pembelian yang tidak cocok dengan satuan stok (pembeliannya tidak masuk hitungan stok): " + ', '.join(d['satuanTakCocok'])
    saran.append(s + ".")
if True:
    saran.append(f"<b>Settle data:</b> cek piutang {rp(tot_piutang)} ({len(set(x['customer'] for x in piutang))} customer) di Jeda Owner — kalau sudah dibayar, ubah statusnya; kalau belum, tagih. Kumpulkan juga kwitansi pembelian pekan ini lalu upload ke Claude supaya dicatat di Procurement. Rincian piutang ada di halaman Arus Kas.")

# ------------------------------------------------------------------ grafik
C.tren_penjualan(W, TMP + '/tren.png')
C.harian([f"{hari_singkat(x)} {D(x).day}/{D(x).month}" for x in hari_w], pj_now, pj_prev, TMP + '/harian.png')
C.komposisi(W, TMP + '/komposisi.png')
C.kas(W, TMP + '/kas.png')
C.rider_bar(riders, [RN[n]['cup'] for n in riders], [RP[n]['cup'] for n in riders], TMP + '/rider_bar.png')
C.rider_tren(W, {n: [rider_minggu(d, n, x)['cup'] for x in W] for n in riders}, TMP + '/rider_tren.png')
C.target(TG, TMP + '/target.png')

# ------------------------------------------------------------------ dokumen
PW, PH = landscape(A4); M = 15 * mm; CW = PW - 2 * M

def header(c, doc):
    c.saveState()
    c.setFillColor(HIJAU); c.rect(0, PH - 15 * mm, PW, 15 * mm, stroke=0, fill=1)
    c.drawImage(logo, M, PH - 13 * mm, height=11 * mm, width=11 * mm * 247 / 256, mask='auto')
    c.setFillColor(colors.white); c.setFont('FB', 12); c.drawString(M + 15 * mm, PH - 9.3 * mm, 'Laporan Mingguan Jeda.co')
    c.setFont('F', 10); c.drawRightString(PW - M, PH - 9.3 * mm, periode)
    c.setFillColor(ABU); c.setFont('F', 8.5)
    c.drawString(M, 8 * mm, f"Data: Google Sheet “Data Entry Jeda.co” (snapshot {tgl_panjang(hariIni)}) · logika hitung Jeda Report")
    c.drawRightString(PW - M, 8 * mm, f"Halaman {doc.page}")
    c.restoreState()

doc = BaseDocTemplate(out, pagesize=landscape(A4), leftMargin=M, rightMargin=M, topMargin=21 * mm, bottomMargin=14 * mm,
                      title=f"Laporan Mingguan Jeda.co {w['s']} s.d. {w['e']}", author='Claude untuk Jeda.co', keywords=titip(teks_owner(d)))
doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(M, 14 * mm, CW, PH - 35 * mm, id='f', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=header)])
st = []

# ============ HALAMAN 1: Ringkasan
st.append(Paragraph('Ringkasan pekan ini', H1))
st.append(Paragraph(f"Periode {periode} (Sabtu–Jumat) · dibandingkan pekan lalu {p['label']} · dibuat {tgl_panjang(hariIni)}", SUB))

def kpi(judul, nilai, sub):
    return [Paragraph(judul, ParagraphStyle('kj', parent=P, fontSize=9.5, leading=12, textColor=ABU)),
            Paragraph(nilai, ParagraphStyle('kv', parent=P, fontName='FX', fontSize=17, leading=21, textColor=HTUA)),
            Paragraph(sub, ParagraphStyle('ks', parent=P, fontSize=9.5, leading=12))]
K = [
    kpi('Penjualan bersih', jt(w['pb']), f"{chg(w['pb'], p['pb'])} vs {jt(p['pb'])}"),
    kpi('Laba kotor', jt(w['lk']), f"margin {angka(w['lk'] / w['pb'] * 100)}% · {chg(w['lk'], p['lk'])}"),
    kpi('Laba bersih', jt(w['lb']), f"margin {angka(w['lb'] / w['pb'] * 100)}% · {chg(w['lb'], p['lb'])}"),
    kpi('Arus kas bersih', jt(w['kas_net']), f"saldo akhir {jt(w['saldo_akhir'])}"),
    kpi('Total cup terjual', angka(cup_now), f"{chg(cup_now, cup_prev)} vs {angka(cup_prev)}"),
    kpi('Stok kritis', f"{len(kritis) + len(minus)} bahan", f"{len(kritis)} &lt; 7 hari · {len(minus)} minus di sistem"),
]
kt = Table([[x for x in K]], colWidths=[CW / 6] * 6)
kt.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.6, GARIS), ('INNERGRID', (0, 0), (-1, -1), 0.6, GARIS), ('BACKGROUND', (0, 0), (-1, -1), BG2),
                        ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7), ('LEFTPADDING', (0, 0), (-1, -1), 8)]))
# kpi cell = list of paragraphs -> wrap each into inner table
kt = Table([[Table([[x] for x in k], colWidths=[CW / 6 - 16], style=[('LEFTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 0.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 0.5)]) for k in K]], colWidths=[CW / 6] * 6)
kt.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.6, GARIS), ('INNERGRID', (0, 0), (-1, -1), 0.6, GARIS), ('BACKGROUND', (0, 0), (-1, -1), BG2),
                        ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7), ('LEFTPADDING', (0, 0), (-1, -1), 8)]))
st.append(kt); st.append(Spacer(1, 9))
kiri = [Paragraph('Temuan utama', H2S)] + [Paragraph(x, BUL, bulletText='•') for x in temuan]
kanan = [Paragraph('Saran tindakan', H2S)] + [Paragraph(x, BUL, bulletText=f"{i + 1}.") for i, x in enumerate(saran)]
two = Table([[kiri, kanan]], colWidths=[CW * 0.56, CW * 0.44])
two.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (0, 0), 14),
                         ('BACKGROUND', (1, 0), (1, 0), H3), ('LEFTPADDING', (1, 0), (1, 0), 10), ('RIGHTPADDING', (1, 0), (1, 0), 10), ('BOTTOMPADDING', (1, 0), (1, 0), 8)]))
st.append(two)
st.append(PageBreak())

# ============ HALAMAN 2: Penjualan
st.append(Paragraph('Penjualan', H1))
st.append(Paragraph('Tren 8 pekan (Sabtu–Jumat) dan penjualan harian pekan ini dibanding pekan lalu', SUB))
menu = sorted([(k, v) for k, v in w['menu'].items() if k != 'Ongkir/Add-ons'], key=lambda kv: -kv[1]['qty'])
mrows = [['Menu', 'Qty', 'vs pekan lalu', 'Omzet', 'Margin']]
for k, v in menu[:8]:
    pv = p['menu'].get(k, {'qty': 0})['qty']
    mrows.append([k, angka(v['qty']), chg(v['qty'], pv) if pv else '<font color="#6B7280">baru</font>', rp(v['omzet']), f"{angka((v['omzet'] - v['hpp']) / v['omzet'] * 100 if v['omzet'] else 0)}%"])
lain = menu[8:]
if lain: mrows.append([f"Lainnya ({len(lain)} menu)", angka(sum(v['qty'] for k, v in lain)), '', rp(sum(v['omzet'] for k, v in lain)), ''])
left = [Paragraph('Penjualan bersih & laba bersih per pekan', H2S), img(TMP + '/tren.png', CW * 0.58), Spacer(1, 4),
        Paragraph('Penjualan per hari', H2S), img(TMP + '/harian.png', CW * 0.58)]
right = [Paragraph('Menu terlaris pekan ini', H2S), tabel(mrows, [CW * 0.13, CW * 0.045, CW * 0.085, CW * 0.1, CW * 0.055], kanan=(1, 2, 3, 4)),
         Spacer(1, 6), Paragraph(f"Margin = (omzet − HPP resep) ÷ omzet. Total {angka(cup_now)} cup setara (termasuk cookies & penjualan owner).", NOTE)]
t2 = Table([[left, right]], colWidths=[CW * 0.59, CW * 0.41]); t2.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0)]))
st.append(t2); st.append(PageBreak())

# ============ HALAMAN 3: Laba Rugi
st.append(Paragraph('Laba Rugi', H1))
st.append(Paragraph('Pekan ini vs pekan lalu dan rata-rata 4 pekan sebelumnya. Beban tetap bulanan (gaji dasar, sewa, langganan, listrik, penyusutan) dibagi rata per hari.', SUB))
def row(label, k=None, f=None, naik_baik=True, bold=False, indent=False):
    a = f(w) if f else w.get(k, 0); b = f(p) if f else p.get(k, 0); c = sum((f(x) if f else x.get(k, 0)) for x in W4) / 4
    lab = ('&nbsp;&nbsp;&nbsp;' if indent else '') + (f"<b>{label}</b>" if bold else label)
    fmt = (lambda v: f"<b>{rp(v)}</b>") if bold else rp
    return [lab, fmt(a), fmt(b), chg(a, b, naik_baik) if b else '–', fmt(c)]
opx = sorted(set().union(*[set(x['opex_lines']) for x in W[-5:]]), key=lambda k: -w['opex_lines'].get(k, 0))
L = [['', 'Pekan ini', 'Pekan lalu', 'Ubah', 'Rata² 4 pk']]
L.append(row('Penjualan kotor', 'pk')); L.append(row('Diskon', 'diskon', naik_baik=False, indent=True)); L.append(row('Penjualan bersih', 'pb', bold=True))
L.append(row('HPP bahan', 'hpp_bahan', naik_baik=False, indent=True)); L.append(row('HPP kemasan', 'hpp_pack', naik_baik=False, indent=True)); L.append(row('HPP pecah/rusak', 'hpp_pecah', naik_baik=False, indent=True))
L.append(row('Laba kotor', 'lk', bold=True))
L.append(['Margin kotor', f"{angka(w['lk'] / w['pb'] * 100, 1)}%", f"{angka(p['lk'] / p['pb'] * 100, 1)}%", '', f"{angka(sum(x['lk'] for x in W4) / sum(x['pb'] for x in W4) * 100, 1)}%"])
i_op = len(L)
kecil = [k for k in opx if max(abs(x['opex_lines'].get(k, 0)) for x in W[-5:]) < 60000]
opx = [k for k in opx if k not in kecil]
for k in opx:
    if all(abs(x['opex_lines'].get(k, 0)) < 1 for x in W[-5:]): continue
    nm = k.replace('OPEX - ', '') + ('*' if k in d['estimasi'] and k in ['OPEX - Gaji Dasar', 'OPEX - Gaji Produksi', 'OPEX - Langganan Software', 'OPEX - Listrik/Charging', 'OPEX - Pulsa/Internet', 'OPEX - Sewa Lapak'] else '')
    L.append(row(nm, f=lambda x, k=k: x['opex_lines'].get(k, 0), naik_baik=False, indent=True))
if kecil: L.append(row(f'Lain-lain ({len(kecil)} pos kecil)', f=lambda x: sum(x['opex_lines'].get(k, 0) for k in kecil), naik_baik=False, indent=True))
L.append(row('Total OPEX', 'opex', naik_baik=False, bold=True))
L.append(row('Penyusutan aset', 'dep', naik_baik=False, indent=True))
L.append(row('Bahan habis pakai', 'habis_pakai', naik_baik=False, indent=True))
if any(abs(x['sel_opname']) > 1 for x in W[-5:]): L.append(row('Selisih stock opname', 'sel_opname', indent=True))
L.append(row('Laba bersih', 'lb', bold=True))
L.append(['Margin bersih', f"{angka(w['lb'] / w['pb'] * 100, 1)}%", f"{angka(p['lb'] / p['pb'] * 100, 1)}%", '', f"{angka(sum(x['lb'] for x in W4) / sum(x['pb'] for x in W4) * 100, 1)}%"])
hl = [('BACKGROUND', (0, i), (-1, i), H3) for i, r in enumerate(L) if i and '<b>' in str(r[0])]
lrt = tabel(L, [CW * 0.18, CW * 0.1, CW * 0.1, CW * 0.06, CW * 0.1], kanan=(1, 2, 3, 4), zebra=False, extra=hl + [('TOPPADDING', (0, 0), (-1, -1), 1.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.6)])
rightL = [img(TMP + '/komposisi.png', CW * 0.43), Spacer(1, 4),
          Paragraph('Catatan', H2S),
          Paragraph(f"* Beban tetap bulan {BULAN_P[D(hariIni).month - 1]} belum tercatat lengkap (mis. gaji dasar dibayar akhir bulan), jadi memakai angka bulan lalu sebagai estimasi per hari." if d['estimasi'] else "Beban tetap bulanan dibagi rata per hari dari angka bulanan Jeda Report.", NOTE),
          Paragraph(f"HPP dihitung dari resep × qty terjual (sama dengan Jeda Report). {len(d['menuTanpaResep'])} menu event/dessert belum punya resep sehingga HPP-nya Rp0.", NOTE),
          Paragraph('Lain-lain = ' + ', '.join(k.replace('OPEX - ', '') for k in kecil) + '. Bahan habis pakai = sisa belanja es batu & bahan sejenis yang tidak di-opname. Marketing/KOL = HPP produk gratis dari Jeda Owner + belanja materi promosi. Promo Gratis (Loyalty) = HPP cup gratis kartu stamp.', NOTE)]
t3 = Table([[lrt, rightL]], colWidths=[CW * 0.555, CW * 0.445]); t3.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (0, 0), 12)]))
st.append(t3); st.append(PageBreak())

# ============ HALAMAN 4: Cash Flow
st.append(Paragraph('Arus Kas (Cash Flow)', H1))
st.append(Paragraph('Basis kas: uang benar-benar masuk/keluar di tanggal itu. Pembelian hutang (SPayLater) baru dihitung saat dibayar; penjualan owner yang belum dibayar belum masuk kas.', SUB))
kk = sorted(set(w['kas']) | set(p['kas']) | set().union(*[set(x['kas']) for x in W4]), key=lambda k: (0 if w['kas'].get(k, 0) > 0 or 'Penjualan' in k or 'Modal' in k else 1, -abs(w['kas'].get(k, 0))))
pv = min(W, key=lambda x: x['kas'].get('Prive (pengambilan owner)', 0))
catatan_prive = f" Pengambilan owner (prive) terbesar dalam 8 pekan: {pv['label']} sebesar {rp(-pv['kas']['Prive (pengambilan owner)'])}." if pv['kas'].get('Prive (pengambilan owner)', 0) < -5e6 else ''
KR = [['', 'Pekan ini', 'Pekan lalu', 'Rata² 4 pekan']]
KR.append(['<b>Saldo kas awal pekan</b>', f"<b>{rp(w['saldo_awal'])}</b>", rp(p['saldo_awal']), ''])
for k in kk:
    if all(abs(x['kas'].get(k, 0)) < 1 for x in [w, p] + W4): continue
    KR.append(['&nbsp;&nbsp;&nbsp;' + k, rp(w['kas'].get(k, 0)), rp(p['kas'].get(k, 0)), rp(sum(x['kas'].get(k, 0) for x in W4) / 4)])
KR.append(['<b>Arus kas bersih</b>', f"<b>{rp(w['kas_net'], True)}</b>", rp(p['kas_net'], True), rp(avg4('kas_net'), True)])
KR.append(['<b>Saldo kas akhir pekan</b>', f"<b>{rp(w['saldo_akhir'])}</b>", rp(p['saldo_akhir']), ''])
hl = [('BACKGROUND', (0, i), (-1, i), H3) for i, r in enumerate(KR) if i and '<b>' in str(r[0])]
kast = tabel(KR, [CW * 0.2, CW * 0.095, CW * 0.095, CW * 0.095], kanan=(1, 2, 3), zebra=False, extra=hl)
HR = [['Hutang belum lunas', 'Tanggal', 'Nilai']] + [[h['item'][:38], tgl_pendek(h['tanggal']), rp(h['total'])] for h in hutang] + [['<b>Total</b>', '', f"<b>{rp(tot_hutang)}</b>"]]
pg = {}
for x in piutang: pg.setdefault(x['penjual'], [0, 0, 0]); pg[x['penjual']][0] += x['total']; pg[x['penjual']][1] += 1; pg[x['penjual']][2] = max(pg[x['penjual']][2], x['umur'])
pc = {}
for x in piutang:
    c = pc.setdefault(x['customer'] or '(tanpa nama)', {'penjual': x['penjual'], 'nilai': 0, 'tgl': x['tanggal']}); c['nilai'] += x['total']; c['tgl'] = min(c['tgl'], x['tanggal'])
pcs = sorted(pc.items(), key=lambda kv: kv[1]['tgl'])
PR = [['Piutang belum dibayar (customer)', 'Penjual', 'Sejak', 'Nilai']] + [[k[:30], v['penjual'], tgl_pendek(v['tgl']), rp(v['nilai'])] for k, v in pcs[:6]]
if len(pcs) > 6: PR.append([f"+{len(pcs) - 6} customer lain", "", "", rp(sum(v["nilai"] for k, v in pcs[6:]))])
PR.append(['<b>Total</b>', '', '', f"<b>{rp(tot_piutang)}</b>"])
rightK = [img(TMP + '/kas.png', CW * 0.4), Spacer(1, 6), tabel(HR, [CW * 0.27, CW * 0.07, CW * 0.11], kanan=(2,)), Spacer(1, 6),
          tabel(PR, [CW * 0.2, CW * 0.08, CW * 0.06, CW * 0.11], kanan=(3,)), Spacer(1, 3), Paragraph('Status piutang diambil dari Jeda Owner. Bila sebenarnya sudah dibayar, ubah statusnya supaya kas & laporan akurat.', NOTE)]
t4 = Table([[[kast, Spacer(1, 6), Paragraph('Saldo kas = saldo sistem Jeda Report (saldo awal + semua arus kas tercatat), belum dicocokkan dengan saldo rekening/tunai aktual.' + catatan_prive, NOTE)], rightK]],
           colWidths=[CW * 0.52, CW * 0.48])
t4.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (0, 0), 12)]))
st.append(t4); st.append(PageBreak())

# ============ HALAMAN 5: Critical stock
st.append(Paragraph('Critical Stock', H1))
st.append(Paragraph(f"Stok sistem per {tgl_panjang(hariIni)} (pembelian − pemakaian resep, direset oleh stock opname). Sisa hari = stok ÷ rata-rata pemakaian 28 hari terakhir. Saran beli = kebutuhan 14 hari − stok.", SUB))
def satu(v, s): return f"{angka(v, 0)} {s}"
CR = [['Bahan', 'Stok sistem', 'Pakai / hari', 'Sisa hari', 'Perkiraan habis', 'Beli terakhir', 'Saran beli (14 hari)', 'Status']]
ext = []
for r in kritis:
    CR.append([f"<b>{r['bahan']}</b>", satu(r['sistem'], r['satuan']), satu(r['rataHarian'], r['satuan']) if r['rataHarian'] >= 1 else f"{angka(r['rataHarian'], 1)} {r['satuan']}",
               f"<b>{angka(r['sisaHari'], 1)}</b>", tgl_pendek(r['habis']), tgl_pendek(r['beliTerakhir']['tanggal']) if r['beliTerakhir'] else '–', satu(r['saran'], r['satuan']), 'Kurang dari 7 hari'])
    ext.append(('BACKGROUND', (0, len(CR) - 1), (-1, len(CR) - 1), MBG if r['sisaHari'] < 3 else KBG))
for r in minus:
    CR.append([f"<b>{r['bahan']}</b>", f"<font color='#C2410C'>{satu(r['sistem'], r['satuan'])}</font>", satu(r['rataHarian'], r['satuan']) if r['rataHarian'] >= 1 else f"{angka(r['rataHarian'], 1)} {r['satuan']}",
               '0', 'sudah habis*', tgl_pendek(r['beliTerakhir']['tanggal']) if r['beliTerakhir'] else '–', 'cek fisik dulu', 'Minus di sistem'])
    ext.append(('BACKGROUND', (0, len(CR) - 1), (-1, len(CR) - 1), MBG))
st.append(Paragraph('Perlu tindakan', H2S))
st.append(tabel(CR, [CW * 0.17, CW * 0.11, CW * 0.1, CW * 0.07, CW * 0.11, CW * 0.1, CW * 0.13, CW * 0.21], kanan=(1, 2, 3, 6), zebra=False, extra=ext))
st.append(Spacer(1, 4))
st.append(Paragraph('* Stok minus artinya pemakaian menurut resep lebih besar dari pembelian yang tercatat. Biasanya karena pembelian belum dicatat, salah jenis/satuan di Procurement, atau resep belum sesuai — perlu stock opname untuk memastikan stok fisiknya. Merah = sisa &lt; 3 hari / minus, kuning = 3–7 hari.', NOTE))
if pantau:
    PRW = [['Bahan', 'Stok sistem', 'Pakai / hari', 'Sisa hari', 'Perkiraan habis', 'Beli terakhir', 'Saran beli (14 hari)']]
    for r in pantau:
        PRW.append([r['bahan'], satu(r['sistem'], r['satuan']), satu(r['rataHarian'], r['satuan']), angka(r['sisaHari'], 1), tgl_pendek(r['habis']),
                    tgl_pendek(r['beliTerakhir']['tanggal']) if r['beliTerakhir'] else '–', satu(r['saran'], r['satuan'])])
    st.append(Paragraph('Perlu dipantau (sisa 7–14 hari)', H2S))
    st.append(tabel(PRW, [CW * 0.2, CW * 0.13, CW * 0.12, CW * 0.08, CW * 0.13, CW * 0.12, CW * 0.15], kanan=(1, 2, 3, 6)))
st.append(PageBreak())

# ============ HALAMAN 6: Karyawan pekan ini
st.append(Paragraph('Penjualan per karyawan', H1))
st.append(Paragraph('Cup = Jumlah Cup + Cookies di Setoran + cup gratis loyalty (aturan target bonus). Pecah tidak dihitung.', SUB))
hdr = ['Karyawan'] + [f"{hari_singkat(x)}<br/>{D(x).day}/{D(x).month}" for x in hari_w] + ['Total cup', 'vs pekan lalu', 'Hari jualan', 'Rata²/hari', 'Penjualan', 'Gratis', 'Pecah', 'Selisih setor']
KR2 = [hdr]; ext = []
for n in riders:
    a, b = RN[n], RP[n]
    cells = []
    for j, x in enumerate(hari_w):
        if x in a['libur']:
            cells.append(f"<font color='#C2410C'>{'libur' if a['libur'][x] != 'Tanpa keterangan' else '–'}</font>")
            ext.append(('BACKGROUND', (1 + j, len(KR2)), (1 + j, len(KR2)), MBG))
        else: cells.append(angka(a['per'][x]))
    KR2.append([f"<b>{n}</b>"] + cells + [f"<b>{angka(a['cup'])}</b>", chg(a['cup'], b['cup']), f"{a['hari_jual']}/7", angka(a['rata'], 1), rp(a['penjualan']), angka(a['gratis']), angka(a['pecah']), rp(a['selisih'], True)])
for n in ['Rifqi', 'Rana']:
    a, b = OW[n], OP[n]
    if not (a['cup'] or a['nilai'] or b['cup'] or a['gratis']): continue
    o = d['owner'].get(n, {})
    cells = [angka(o.get(x, {}).get('cup', 0) + o.get(x, {}).get('cookies', 0)) if x in o else '' for x in hari_w]
    KR2.append([f"{n} <font color='#6B7280'>(owner)</font>"] + cells + [angka(a['cup']), chg(a['cup'], b['cup']), '', '', rp(a['nilai']), angka(a['gratis']), '', ''])
tot = ['<b>Total</b>'] + [f"<b>{angka(sum(RN[n]['per'][x] for n in riders) + sum(d['owner'].get(o, {}).get(x, {}).get('cup', 0) + d['owner'].get(o, {}).get(x, {}).get('cookies', 0) for o in ['Rifqi', 'Rana']))}</b>" for x in hari_w]
tot += [f"<b>{angka(sum(RN[n]['cup'] for n in riders) + sum(OW[o]['cup'] for o in OW))}</b>", '', '', '', f"<b>{rp(sum(RN[n]['penjualan'] for n in riders) + sum(OW[o]['nilai'] for o in OW))}</b>", '', '', '']
KR2.append(tot); ext.append(('BACKGROUND', (0, len(KR2) - 1), (-1, len(KR2) - 1), H3))
cw = [CW * 0.11] + [CW * 0.05] * 7 + [CW * 0.066, CW * 0.08, CW * 0.06, CW * 0.06, CW * 0.09, CW * 0.05, CW * 0.05, CW * 0.08]
st.append(tabel(KR2, cw, kanan=tuple(range(1, 16)), extra=ext))
st.append(Spacer(1, 3))
st.append(Paragraph("“–” merah = tidak ada setoran dan tidak ada catatan absensi; “libur” = tercatat libur/sakit di Absensi. Selisih setor dari Cek Setoran Jeda Admin (+ lebih setor, − kurang setor). Gratis owner = produk gratis/tester dari Jeda Owner (masuk biaya marketing).", NOTE))
g = Table([[[Paragraph('Cup pekan ini vs pekan lalu', H2S), img(TMP + '/rider_bar.png', CW * 0.47)], [Paragraph('Tren cup 8 pekan', H2S), img(TMP + '/rider_tren.png', CW * 0.47)]]], colWidths=[CW * 0.5, CW * 0.5])
g.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0)]))
st.append(g); st.append(PageBreak())

# ============ HALAMAN 7: Target bulan
bl = D(hariIni)
st.append(Paragraph(f"Progres target bonus {BULAN_P[bl.month - 1]} {bl.year}", H1))
st.append(Paragraph(f"Bonus bulanan: Rp300.000 di 1.000 cup, tambah Rp200.000 di 2.000 cup. Target harian = sisa cup ÷ sisa hari kerja mulai hari ini ({tgl_pendek(hariIni)}) sampai akhir periode.", SUB))
TR = [['Rider', 'Periode', 'Cup terkumpul', 'Rata²/hari', 'Sisa hari kerja', 'Target/hari ke 1.000', 'Target/hari ke 2.000', 'Proyeksi akhir bulan', 'Prediksi']]
ext = []
for r in TG:
    pred = 'Tembus 2.000' if r['proyeksi'] >= 2000 else ('Tembus 1.000' if r['proyeksi'] >= 1000 else ('Perlu dikejar' if r['proyeksi'] >= 800 else 'Belum tercapai'))
    TR.append([f"<b>{r['rider']}</b>", f"{tgl_pendek(r['start'])}–{tgl_pendek(r['end'])}", angka(r['total']), angka(r['rata'], 1), str(r['sisa_hari']),
               '<b>tercapai</b>' if r['ph1'] == 0 else f"<b>{r['ph1']}</b>", 'tercapai' if r['ph2'] == 0 else str(r['ph2']), angka(r['proyeksi']), pred])
    ext.append(('TEXTCOLOR', (8, len(TR) - 1), (8, len(TR) - 1), HIJAU if r['proyeksi'] >= 1000 else MERAH))
st.append(tabel(TR, [CW * 0.12, CW * 0.11, CW * 0.1, CW * 0.08, CW * 0.1, CW * 0.12, CW * 0.12, CW * 0.12, CW * 0.13], kanan=(2, 3, 4, 5, 6, 7), extra=ext))
st.append(Spacer(1, 6)); st.append(img(TMP + '/target.png', CW * 0.8))
st.append(Paragraph('Proyeksi = cup terkumpul + rata-rata cup per hari kerja × sisa hari kerja. Cup gratis loyalty dan penyesuaian cup di Penyesuaian Gaji sudah ikut dihitung.', NOTE))
st.append(PageBreak())

# ============ HALAMAN 8: Catatan data
st.append(Paragraph('Catatan data & metode', H1))
st.append(Paragraph('Hal-hal di bawah hanya dilaporkan, tidak ada data yang diubah.', SUB))
cat = []
if minus: cat.append(f"Stok minus di sistem: {', '.join(r['bahan'] + ' (' + angka(r['sistem']) + ' ' + r['satuan'] + ')' for r in minus)}.")
if d['satuanTakCocok']: cat.append(f"Satuan pembelian yang tidak cocok dengan satuan stok (pembeliannya tidak masuk hitungan stok): {', '.join(d['satuanTakCocok'])}.")
if d['menuTanpaResep']: cat.append(f"Menu tanpa resep (HPP dihitung Rp0) dalam 8 pekan terakhir: {', '.join(x['menu'] for x in d['menuTanpaResep'])}.")
bc = {n: RN[n]['belum_cek'] for n in riders if RN[n]['belum_cek']}
if bc: cat.append("Setoran pekan ini yang belum dicek di Cek Setoran: " + '; '.join(f"{n} ({', '.join(tgl_pendek(x) for x in v)})" for n, v in bc.items()) + ".")
if tanpa: cat.append("Hari tanpa setoran dan tanpa catatan Absensi: " + '; '.join(f"{n} ({', '.join(tgl_pendek(x) for x in v)})" for n, v in tanpa.items()) + ".")
if d['namaTakDikenal']: cat.append(f"Gaji dengan nama yang tidak dikenali: {', '.join(d['namaTakDikenal'])}.")
cat.append("Saldo kas di laporan adalah saldo sistem; sheet Saldo Kas Aktual masih kosong sehingga belum bisa dicocokkan dengan kas sebenarnya.")
for x in cat: st.append(Paragraph(x, BUL, bulletText='•'))
st.append(Paragraph('Metode', H2S))
cb = d.get('cek', {})
ok = [b for b, v in cb.items() if all(abs(a - b2) < 1 for k, (a, b2) in v.items() if k != 'cup')]
cek_teks = (f"Cek konsistensi: jumlah per pekan untuk bulan penuh ({', '.join(BULAN_P[int(b[5:]) - 1] + ' ' + b[:4] for b in ok)}) sama persis dengan angka bulanan Jeda Report (penjualan, HPP, OPEX, arus kas)." if ok and len(ok) == len(cb)
            else "PERINGATAN: jumlah per pekan tidak cocok dengan angka bulanan Jeda Report untuk " + ', '.join(b for b in cb if b not in ok) + " — logika Jeda Report mungkin berubah, angka perlu dicek.")
met = [
    "Pekan laporan = Sabtu s.d. Jumat. Angka dihitung ulang dari data mentah dengan fungsi yang sama dengan Jeda Report (resep & HPP, mapping akun, aturan gratis/pecah, hutang, piutang). " + cek_teks,
    "Laba rugi: penjualan, HPP, insentif & bonus harian, biaya variabel lain dicatat di tanggal transaksi. Gaji dasar, gaji produksi, sewa lapak, langganan software, listrik, pulsa dan penyusutan diakru rata per hari dari angka bulanan (bulan berjalan memakai angka bulan lalu bila belum tercatat).",
    "Arus kas: basis tanggal uang keluar/masuk. Hutang SPayLater baru keluar kas saat dibayar; penjualan owner masuk kas hanya bila status bayar “Sudah Dibayar”.",
    "Critical stock: memakai tabel persediaan Jeda Report (ambang stok menipis 7 hari).",
]
for x in met: st.append(Paragraph(x, BUL, bulletText='•'))

doc.build(st)
open(os.path.splitext(out)[0] + '.txt', 'w').write(teks_owner(d))
print('PDF', out)
