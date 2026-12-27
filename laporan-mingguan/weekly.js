// Hitung data laporan mingguan Jeda.co (Sab-Jum) memakai logika Code.gs (rptBangunModel dkk).
// Usage: TZ=Asia/Jakarta node weekly.js <code.gs> <snapshot.json> <tglAkhirPekan yyyy-mm-dd> <out.json>
const { load } = require('./emu');
const fs = require('fs');
const [codePath, snapPath, akhir, outPath] = process.argv.slice(2);
const HOOK = "  globalThis.ONGKIR_MENU_LABEL = ONGKIR_MENU_LABEL; globalThis.STATUS_DP_TERBUKA = STATUS_DP_TERBUKA; // const tidak terlihat dari luar vm\n  globalThis.__RPT = { hppMenu, petakan, logGab, proc, setoran, absensi, idx, base, satuanJenis, unitDari, peng, riderList, B, F, jenisKeBaris, menuOwnerSub };\n  return {\n    piutangList, stok,";
const { ctx, ss } = load(codePath, snapPath, c => { if (c.indexOf("  return {\n    piutangList, stok,") < 0) throw new Error('hook point not found'); return c.replace("  return {\n    piutangList, stok,", HOOK); });
const m = ctx.rptBangunModel(ss, akhir.slice(0, 4));
const R = ctx.__RPT;
const N = v => Number(v) || 0;
const tgl = v => ctx.normTglStr(v);
const addDay = (t, n) => { const d = new Date(t + 'T00:00:00'); d.setDate(d.getDate() + n); return ctx.rptHariStr(d); };
const dim = b => ctx.rptHariDalamBulan(b);

// ---------- Minggu (8 pekan, Sab-Jum) ----------
const W = [];
for (let i = 7; i >= 0; i--) { const e = addDay(akhir, -7 * i), s = addDay(e, -6); W.push({ s, e }); }
const mulai = W[0].s.slice(0, 8) + '01';
const hariList = []; for (let d = mulai; d <= akhir; d = addDay(d, 1)) hariList.push(d);
const D = {}; hariList.forEach(d => { D[d] = { lr: {}, kas: {}, cupTot: 0, cookiesTot: 0 }; });
const add = (o, k, v) => { o[k] = (o[k] || 0) + v; };
const inR = d => d >= mulai && d <= akhir;

// ---------- Penjualan dari Log Gabungan ----------
const menuMinggu = {}; // weekIdx -> menu -> {qty, omzet}
const wIdx = d => W.findIndex(w => d >= w.s && d <= w.e);
const owner = {}; // penjual -> day -> {cup, nilai, belumBayar}
const contraVar = {}; // day -> baris -> v
R.logGab.forEach(r => {
  const d = tgl(r[2]); if (!inR(d)) return;
  const isOwner = String(r[0]) === 'Owner', penjual = String(r[3] || '').trim(), menu = String(r[5] || '').trim();
  const kategori = String(r[6] || ''), qty = N(r[10]), diskon = N(r[14]), total = N(r[15]), status = String(r[16] || '');
  const ongkir = menu === ctx.ONGKIR_MENU_LABEL, komplimen = ctx.rptIsKomplimen(r);
  const nonJual = !isOwner && /^(pecah|gratis)$/i.test(status.trim()) ? status.trim().toLowerCase() : '';
  const lr = D[d].lr, kas = D[d].kas;
  const contra = hpp => { Object.keys(hpp.sumber).forEach(s => { if (s.indexOf('Persediaan') === 0) return; add(contraVar[d] = contraVar[d] || {}, s, hpp.sumber[s] * qty); }); };
  if (nonJual) {
    if (ongkir || qty <= 0) return;
    const h = R.hppMenu(menu, d);
    if (nonJual === 'pecah') add(lr, 'HPP Pecah/Rusak', h.total * qty); else add(lr, 'OPEX - Promo Gratis (Loyalty)', h.total * qty);
    contra(h); return;
  }
  const nilaiBersih = komplimen ? 0 : total - diskon;
  if (!komplimen) { add(lr, 'Penjualan Kotor', total); add(lr, 'Diskon', diskon); }
  let cup = 0, cookies = 0;
  if (!ongkir) {
    if (kategori === 'Cookies') cookies = qty;
    else if (!isOwner) cup = N(r[13]);
    else cup = qty * (ctx.pengaliBerlaku(R.base.tabelKonversi, R.menuOwnerSub[menu] || 'Cup', d) || 1);
  }
  if (!komplimen) { D[d].cupTot += cup; D[d].cookiesTot += cookies; }
  if (!ongkir && qty > 0) {
    const h = R.hppMenu(menu, d);
    if (komplimen) add(lr, 'OPEX - Marketing/KOL', h.total * qty);
    else { add(lr, 'HPP Bahan', h.isi * qty); add(lr, 'HPP Packaging', h.pack * qty); }
    contra(h);
    if (!komplimen) { const wi = wIdx(d); const mm = (menuMinggu[wi] = menuMinggu[wi] || {}); const x = mm[menu] || (mm[menu] = { qty: 0, omzet: 0, hpp: 0, kategori }); x.qty += qty; x.omzet += nilaiBersih; x.hpp += h.total * qty; }
  }
  const lunas = !isOwner || /sudah/i.test(status);
  if (lunas && !komplimen) add(kas, 'Penjualan (setoran rider & owner lunas)', nilaiBersih);
  const adm = String(r[17] || '').match(/admin\s*rp\s*([\d.,]+)/i);
  if (isOwner && adm) { const v = N(adm[1].replace(/\./g, '').replace(',', '.')); add(lr, 'OPEX - Biaya QRIS/Admin', v); add(kas, 'Biaya QRIS/Admin', -v); }
  if (isOwner && !ongkir) {
    const o = (owner[penjual] = owner[penjual] || {}); const x = o[d] || (o[d] = { cup: 0, cookies: 0, nilai: 0, belum: 0, gratis: 0 });
    if (komplimen) x.gratis += qty; else { x.cup += cup; x.cookies += cookies; x.nilai += nilaiBersih; if (!lunas) x.belum += nilaiBersih; }
  }
});

// ---------- QRIS MDR dari Setoran ----------
R.setoran.forEach(r => {
  const d = tgl(r[1]); if (!inR(d)) return;
  const tarif = N(ctx.rptNilaiPengaturan(R.peng, 'TARIF_QRIS_PERSEN', d, 0));
  const q = N(r[6]); if (tarif > 0 && q > 0) { add(D[d].lr, 'OPEX - Biaya QRIS/Admin', q * tarif / 100); add(D[d].kas, 'Biaya QRIS/Admin', -q * tarif / 100); }
});

// ---------- Produk dibuang ----------
const shB = ss.getSheetByName('Produk Dibuang');
shB.getDataRange().getValues().slice(1).forEach(r => {
  const d = tgl(r[2]), menu = String(r[3] || '').trim(), qty = N(r[7]); if (!inR(d) || !menu || qty <= 0) return;
  const h = R.hppMenu(menu, d); add(D[d].lr, 'OPEX - Produk Dibuang', h.total * qty);
  Object.keys(h.sumber).forEach(s => { if (s.indexOf('Persediaan') === 0) return; add(contraVar[d] = contraVar[d] || {}, s, h.sumber[s] * qty); });
});

// ---------- Procurement ----------
const FIXED = ['OPEX - Gaji Dasar', 'OPEX - Gaji Produksi', 'OPEX - Sewa Lapak', 'OPEX - Langganan Software', 'OPEX - Listrik/Charging', 'OPEX - Pulsa/Internet'];
const namaRider = R.riderList.map(r => r.nama).sort((a, b) => b.length - a.length);
const bebanProc = {}; // utk cek
const hutangTerbuka = [];
R.proc.forEach(r => {
  const d = tgl(r[1]);
  const nama = String(r[2] || ''), jenis = String(r[3] || ''), kat = String(r[4] || ''), sub = String(r[10] || '');
  const total = N(r[5]); let baris = R.petakan(kat, jenis, sub, nama);
  const status = String(r[12] || ''), hTerbuka = ctx.isHutangTerbuka(status), tBayar = tgl(r[14]);
  if (hTerbuka) hutangTerbuka.push({ tanggal: d, item: nama, total, ket: String(r[13] || '') });
  // gaji: staf produksi / nama tak dikenal -> Gaji Produksi
  if (/^OPEX - (Gaji Dasar|Insentif Harian|Bonus)$/.test(baris) || kat === 'Gaji') {
    const nn = ctx.rptNormNama(nama); const cocok = namaRider.find(n => nn.indexOf(ctx.rptNormNama(n)) >= 0);
    const produksi = cocok && R.peng.some(p => String(p['Kunci']).trim() === 'STAF_PRODUKSI' && ctx.rptNormNama(p['Nilai']) === ctx.rptNormNama(cocok) && (!p['Berlaku Mulai'] || d >= p['Berlaku Mulai']));
    if (!cocok || produksi) baris = 'OPEX - Gaji Produksi';
  }
  // ---- kas: tanggal uang keluar ----
  const isHutang = hTerbuka || (tBayar && /^\d{4}-\d{2}-\d{2}$/.test(tBayar));
  const tKas = isHutang ? (hTerbuka ? null : tBayar) : d;
  if (tKas && inR(tKas)) {
    let kel;
    if (status === ctx.STATUS_DP_TERBUKA) kel = 'Uang muka pembelian (DP)';
    else if (baris === 'Aset Tetap') kel = 'Pembelian aset';
    else if (baris === 'Prive') kel = 'Prive (pengambilan owner)';
    else if (baris.indexOf('Persediaan') === 0) kel = 'Belanja bahan & kemasan';
    else if (/Gaji|Insentif|Bonus/.test(baris)) kel = 'Gaji, insentif & bonus';
    else if (baris === 'OPEX - Sewa Lapak') kel = 'Sewa lapak';
    else kel = 'Biaya operasional lain';
    add(D[tKas].kas, kel, -total);
  }
  // ---- beban (L/R) di tanggal beli ----
  if (!inR(d) || status === ctx.STATUS_DP_TERBUKA) return;
  if (baris.indexOf('Persediaan') === 0 || baris === 'Aset Tetap' || baris === 'Prive') return;
  if (baris === 'Non-operasional') { add(D[d].lr, 'Non-operasional', total); return; }
  if (FIXED.indexOf(baris) >= 0) return; // diakru rata per hari dari angka bulanan model
  add(D[d].lr, baris, total);
});
// kontra (bagian OPEX yg sudah masuk HPP via resep turunan) utk baris variabel
Object.keys(contraVar).forEach(d => Object.keys(contraVar[d]).forEach(s => {
  if (s === 'Penyusutan' || FIXED.indexOf(s) >= 0) return;
  add(D[d].lr, s, -contraVar[d][s]);
}));
// Modal masuk / pendapatan lain
const shM = ss.getSheetByName('Modal Aset Owner');
shM.getDataRange().getValues().slice(1).forEach(r => { const d = tgl(r[1]); if (!r[2] || !inR(d)) return; const v = N(r[4]);
  if (/modal/i.test(String(r[2]))) add(D[d].kas, 'Modal masuk', v); else { add(D[d].kas, 'Penjualan aset', v); add(D[d].lr, 'Pendapatan Lain', v); } });

// ---------- Beban tetap bulanan -> diakru per hari ----------
const bulanModel = b => { const fs2 = Object.values(m.F).filter(f => f.b === b); const op = {}; let dep = 0;
  fs2.forEach(f => { Object.keys(f.opex).forEach(l => add(op, l, f.opex[l])); dep += f.penyusutan; }); return { op, dep }; };
const bulanIni = akhir.slice(0, 7), hariIni = m.hariIni;
const estimasi = {};
const tetapBulan = {};
[...new Set(hariList.map(d => d.slice(0, 7)))].forEach(b => {
  const cur = bulanModel(b), prev = bulanModel(ctx.rptTambahBulan(b, -1));
  const lengkap = ctx.rptAkhirBulan(b) < hariIni;
  const t = {};
  FIXED.forEach(l => {
    const a = cur.op[l] || 0, p = prev.op[l] || 0;
    if (lengkap) t[l] = a; else { t[l] = Math.max(a, p); if (p > a) estimasi[l] = true; }
  });
  t['Penyusutan'] = cur.dep;
  // selisih opname & bahan habis pakai (bulanan model) -> rata per hari yg sudah berjalan
  const hariJalan = lengkap ? dim(b) : Number(hariIni.slice(8, 10));
  t._selisihOpname = (m.lrBulan[b] || {}).selisihOpname || 0; t._kecuali = (m.lrBulan[b] || {}).penyKecuali || 0; t._hariJalan = hariJalan;
  tetapBulan[b] = t;
});
hariList.forEach(d => {
  const b = d.slice(0, 7), t = tetapBulan[b], n = dim(b);
  FIXED.concat(['Penyusutan']).forEach(l => add(D[d].lr, l, t[l] / n));
  add(D[d].lr, 'Selisih Persediaan (Opname)', t._selisihOpname / t._hariJalan);
  add(D[d].lr, 'Bahan Habis Pakai', t._kecuali / t._hariJalan);
});

// ---------- Agregasi per minggu ----------
const sumW = (w, fn) => hariList.filter(d => d >= w.s && d <= w.e).reduce((s, d) => s + fn(D[d]), 0);
const keysLR = new Set(), keysKas = new Set();
hariList.forEach(d => { Object.keys(D[d].lr).forEach(k => keysLR.add(k)); Object.keys(D[d].kas).forEach(k => keysKas.add(k)); });
const saldoPada = d => { // saldo kas awal hari d
  const b = d.slice(0, 7); let s = m.kasBulan[b].saldoAwal;
  for (let x = b + '-01'; x < d; x = addDay(x, 1)) {
    if (D[x]) s += Object.values(D[x].kas).reduce((a, v) => a + v, 0);
    else throw new Error('saldo: hari di luar rentang ' + x);
  }
  return s;
};
// pastikan rentang hari mencakup awal bulan pertama utk saldo
const weeks = W.map((w, i) => {
  const lr = {}, kas = {};
  keysLR.forEach(k => lr[k] = sumW(w, x => x.lr[k] || 0));
  keysKas.forEach(k => kas[k] = sumW(w, x => x.kas[k] || 0));
  return { ...w, lr, kas, cup: sumW(w, x => x.cupTot), cookies: sumW(w, x => x.cookiesTot), menu: menuMinggu[i] || {} };
});

// ---------- Cek konsistensi: bulan penuh vs model ----------
const cek = {};
const bulanPenuh = [...new Set(hariList.map(d => d.slice(0, 7)))].filter(b => hariList.includes(b + '-01') && ctx.rptAkhirBulan(b) <= akhir);
bulanPenuh.forEach(b => {
  const ds = hariList.filter(d => d.slice(0, 7) === b);
  const s = fn => ds.reduce((a, d) => a + fn(D[d]), 0);
  const fs2 = Object.values(m.F).filter(f => f.b === b); const sf = fn => fs2.reduce((a, f) => a + fn(f), 0);
  const kasModel = m.kasBulan[b].saldoAkhir - m.kasBulan[b].saldoAwal;
  cek[b] = {
    pk: [s(x => x.lr['Penjualan Kotor'] || 0), sf(f => f.pk)],
    hpp: [s(x => (x.lr['HPP Bahan'] || 0) + (x.lr['HPP Packaging'] || 0) + (x.lr['HPP Pecah/Rusak'] || 0)), sf(f => f.hppIsi + f.hppPack + f.hppPecah)],
    opex: [s(x => Object.keys(x.lr).filter(k => /^OPEX/.test(k)).reduce((a, k) => a + x.lr[k], 0)), sf(f => Object.values(f.opex).reduce((a, v) => a + v, 0))],
    kas: [s(x => Object.values(x.kas).reduce((a, v) => a + v, 0)), kasModel],
    cup: [s(x => x.cupTot), sf(f => f.cup)],
  };
});

// ---------- Karyawan (cup per aturan bonus, via getTargetMingguan) ----------
const tm = {};
[...new Set(hariList.map(d => d.slice(0, 7)))].forEach(b => { tm[b] = JSON.parse(ctx.handleGetTargetMingguan(ss, { bulan: b, segar: '1' })._s); });
const rider = {};
Object.values(tm).forEach(t => t.riders.forEach(x => { const o = rider[x.rider] || (rider[x.rider] = { perHari: {}, libur: {}, gerobak: [], mulaiKerja: x.mulaiKerja, selesaiKerja: x.selesaiKerja });
  Object.assign(o.perHari, x.perHari); Object.assign(o.libur, x.libur); x.gerobak.forEach(g => { if (!o.gerobak.some(z => z.unit === g.unit && z.mulai === g.mulai)) o.gerobak.push(g); }); }));
const tmKini = tm[bulanIni];
// setoran per rider per hari
const setr = {};
R.setoran.forEach(r => { const d = tgl(r[1]); if (!inR(d)) return; const k = String(r[2]).trim(); const o = (setr[k] = setr[k] || {});
  o[d] = { penjualan: N(r[3]), komisi: N(r[4]), qris: N(r[6]), cash: N(r[8]), cup: N(r[10]), cookies: N(r[11]), esBatu: N(r[13]) }; });
// pecah/gratis dari Log
const logS = ss.getSheetByName('Log'); const pg = {};
logS.getDataRange().getValues().slice(1).forEach(r => { const d = tgl(r[1]); if (!inR(d)) return; const k = String(r[2]).trim(); const o = ((pg[k] = pg[k] || {})[d] = (pg[k] || {})[d] || { pecah: 0, gratis: 0 }); o.pecah += N(r[14]); o.gratis += N(r[15]); });
// cek setoran
const cs = {};
ss.getSheetByName('Cek Setoran').getDataRange().getValues().slice(1).forEach(r => { const d = tgl(r[2]); if (!inR(d)) return; const k = String(r[3]).trim(); (cs[k] = cs[k] || {})[d] = { seharusnya: N(r[4]), diterima: N(r[5]), selisih: N(r[6]), tindakan: String(r[7] || ''), status: String(r[8] || '') }; });
const absS = {};
R.absensi.forEach(a => { const d = tgl(a[1]); if (!inR(d)) return; (absS[String(a[0]).trim()] = absS[String(a[0]).trim()] || {})[d] = String(a[2]); });

const out = {
  dibuat: new Date().toISOString(), hariIni, akhir, weeks, hariList,
  harian: Object.fromEntries(hariList.map(d => [d, { cup: D[d].cupTot, cookies: D[d].cookiesTot, penjualan: D[d].lr['Penjualan Kotor'] || 0 }])),
  saldoAwalMinggu: W.map(w => saldoPada(w.s)), saldoAkhir: saldoPada(akhir) + Object.values(D[akhir].kas).reduce((a, v) => a + v, 0),
  estimasi: Object.keys(estimasi), tetapBulan, cek,
  rider, tmKini: { target1: tmKini.target1, target2: tmKini.target2, riders: tmKini.riders.map(x => ({ rider: x.rider, start: x.start, end: x.end, total: x.total, totalGratis: x.totalGratis, penyesuaian: x.penyesuaian, bonus: x.bonus, tierLabel: x.tierLabel, libur: x.libur, perHari: x.perHari, selesaiKerja: x.selesaiKerja })) },
  setoran: setr, pecahGratis: pg, cekSetoran: cs, absensi: absS, owner,
  riderAktif: R.riderList.filter(r => !r.selesai || r.selesai >= hariIni).map(r => r.nama),
  piutang: m.piutangList, hutangTerbuka,
  stok: m.stok.tabelDi(hariIni).map(r => ({ bahan: r.bahan, kategori: r.kategori, satuan: r.satuan, sistem: r.sistem, fisik: r.fisik, rataHarian: r.rataHarian, sisaHari: r.sisaHari, status: r.status, tglOpname: r.tglOpname, nilai: r.nilai, harga: r.harga, pembelian: r.pembelian, beliTerakhir: ((m.beliList[r.bahan] || []).filter(x => x.tanggal <= hariIni).sort((a, b) => a.tanggal < b.tanggal ? 1 : -1)[0] || null) })),
  ambangStok: m.stok.ambang, menuTanpaResep: Object.values(m.menuTanpaResep).filter(x => Object.keys(x.bulan).some(b => b >= mulai.slice(0, 7))).map(x => ({ menu: x.menu, qty: x.qty })),
  namaTakDikenal: m.namaTakDikenal, satuanTakCocok: Object.keys(m.satuanTakCocok),
  neracaBulanIni: m.neraca[bulanIni], kasBulanModel: m.kasBulan,
};
fs.writeFileSync(outPath, JSON.stringify(out));
console.log('ok weeks', W.map(w => w.s + '..' + w.e).join(' | '));
console.log('cek', JSON.stringify(cek));
