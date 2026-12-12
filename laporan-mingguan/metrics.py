# Olah weekly.json -> angka siap pakai untuk laporan (dipakai build_pdf.py)
import json, math, datetime as dt

HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
BULAN_P = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']

def D(s): return dt.date.fromisoformat(s)
def tgl_pendek(s): d = D(s); return f"{d.day} {BULAN[d.month-1]}"
def tgl_panjang(s): d = D(s); return f"{HARI[d.weekday()]}, {d.day} {BULAN_P[d.month-1]} {d.year}"
def hari_singkat(s): d = D(s); return HARI[d.weekday()][:3]

def rp(v, tanda=False):
    v = round(v or 0)
    s = f"{abs(v):,}".replace(',', '.')
    if v < 0: return '−Rp' + s
    return ('+Rp' if tanda and v > 0 else 'Rp') + s
def jt(v): return f"{(v or 0)/1e6:.1f}".replace('.', ',') + ' jt'
def angka(v, dec=0):
    if v is None: return '–'
    s = f"{abs(v):,.{dec}f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    return ('−' if v < 0 else '') + s
def pct(a, b):
    if not b: return None
    return (a - b) / abs(b) * 100

def load(path):
    d = json.load(open(path))
    W = d['weeks']
    for w in W:
        lr = w['lr']; g = lambda k: lr.get(k, 0)
        w['pk'] = g('Penjualan Kotor'); w['diskon'] = g('Diskon'); w['pb'] = w['pk'] - w['diskon']
        w['hpp_bahan'] = g('HPP Bahan'); w['hpp_pack'] = g('HPP Packaging'); w['hpp_pecah'] = g('HPP Pecah/Rusak')
        w['hpp'] = w['hpp_bahan'] + w['hpp_pack'] + w['hpp_pecah']
        w['lk'] = w['pb'] - w['hpp']
        w['opex_lines'] = {k: v for k, v in lr.items() if k.startswith('OPEX')}
        w['opex'] = sum(w['opex_lines'].values())
        w['dep'] = g('Penyusutan'); w['sel_opname'] = g('Selisih Persediaan (Opname)'); w['habis_pakai'] = g('Bahan Habis Pakai')
        w['nonop'] = g('Non-operasional'); w['lain'] = g('Pendapatan Lain')
        w['lb'] = w['lk'] - w['opex'] - w['dep'] + w['sel_opname'] - w['habis_pakai'] - w['nonop'] + w['lain']
        k = w['kas']
        w['kas_masuk'] = sum(v for v in k.values() if v > 0)
        w['kas_keluar'] = -sum(v for v in k.values() if v < 0)
        w['kas_net'] = sum(k.values())
        w['label'] = f"{tgl_pendek(w['s'])}–{tgl_pendek(w['e'])}"
        w['label2'] = f"{D(w['s']).day}/{D(w['s']).month}–{D(w['e']).day}/{D(w['e']).month}"
    for i, w in enumerate(W):
        w['saldo_awal'] = d['saldoAwalMinggu'][i]
        w['saldo_akhir'] = d['saldoAwalMinggu'][i + 1] if i + 1 < len(W) else d['saldoAkhir']
    return d

def gaji_baris(l):
    return any(x in l for x in ['Gaji', 'Insentif', 'Bonus'])

def rider_minggu(d, nama, w):
    hari = [x for x in d['hariList'] if w['s'] <= x <= w['e']]
    ph = d['rider'].get(nama, {}).get('perHari', {})
    st = d['setoran'].get(nama, {}); pgx = d['pecahGratis'].get(nama, {}); cs = d['cekSetoran'].get(nama, {}); ab = d['absensi'].get(nama, {})
    per = {x: ph.get(x, 0) for x in hari}
    jual = [x for x in hari if x in st]
    cup = sum(per.values())
    return {
        'per': per, 'cup': cup, 'hari_jual': len(jual), 'libur': {x: ab.get(x, 'Tanpa keterangan') for x in hari if x not in st},
        'penjualan': sum(st[x]['penjualan'] for x in jual), 'komisi': sum(st[x]['komisi'] for x in jual),
        'qris': sum(st[x]['qris'] for x in jual),
        'gratis': sum(pgx.get(x, {}).get('gratis', 0) for x in hari), 'pecah': sum(pgx.get(x, {}).get('pecah', 0) for x in hari),
        'selisih': sum(cs.get(x, {}).get('selisih', 0) for x in hari),
        'selisih_list': [(x, cs[x]['selisih'], cs[x]['tindakan']) for x in hari if x in cs and cs[x]['selisih']],
        'belum_cek': [x for x in jual if x not in cs],
        'rata': cup / len(jual) if jual else 0,
    }

def owner_minggu(d, nama, w):
    o = d['owner'].get(nama, {})
    hari = [x for x in d['hariList'] if w['s'] <= x <= w['e']]
    s = lambda k: sum(o.get(x, {}).get(k, 0) for x in hari)
    return {'cup': s('cup') + s('cookies'), 'nilai': s('nilai'), 'belum': s('belum'), 'gratis': s('gratis')}

def target_bulan(d):
    hi = d['hariIni']; out = []
    for r in d['tmKini']['riders']:
        if r['rider'] not in d['riderAktif']: continue
        start, end = r['start'], r['end']
        tot = r['total']
        mulai = hi if hi not in r['perHari'] else (D(hi) + dt.timedelta(days=1)).isoformat()
        sisa = 0; x = D(max(mulai, start))
        while x <= D(end):
            if x.isoformat() not in r['libur']: sisa += 1
            x += dt.timedelta(days=1)
        jalan = 0; x = D(start)
        while x < D(max(mulai, start)):
            if x.isoformat() not in r['libur']: jalan += 1
            x += dt.timedelta(days=1)
        rata = (tot - r['penyesuaian']) / jalan if jalan else 0
        ph = lambda T: 0 if tot >= T else (math.ceil((T - tot) / sisa) if sisa else None)
        proy = round(tot + rata * sisa)
        out.append({'rider': r['rider'], 'start': start, 'end': end, 'total': tot, 'gratis': r['totalGratis'], 'sisa_hari': sisa, 'jalan': jalan,
                    'rata': rata, 'ph1': ph(1000), 'ph2': ph(2000), 'proyeksi': proy, 'tier': r['tierLabel']})
    return out

def stok_kritis(d):
    ambang = d['ambangStok']['menipis']; hi = D(d['hariIni'])
    kritis, minus, pantau = [], [], []
    for r in d['stok']:
        sh = r['sisaHari']
        if r['status'] == 'Stok minus':
            minus.append(r); continue
        if sh is None: continue
        if sh < ambang: kritis.append(r)
        elif sh < 14: pantau.append(r)
    for r in kritis + pantau:
        r['habis'] = (hi + dt.timedelta(days=int(r['sisaHari']))).isoformat()
        r['saran'] = max(0, r['rataHarian'] * 14 - max(r['sistem'], 0))
    for r in minus:
        r['saran'] = r['rataHarian'] * 14
    kritis.sort(key=lambda r: r['sisaHari']); pantau.sort(key=lambda r: r['sisaHari']); minus.sort(key=lambda r: r['sistem'] / max(r['rataHarian'], 1e-9))
    return kritis, minus, pantau
