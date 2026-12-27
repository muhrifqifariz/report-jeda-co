#!/usr/bin/env bash
# Laporan Mingguan Jeda.co (PDF). Usage:
#   bash run.sh <file.xlsx export "Data Entry Jeda.co"> <folder output> [tgl akhir pekan yyyy-mm-dd, bawaan = Jumat kemarin]
# Butuh: node, python3 (openpyxl, matplotlib, reportlab, pillow), git.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
XLSX="$1"; OUT="$2"; AKHIR="${3:-}"
if [ -z "$AKHIR" ]; then
  # Jumat terakhir sebelum hari ini (zona Asia/Jakarta)
  AKHIR=$(TZ=Asia/Jakarta python3 -c "import datetime as d;t=d.date.today();x=t-d.timedelta(days=1)
while x.weekday()!=4: x-=d.timedelta(days=1)
print(x)")
fi
AWAL=$(python3 -c "import datetime as d;print(d.date.fromisoformat('$AKHIR')-d.timedelta(days=6))")
mkdir -p "$OUT"; WORK="$OUT/_kerja"; mkdir -p "$WORK"
# backend Jeda (Code.gs.txt) terbaru dari repo Rider
if [ ! -f "$WORK/rider/Code.gs.txt" ]; then git clone -q --depth 1 https://github.com/muhrifqifariz/data-penjualan-jeda-co.git "$WORK/rider"; fi
python3 "$DIR/xlsx2json.py" "$XLSX" "$WORK/snapshot.json" > /dev/null
TZ=Asia/Jakarta node "$DIR/weekly.js" "$WORK/rider/Code.gs.txt" "$WORK/snapshot.json" "$AKHIR" "$WORK/weekly.json"
PDF="$OUT/Laporan_Mingguan_Jeda_${AWAL}_sd_${AKHIR}.pdf"
python3 "$DIR/build_pdf.py" "$WORK/weekly.json" "$PDF" "$DIR/../logo-j.png"
PDFTIM="$OUT/Laporan_Mingguan_Tim_Jeda_${AWAL}_sd_${AKHIR}.pdf"
python3 "$DIR/build_pdf_tim.py" "$WORK/weekly.json" "$PDFTIM" "$DIR/../logo-j.png"
echo "SELESAI $PDF"
echo "SELESAI $PDFTIM"
