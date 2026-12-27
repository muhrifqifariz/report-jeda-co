# Teks WhatsApp untuk laporan mingguan. Teksnya dititipkan di dalam PDF (kolom Keywords),
# lalu dibaca lagi oleh Jeda Report saat PDF dibagikan.
import base64
from metrics import *

def titip(teks): return 'JEDAWA:' + base64.b64encode(teks.encode('utf-8')).decode('ascii')
def _naik(a, b):
    c = pct(a, b)
    if c is None: return ''
    if abs(c) < 0.5: return 'sama dengan pekan lalu'
    return f"{'naik' if c > 0 else 'turun'} {angka(abs(c))}% dari pekan lalu"
def _periode(w): return f"{HARI[D(w['s']).weekday()]} {tgl_pendek(w['s'])} - {HARI[D(w['e']).weekday()]} {tgl_pendek(w['e'])} {D(w['e']).year}"
def _rp(v): return rp(v).replace('−', '-')

def cup_tim(d, w): return sum(rider_minggu(d, n, w)['cup'] for n in d['rider'])
def urut_rider(d, w): return sorted(d['riderAktif'], key=lambda n: -rider_minggu(d, n, w)['cup'])

def teks_owner(d):
    w, p = d['weeks'][-1], d['weeks'][-2]
    cup, cupl = w['cup'] + w['cookies'], p['cup'] + p['cookies']
    kritis, minus, _ = stok_kritis(d)
    L = ['*Laporan Mingguan Jeda.co*', _periode(w), '',
         f"*Penjualan bersih:* {_rp(w['pb'])} ({_naik(w['pb'], p['pb'])})",
         f"*Laba bersih:* {_rp(w['lb'])} (pekan lalu {_rp(p['lb'])})",
         f"*Total cup:* {angka(cup)} ({_naik(cup, cupl)})",
         f"*Arus kas bersih:* {'+' if w['kas_net'] > 0 else ''}{_rp(w['kas_net'])}", '', '*Cup per rider*']
    for n in urut_rider(d, w):
        r = rider_minggu(d, n, w); L.append(f"{n} {angka(r['cup'])}" + (f" ({r['hari_jual']} hari jualan)" if r['hari_jual'] < 7 else ''))
    tb = [r for r in target_bulan(d) if r['proyeksi'] >= 1000]
    if tb: L += ['', '*Target 1.000 cup:* ' + ', '.join(f"{r['rider']} {'sudah tembus' if r['total'] >= 1000 else 'diproyeksikan tembus'} ({angka(r['total'])} cup)" for r in tb)]
    if kritis or minus: L.append('')
    if kritis: L.append('*Stok perlu dibeli:* ' + ', '.join(f"{r['bahan']} (sisa {angka(r['sisaHari'], 1)} hari)" for r in kritis))
    if minus: L.append('*Perlu stock opname:* ' + ', '.join(r['bahan'] for r in minus))
    return '\n'.join(L + ['', 'Detail lengkap ada di PDF.'])

def teks_tim(d):
    w, p = d['weeks'][-1], d['weeks'][-2]
    a, b = cup_tim(d, w), cup_tim(d, p)
    hari = [x for x in d['hariList'] if w['s'] <= x <= w['e']]
    per = {x: sum(rider_minggu(d, n, w)['per'][x] for n in d['rider']) for x in hari}
    top = max(hari, key=lambda x: per[x])
    L = ['*Laporan Mingguan Tim Jeda.co*', _periode(w), '',
         f"*Total tim:* {angka(a)} cup ({_naik(a, b)})",
         f"*Hari paling ramai:* {HARI[D(top).weekday()]} {tgl_pendek(top)}, {angka(per[top])} cup", '', '*Cup per rider*']
    for n in urut_rider(d, w):
        r = rider_minggu(d, n, w); L.append(f"{n} {angka(r['cup'])} cup ({r['hari_jual']} hari jualan)")
    return '\n'.join(L + ['', 'Rincian per hari dan 8 pekan terakhir ada di PDF. Terima kasih, semangat untuk pekan ini.'])
