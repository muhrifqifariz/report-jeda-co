# Laporan Mingguan Jeda.co (PDF)

Membuat PDF laporan mingguan (Sabtu–Jumat) dari export xlsx Google Sheet "Data Entry Jeda.co":
ringkasan & saran, penjualan, laba rugi, arus kas, critical stock (< 7 hari), penjualan per karyawan,
progres target bonus bulanan, dan catatan data.

Angka dihitung dengan fungsi asli Jeda Report (`rptBangunModel`, `hppMenu`, `handleGetTargetMingguan`,
tabel persediaan) dari `Code.gs.txt` repo data-penjualan-jeda-co, dijalankan di emulator Apps Script
(`emu.js`, hanya membaca snapshot — tidak menulis ke Sheet). Jumlah per pekan untuk bulan penuh dicek
otomatis terhadap angka bulanan Jeda Report; hasil cek ada di halaman terakhir PDF.

`run.sh` juga membuat `Laporan_Mingguan_Tim_Jeda_*.pdf` untuk karyawan (hanya cup, tanpa nominal uang:
susunannya mengikuti laporan owner: 3 halaman: ringkasan singkat + per karyawan, harian + histori 8 pekan, target). Tiap PDF membawa teks WhatsApp di
Keywords (`JEDAWA:<base64>`, dibuat `teks_wa.py`, juga ditulis ke file .txt), dibaca tombol Bagikan di Jeda Report.

```
bash run.sh Data_Entry_Jeda.xlsx out/            # pekan Sabtu–Jumat terakhir
bash run.sh Data_Entry_Jeda.xlsx out/ 2026-12-11 # pekan yang berakhir Jumat 11 Des 2026
```

File: `weekly.js` (hitung per hari/pekan), `metrics.py` (olah angka), `charts.py` (grafik),
`build_pdf.py` (PDF owner), `build_pdf_tim.py` (PDF tim), `teks_wa.py` (teks WhatsApp), `xlsx2json.py` (snapshot), `emu.js` (emulator Apps Script).
Folder ini tidak dipakai oleh aplikasi Jeda Report.
