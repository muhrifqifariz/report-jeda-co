import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter
import numpy as np

FD = '/usr/share/fonts/truetype/google-fonts/ofl/firasans/'
for f in ['FiraSans-Regular.ttf', 'FiraSans-SemiBold.ttf', 'FiraSans-Bold.ttf']: fm.fontManager.addfont(FD + f)
plt.rcParams.update({'font.family': 'Fira Sans', 'font.size': 10, 'axes.edgecolor': '#D1D5DB', 'axes.labelcolor': '#374151',
                     'xtick.color': '#4B5563', 'ytick.color': '#4B5563', 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#EEF0EA', 'grid.linewidth': 0.8, 'axes.axisbelow': True, 'legend.frameon': False})

HIJAU, HIJAU_TUA, HIJAU2, HIJAU3 = '#627427', '#3F4D17', '#A9B97A', '#E8EDD9'
MERAH, KUNING, ABU, TEKS = '#C2410C', '#B45309', '#9CA3AF', '#1F2A1A'
PALET = ['#627427', '#C2410C', '#2563A6', '#7C3AED', '#0F766E', '#B45309']

def fjt(v, _=None):
    x = v / 1e6
    return (f"{x:.0f}" if abs(x - round(x)) < 1e-9 else f"{x:.1f}".replace('.', ',')) + ' jt'
def fjt1(v): return f"{v/1e6:.1f}".replace('.', ',')

def save(fig, path):
    fig.savefig(path, dpi=200, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)

def tren_penjualan(W, path, w=7.4, h=2.9):
    fig, ax = plt.subplots(figsize=(w, h))
    x = np.arange(len(W)); pb = [k['pb'] for k in W]; lb = [k['lb'] for k in W]
    cols = [HIJAU2] * (len(W) - 1) + [HIJAU]
    b = ax.bar(x, pb, color=cols, width=0.62, label='Penjualan bersih')
    ax.plot(x, lb, color=HIJAU_TUA, marker='o', lw=2, ms=5, label='Laba bersih')
    for i, v in enumerate(pb): ax.text(i, v + max(pb) * 0.02, fjt1(v), ha='center', va='bottom', fontsize=8.5, color=TEKS, fontweight='semibold' if i == len(W) - 1 else 'normal')
    for i, v in enumerate(lb): ax.text(i + 0.12, v + max(pb) * 0.03, fjt1(v), ha='left', va='bottom', fontsize=7.5, color=HIJAU_TUA, bbox=dict(facecolor='white', edgecolor='none', pad=0.6, alpha=0.85))
    ax.set_xticks(x, [k['label2'] for k in W], fontsize=8.5)
    ax.yaxis.set_major_formatter(FuncFormatter(fjt)); ax.set_ylim(min(0, min(lb) * 1.3), max(pb) * 1.15)
    ax.axhline(0, color='#9CA3AF', lw=0.8)
    ax.legend(loc='upper right', ncol=2, fontsize=8.5)
    save(fig, path)

def harian(hari, now, prev, path, w=7.4, h=2.6, ylab='Penjualan'):
    fig, ax = plt.subplots(figsize=(w, h))
    x = np.arange(len(hari))
    ax.bar(x - 0.2, prev, width=0.38, color=HIJAU3, edgecolor=HIJAU2, label='Pekan lalu')
    ax.bar(x + 0.2, now, width=0.38, color=HIJAU, label='Pekan ini')
    for i, v in enumerate(now): ax.text(i + 0.2, v, fjt1(v), ha='center', va='bottom', fontsize=7.5)
    ax.set_xticks(x, hari, fontsize=9)
    ax.yaxis.set_major_formatter(FuncFormatter(fjt))
    ax.set_ylim(0, max(max(now), max(prev)) * 1.25)
    ax.legend(loc='upper left', ncol=2, fontsize=8.5)
    save(fig, path)

def komposisi(W, path, w=7.4, h=2.9):
    fig, ax = plt.subplots(figsize=(w, h))
    x = np.arange(len(W))
    hpp = np.array([k['hpp'] for k in W]); opex = np.array([k['opex'] + k['dep'] + k['habis_pakai'] - k['sel_opname'] + k['nonop'] - k['lain'] for k in W])
    lb = np.array([k['lb'] for k in W])
    ax.bar(x, hpp, color='#D6DEC0', width=0.62, label='HPP')
    ax.bar(x, opex, bottom=hpp, color=ABU, width=0.62, label='OPEX + penyusutan')
    ax.bar(x, np.clip(lb, 0, None), bottom=hpp + opex, color=HIJAU, width=0.62, label='Laba bersih')
    for i in range(len(W)):
        pb = W[i]['pb']; m = W[i]['lb'] / pb * 100 if pb else 0
        ax.text(i, hpp[i] + opex[i] + max(lb[i], 0) + 1.5e5, f"{m:.0f}%", ha='center', va='bottom', fontsize=8.5, color=HIJAU_TUA, fontweight='semibold')
    ax.set_xticks(x, [k['label2'] for k in W], fontsize=8.5)
    ax.yaxis.set_major_formatter(FuncFormatter(fjt))
    ax.set_ylim(0, max(hpp + opex + np.clip(lb, 0, None)) * 1.15)
    ax.legend(loc='upper right', ncol=3, fontsize=8.5)
    ax.set_title('Angka di atas batang = margin laba bersih', fontsize=8.5, color='#6B7280', loc='left')
    save(fig, path)

def kas(W, path, w=7.4, h=2.9):
    fig, ax = plt.subplots(figsize=(w, h))
    x = np.arange(len(W))
    ax.bar(x - 0.2, [k['kas_masuk'] for k in W], width=0.38, color=HIJAU, label='Kas masuk')
    ax.bar(x + 0.2, [-k['kas_keluar'] for k in W], width=0.38, color='#E5B8A5', label='Kas keluar')
    s = [k['saldo_akhir'] for k in W]
    ax.plot(x, s, color=TEKS, marker='o', lw=1.8, ms=4, label='Saldo kas akhir pekan')
    for i, v in enumerate(s): ax.text(i, v + 1.2e6, fjt1(v), ha='center', fontsize=7.5, color=TEKS)
    ax.axhline(0, color='#6B7280', lw=0.8)
    ax.set_xticks(x, [k['label2'] for k in W], fontsize=8.5)
    ax.yaxis.set_major_formatter(FuncFormatter(fjt))
    ax.legend(loc='lower left', ncol=3, fontsize=8.5)
    save(fig, path)

def rider_bar(names, now, prev, path, w=5.0, h=2.7, xlab='cup (cup + cookies + gratis loyalty)'):
    fig, ax = plt.subplots(figsize=(w, h))
    y = np.arange(len(names))[::-1]
    ax.barh(y + 0.2, prev, height=0.38, color=HIJAU3, edgecolor=HIJAU2, label='Pekan lalu')
    ax.barh(y - 0.2, now, height=0.38, color=HIJAU, label='Pekan ini')
    for i, v in enumerate(now): ax.text(v + 3, y[i] - 0.2, f"{v:.0f}", va='center', fontsize=8.5, fontweight='semibold')
    for i, v in enumerate(prev): ax.text(v + 3, y[i] + 0.2, f"{v:.0f}", va='center', fontsize=7.5, color='#6B7280')
    ax.set_yticks(y, names, fontsize=9); ax.set_xlabel(xlab, fontsize=8)
    ax.set_xlim(0, max(now + prev) * 1.18); ax.grid(axis='y', visible=False)
    ax.legend(loc='lower right', fontsize=8)
    save(fig, path)

def rider_tren(W, series, path, w=5.0, h=2.7):
    fig, ax = plt.subplots(figsize=(w, h))
    x = np.arange(len(W))
    for i, (n, ys) in enumerate(series.items()):
        ax.plot(x, ys, marker='o', ms=3.5, lw=1.8, color=PALET[i % len(PALET)], label=n)
        ax.text(x[-1] + 0.12, ys[-1], f"{ys[-1]:.0f}", va='center', fontsize=8, color=PALET[i % len(PALET)])
    ax.set_xticks(x, [k['label2'].split('–')[0] for k in W], fontsize=8)
    ax.set_xlabel('awal pekan (Sabtu)', fontsize=8)
    ax.set_ylabel('cup / pekan', fontsize=8); ax.set_ylim(0, None)
    ax.legend(fontsize=7.5, ncol=2, loc='upper right')
    save(fig, path)

def target(rows, path, w=7.4, h=2.5):
    fig, ax = plt.subplots(figsize=(w, h))
    y = np.arange(len(rows))[::-1]
    for i, r in enumerate(rows):
        ax.barh(y[i], 2000, color='#F3F4F6', height=0.55)
        ax.barh(y[i], r['proyeksi'], color=HIJAU3, height=0.55)
        ax.barh(y[i], r['total'], color=HIJAU, height=0.55)
        ax.text(r['total'] + 15, y[i], f"{r['total']:.0f}", va='center', fontsize=8.5, color='white' if r['total'] > 200 else TEKS, fontweight='semibold') if False else None
        ax.text(max(r['proyeksi'], r['total']) + 20, y[i], f"sekarang {r['total']:,.0f} · proyeksi {r['proyeksi']:,.0f}".replace(',', '.'), va='center', fontsize=8, bbox=dict(facecolor='white', edgecolor='none', pad=1))
    for t, lab in [(1000, '1.000 (bonus Rp300rb)'), (2000, '2.000 (+Rp200rb)')]:
        ax.axvline(t, color=MERAH if t == 1000 else KUNING, ls='--', lw=1.2)
        ax.text(t, len(rows) - 0.25, lab, ha='center', va='bottom', fontsize=8, color=MERAH if t == 1000 else KUNING, bbox=dict(facecolor='white', edgecolor='none', pad=1))
    ax.set_yticks(y, [r['rider'] for r in rows], fontsize=9)
    ax.set_xlim(0, 2150); ax.grid(axis='y', visible=False); ax.set_ylim(-0.6, len(rows) + 0.2)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f}'.replace(',', '.')))
    ax.set_xlabel('cup bulan ini (hijau tua = sudah, hijau muda = proyeksi akhir bulan)', fontsize=8)
    save(fig, path)

# ---------- Grafik khusus laporan tim (cup saja, tanpa nominal) ----------
def cup_harian(hari, now, prev, path, w=5.0, h=2.25):
    fig, ax = plt.subplots(figsize=(w, h)); x = np.arange(len(hari))
    ax.bar(x - 0.2, prev, width=0.38, color=HIJAU3, edgecolor=HIJAU2, label='Pekan lalu')
    ax.bar(x + 0.2, now, width=0.38, color=HIJAU, label='Pekan ini')
    for i, v in enumerate(now): ax.text(i + 0.2, v, f'{v:.0f}', ha='center', va='bottom', fontsize=8, fontweight='semibold')
    for i, v in enumerate(prev): ax.text(i - 0.2, v, f'{v:.0f}', ha='center', va='bottom', fontsize=7, color='#6B7280')
    ax.set_xticks(x, hari, fontsize=7.5); ax.set_ylim(0, max(now + prev + [1]) * 1.32); ax.legend(loc='upper left', ncol=2, fontsize=8)
    save(fig, path)

def cup_pekan(W, v, path, w=5.0, h=2.7):
    fig, ax = plt.subplots(figsize=(w, h)); x = np.arange(len(W))
    ax.bar(x, v, width=0.62, color=[HIJAU2] * (len(W) - 1) + [HIJAU])
    for i, y in enumerate(v): ax.text(i, y, f'{y:,.0f}'.replace(',', '.'), ha='center', va='bottom', fontsize=8.5, fontweight='semibold')
    ax.set_xticks(x, [k['label2'].split('–')[0] for k in W], fontsize=8); ax.set_xlabel('awal pekan (Sabtu)', fontsize=8); ax.set_ylabel('cup / pekan', fontsize=8); ax.set_ylim(0, max(v + [1]) * 1.15)
    save(fig, path)

def rider_harian(names, hari, now, prev, path, w=11.0, h=6.1):
    kol = 2 if len(names) <= 4 else 3; brs = max(1, -(-len(names) // kol))
    fig, axs = plt.subplots(brs, kol, figsize=(w, h), squeeze=False); x = np.arange(len(hari))
    mx = max([v for n in names for v in now[n] + prev[n]] + [1]) * 1.18
    for i, ax in enumerate(axs.flat):
        if i >= len(names): ax.axis('off'); continue
        n = names[i]
        ax.bar(x - 0.2, prev[n], width=0.38, color=HIJAU3, edgecolor=HIJAU2); ax.bar(x + 0.2, now[n], width=0.38, color=HIJAU)
        for j, v in enumerate(now[n]):
            if v: ax.text(j + 0.2, v, f'{v:.0f}', ha='center', va='bottom', fontsize=9.5, fontweight='semibold')
        for j, v in enumerate(prev[n]):
            if v: ax.text(j - 0.2, v, f'{v:.0f}', ha='center', va='bottom', fontsize=8.5, color='#6B7280')
        ax.set_xticks(x, hari, fontsize=10); ax.set_ylim(0, mx)
        ax.set_title(f'{n}: {sum(now[n]):.0f} cup' + (f' (pekan lalu {sum(prev[n]):.0f})' if sum(prev[n]) else ''), loc='left', fontsize=11.5, fontweight='semibold', color=HIJAU_TUA)
    fig.tight_layout(h_pad=1.6, w_pad=2); save(fig, path)

def cup_target(rows, path, w=9.0):
    fig, ax = plt.subplots(figsize=(w, 0.9 + 0.55 * max(1, len(rows)))); y = np.arange(len(rows))[::-1]
    for i, (n, v) in enumerate(rows):
        ax.barh(y[i], max(1000, v), color='#EEF0EA', height=0.55); ax.barh(y[i], v, color=HIJAU, height=0.55)
        ax.text(max(1000, v) + 12, y[i], f'{v / 10:.0f}%', va='center', fontsize=10, fontweight='semibold')
    ax.axvline(1000, color=MERAH, ls='--', lw=1.2); ax.set_yticks(y, [r[0] for r in rows], fontsize=10); ax.grid(axis='y', visible=False)
    ax.set_xlim(0, max([1000] + [r[1] for r in rows]) * 1.08); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:,.0f}'.replace(',', '.'))); ax.set_xlabel('cup bulan ini', fontsize=9)
    save(fig, path)
