"""12-05 配重臂 led_cw 方案俯视对比图 (读 STL, 几秒): 左 = 现梳齿, 右 = 配重臂"""
import struct, json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import PolyCollection
from pathlib import Path
f = '/mnt/c/Windows/Fonts/simhei.ttf'; font_manager.fontManager.addfont(f); plt.rcParams['font.family'] = font_manager.FontProperties(fname=f).get_name(); plt.rcParams['axes.unicode_minus'] = False
D = Path(__file__).resolve().parent.parent / '顶部连接'; Z = D / '零件'
P = json.load(open(D / '参数.json', encoding='utf-8')); ecc = P['IF']['ecc']
def tri(fn, flipy=False):
    b = open(Z / fn, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3)[:, :, :2].copy()
    if flipy: a[:, :, 1] *= -1
    return a
fig, axs = plt.subplots(1, 2, figsize=(16, 6.2))
for ax, (title, part) in zip(axs, (('现在: 配平梳齿 led_comb (两侧对称)', 'led_comb_print.stl'), ('方案: 配重臂 led_cw (只伸 +y, 偏心反方向)', 'led_cw_配重臂方案_print.stl'))):
    ax.add_patch(plt.Circle((0, 0), 88.5, fill=False, ls='--', color='#888')); ax.text(-92, 45, '玻璃管内 r88.5', color='#888')
    for y0, y1, c in ((ecc + 2.5, ecc + 4.1, '#145A32'), (ecc - 4.1, ecc - 2.5, '#0E3B22')): ax.add_patch(plt.Rectangle((-83, y0), 166, y1 - y0, color=c))
    ax.add_collection(PolyCollection(tri('led_top_bar_print.stl', True), color='#6AA84F', alpha=.6, lw=0))
    ax.add_collection(PolyCollection(tri('post_holder_print.stl'), color='#3D85C6', alpha=.6, lw=0))
    ax.add_collection(PolyCollection(tri(part), color='#A4C2F4', alpha=.85, lw=0))
    if 'led_cw' in part:                         # 横向配重螺丝 M3×50 (头在 −y) + 端头螺母 4 颗示意
        y0 = ecc - 4
        for x in (12, 28.5, 45):
            for sx in (1, -1):
                X = sx * x; ax.add_patch(plt.Rectangle((X - 1.5, y0), 3, 80, color='#555', zorder=5)); ax.add_patch(plt.Rectangle((X - 2.75, y0 - 3), 5.5, 3, color='#333', zorder=5))
                for i in range(4): ax.add_patch(plt.Rectangle((X - 3.2, 25 + 2.4 * i), 6.4, 2.3, color='#C9A227', ec='k', lw=.4, zorder=6))
        ax.text(50, 30, 'M3×80 横穿, 螺母装端头\n(示意 4 颗, 可挪/增减)', fontsize=9, color='#7a5c00')
    ax.plot(0, 0, 'k+', ms=14); ax.axhline(ecc, color='r', lw=.6, ls=':'); ax.text(-86, ecc - 3, f'灯板中面 y={ecc}', color='r', fontsize=9)
    ax.annotate('', (-65, 40), (-65, 8), arrowprops=dict(arrowstyle='->', color='r', lw=2)); ax.text(-63, 34, '配重方向 +y (偏心反向)', color='r')
    ax.set_xlim(-95, 95); ax.set_ylim(-35, 92); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(title); ax.set_xlabel('x mm'); ax.set_ylabel('y mm')
fig.text(0.5, 0.02, '臂 x=±12/±28.5/±45, 宽 7 高 7, 臂端 y=+25; 每臂一根 M3×80 (头 Φ5.5×3) 沿 +y 横穿 (水滴孔, 头贴脊梁背面 y=-8.7), 螺纹伸出 46, 端头装螺母配重; 脊梁 8 宽 4 厚坐蓝件顶, ±21 两颗 M3×16 锁', fontsize=10, ha='center')
fig.tight_layout(); out = D / '配重臂方案_俯视对比_1205.png'; fig.savefig(out, dpi=110); print(out)
