"""12-05 配重件 led_cw + 垫高块 cw_riser 预览 (读 FAST 出的 STL + led_cw{TAG}_参数.json, 几秒):
左 = 俯视 (+x 侧画 M3×80 头 Φ5.5, −x 侧画 M3×30 头 Φ8, 各挂螺母), 右上 = 正视 x-z (riser 叠层 + M3×16 + 法兰螺母), 右下 = 侧视 y-z (沉孔 + 两种螺丝)
    cd v1.2/scripts && FAST=led_cw,cw_riser,led_top_bar,post_holder TAG=_配重riser <python> top_stack_v1_2.py && TAG=_配重riser <python> cw_arms_preview_v1_2.py
"""
import os, struct, json, math, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import PolyCollection
from pathlib import Path
f = '/mnt/c/Windows/Fonts/simhei.ttf'; font_manager.fontManager.addfont(f); plt.rcParams['font.family'] = font_manager.FontProperties(fname=f).get_name(); plt.rcParams['axes.unicode_minus'] = False
TAG = os.environ.get('TAG', '_配重riser')
D = Path(__file__).resolve().parent.parent / '顶部连接'; Z = D / '零件'
J = json.load(open(Z / f'led_cw{TAG}_参数.json', encoding='utf-8')); P = J['P']; ecc, z1, zc, zp, y0 = J['ecc'], J['z1'], J['zc'], J['zp'], J['CW_Y0']
yb = y0 + P['cw_cb_h']; zh = zp + P['cw_h'] / 2; nt, af = P['cw_nut_t'], P['cw_nut_af']; ac = af / math.sqrt(3); RG = P['cw_glass_r']

def tri(fn, flip=False, zbase=0.0, zmax=None):    # 回到装配坐标: 不翻 → z + zbase; 翻 (y,z 取反) → y=-y, z = zmax - z
    b = open(Z / fn, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3).astype(float)
    if flip: a[:, :, 1] *= -1; a[:, :, 2] = zmax - a[:, :, 2]
    else: a[:, :, 2] += zbase
    return a
parts = [('led_top_bar', tri(f'led_top_bar{TAG}_print.stl', True, zmax=zc), '#6AA84F', .55), ('post_holder', tri(f'post_holder{TAG}_print.stl', zbase=zc), '#3D85C6', .55)]
rs = tri(f'cw_riser{TAG}_print.stl', zbase=zc); rs2 = rs.copy(); rs2[:, :, 0] *= -1
parts += [('cw_riser', rs, '#E06666', .9), ('cw_riser', rs2, '#E06666', .9), ('led_cw', tri(f'led_cw{TAG}_print.stl', zbase=zp), '#A4C2F4', .8)]
def proj(ax, i, j, only=None):
    for n, a, c, al in parts:
        if only and n not in only: continue
        ax.add_collection(PolyCollection(a[:, :, [i, j]], color=c, alpha=al, lw=0))
R = lambda ax, x0, y0_, w, h, c, **k: ax.add_patch(plt.Rectangle((x0, y0_), w, h, color=c, **k))
SC = [(P['cw_scr'], P['cw_head_d'], '#444', 1), (P['cw_scr2'], P['cw_head2_d'], '#7F6000', -1)]   # (长, 头径, 色, 画在哪侧)

fig = plt.figure(figsize=(19, 10)); gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1])
ax = fig.add_subplot(gs[:, 0])                     # ---- 俯视
ax.add_patch(plt.Circle((0, 0), RG, fill=False, ls='--', color='#888')); ax.add_patch(plt.Circle((0, 0), RG - 5, fill=False, ls=':', color='r', lw=.8))
ax.text(-RG + 2, 50, f'玻璃管内壁 r{RG:g}', color='#888'); ax.text(-RG + 8, 42, f'r{RG - 5:g} (留 5 间隙)', color='r', fontsize=9)
proj(ax, 0, 1)
for L_, hd, col, side in SC:
    tip = yb + L_; nn = int((tip - P['cw_y']) // nt)
    for x in P['cw_x']:
        X = side * x; R(ax, X - 1.5, yb, 3, L_, col, zorder=5); R(ax, X - hd / 2, yb - P['cw_head_h'], hd, P['cw_head_h'], '#222', zorder=6)
        for i in range(nn): R(ax, X - ac, tip - nt * (i + 1), 2 * ac, nt - .1, '#C9A227', ec='k', lw=.3, zorder=6)
        r = math.hypot(x + ac, tip); g = RG - r
        ax.text(X, tip + 1.5, f'间隙 {g:.1f}' + (' ×不够' if g < 5 else ''), ha='center', fontsize=8, color='r' if g < 5 else 'k', zorder=7)
ax.text(30, -26, f'+x 侧: M3×{P["cw_scr"]:g} 头Φ{P["cw_head_d"]:g}\n(螺母挂满, 示最坏)', color='#444', fontsize=9)
ax.text(-75, -26, f'-x 侧: M3×{P["cw_scr2"]:g} 头Φ{P["cw_head2_d"]:g}\n挂 {int((yb + P["cw_scr2"] - P["cw_y"]) // nt)} 颗螺母', color='#7F6000', fontsize=9)
for x in (P['cw_rs_x'] + [-v for v in P['cw_rs_x']]): ax.plot(x, ecc, 'kx', ms=5, zorder=8)
ax.annotate('cw_riser ×2 (红)', (P['cw_rs_x'][1], ecc), (60, -20), arrowprops=dict(arrowstyle='->'), fontsize=9)
ax.plot(0, 0, 'k+', ms=14); ax.axhline(ecc, color='r', lw=.5, ls=':')
ax.set_xlim(-95, 95); ax.set_ylim(-32, 92); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(f'俯视: 臂 x=±{"/±".join(f"{v:g}" for v in P["cw_x"])}, 臂端 y={P["cw_y"]:g}; fx={P["fx"]:g}'); ax.set_xlabel('x'); ax.set_ylabel('y')

ax = fig.add_subplot(gs[0, 1])                     # ---- 正视 x-z (只画 +x 半边放大)
proj(ax, 0, 2)
for x in P['cw_rs_x'] + [P['fx']]:
    zt = zp + P['cw_t']; L_ = P['cw_rs_l'] if x in P['cw_rs_x'] else P['fix_l']
    R(ax, x - 1.5, zt - L_, 3, L_, '#555', zorder=5); R(ax, x - P['head_d'] / 2, zt, P['head_d'], P['head_h'], '#222', zorder=6)
    R(ax, x - P['fn_af'] / 2, z1, P['fn_af'], P['fn_h'] - 1, '#E69138', zorder=6); R(ax, x - P['fn_fl'] / 2, z1 + P['fn_h'] - 1, P['fn_fl'], 1, '#E69138', zorder=6)
ax.axhline(z1, color='#145A32', lw=1); ax.text(1, z1 - 1.6, f'屏顶 Z{z1:.2f}', fontsize=8, color='#145A32')
for zz, t in ((zc, '绿顶'), (zp, '蓝/riser 顶'), (zp + P['cw_h'], '臂顶')): ax.axhline(zz, color='#999', lw=.5, ls=':'); ax.text(76, zz + .2, f'{t} {zz:.2f}', fontsize=8)
ax.text(P['cw_rs_x'][0] - 6, zp + P['cw_t'] + 2.5, f'riser 2×M3×{P["cw_rs_l"]:g} 间距 {P["cw_rs_x"][1] - P["cw_rs_x"][0]:g}\n拧绿件底法兰螺母', fontsize=8)
ax.set_xlim(0, 90); ax.set_ylim(z1 - 3, zp + P['cw_h'] + 6); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title('正视 x-z (+x 半边): 绿件 / 蓝件 / riser(红) / 配重件'); ax.set_xlabel('x'); ax.set_ylabel('z')

ax = fig.add_subplot(gs[1, 1])                     # ---- 侧视 y-z: 一根臂, 两种螺丝上下错开示意
proj(ax, 1, 2, only=('led_cw', 'post_holder', 'led_top_bar'))
ax.add_patch(plt.Rectangle((y0, zh - P['cw_cb_d'] / 2), P['cw_cb_h'], P['cw_cb_d'], fill=False, ec='r', lw=1, ls='--', zorder=7))
for k, (L_, hd, col, _) in enumerate(SC):
    tip = yb + L_; nn = int((tip - P['cw_y']) // nt)
    R(ax, yb, zh - 1.5, L_, 3, col, alpha=.6 if k == 0 else .9, zorder=5 + k); R(ax, yb - P['cw_head_h'], zh - hd / 2, P['cw_head_h'], hd, col, alpha=.6 if k == 0 else .9, zorder=5 + k)
    for i in range(nn): R(ax, tip - nt * (i + 1), zh - af / 2, nt - .1, af, '#C9A227', ec='k', lw=.3, alpha=.5 if k == 0 else 1, zorder=5 + k)
    ax.text(tip + 1, zh + (3.5 if k else -4.5), f'M3×{L_:g} 头Φ{hd:g}: 伸出 {tip - P["cw_y"]:.2f} → {nn} 颗螺母', fontsize=8, color=col)
ax.text(y0 - 1, zh + 6.5, f'沉孔 Φ{P["cw_cb_d"]:g} 深 {P["cw_cb_h"]:g}\n头支承面 y{yb:.2f}', fontsize=8, color='r')
ax.axvline(P['cw_y'], color='#999', lw=.5, ls=':'); ax.text(P['cw_y'] + .5, zp - 4, f'臂端 y{P["cw_y"]:g}', fontsize=8)
ax.set_xlim(-14, 80); ax.set_ylim(z1 - 3, zp + P['cw_h'] + 8); ax.set_aspect('equal'); ax.grid(alpha=.3)
ax.set_title(f'侧视 y-z: 臂根凸台 {P["cw_bw"]:g}×{P["cw_bw"]:g} 长 {P["cw_bl"]:g}, 横孔中心 Z{zh:.2f} (水滴); 浅 = M3×{P["cw_scr"]:g}, 深 = M3×{P["cw_scr2"]:g}'); ax.set_xlabel('y'); ax.set_ylabel('z')
fig.tight_layout(); out = D / f'配重件_riser_沉孔_预览_1205{TAG}.png'; fig.savefig(out, dpi=105); print(out)
