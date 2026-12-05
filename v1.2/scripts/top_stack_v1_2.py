"""V1.2 顶部连接 第二版 (11-25 19:34 用户三张图; 11-27 顶部改亚克力 8: 堵头/旋母/695 → 亚克力 Ø200×8 中心孔 + MR105 + 顶盖 top_cap, 均读主模型): 绿 = 5 厚长条 led_top_bar / 蓝 = 衔接件 post_holder / 紫 = M3 螺柱 Φ5×60 (阳 6) / 695ZZ / 顶螺丝。
设计区: 接口只读主模型 (build_v1_2 / led_support_v1_2), 不改主模型。前一版 (Φ8 压轴 + 688) = top_joint_v1_2.py (TJ=base 出基线)。
锁法: 绿件 ← 3 根 M3×20 (左/右头在板顶, 中间头沉进板顶) 各穿两颗铜螺母 (两屏交错); 蓝件 ← 2 根 M3 从上往下, 法兰螺母从绿件底沉孔塞 (法兰朝上);
      螺柱阳牙穿蓝件 2 厚隔板, 拧蓝件底沉孔里的法兰螺母, 外套 Φ5.2 扶正; 顶端 695ZZ 从堵头上口放入, 顶螺丝压螺柱端面。
    cd v1.2/scripts && ../../.venv/bin/python top_stack_v1_2.py      # 全跑 ~3.5 分钟
    FAST=post_holder SET=sleeve=2 TAG=_套2mm ../../.venv/bin/python top_stack_v1_2.py   # 只出一件 ~10 s (见 v1.2/README_快速改件.md)
"""
import io, contextlib, math, json, time, struct, os, sys
import numpy as np
# 12-04 快速模式 (用户「改东西太慢」): FAST=post_holder[,led_top_bar,led_comb,post,mr105] 只出这几件的 STEP+STL, ~10 s;
#   SET="sleeve=2,web=2.5" 临时改 P 参数 (不改文件), TAG=_套2mm 输出文件名后缀 (另存一版不覆盖)。不做全套干涉/3MF/图。详见 v1.2/README_快速改件.md
FAST = [k for k in os.environ.get('FAST', '').split(',') if k]
import fast_geo_v1_2 as FG
IF_CACHE = FG.V12 / '顶部连接' / '接口缓存.json'
B_NAMES = ['GD_Z0', 'GD_Z1', 'GD_ID', 'GD_T', 'AC_BORE', 'AC_SHOULDER', 'MR_Z0', 'MR_Z1', 'AC_POST_TOP']
L_NAMES = ['Z0', 'Z1', 'ECC', 'GAP_HALF', 'SO_X', 'SO_AF', 'SO_L', 'SO_WIN_Z', 'SO_WIN_MID_Z']
if FAST:
    _C = FG.load_cache(IF_CACHE); B, L = _C['B'], _C['L']
else:
    with contextlib.redirect_stdout(io.StringIO()):
        import build_v1_2 as B
        import led_support_v1_2 as L
    FG.save_cache(IF_CACHE, {'B': (B, B_NAMES), 'L': (L, L_NAMES)})
from mf3_v1_2 import mesh, write3mf
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakePolygon
from OCP.BRepLib import BRepLib
from OCP.Geom import Geom_CylindricalSurface
from OCP.Geom2d import Geom2d_Line
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax3, gp_Pnt2d, gp_Dir2d, gp_Trsf
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
cyl, gbox, cut, fuse, clean, xf, rotz, vol, revol = B.cyl, B.gbox, B.cut, B.fuse, B.clean, B.xf, B.rotz, B.vol, B.revol
OUT = B.V12 / '顶部连接'; (OUT / '零件').mkdir(parents=True, exist_ok=True)
IF = dict(z_led=L.Z1, ecc=L.ECC, gap=2 * L.GAP_HALF, z_glass0=B.GD_Z0, z_glass1=B.GD_Z1, hole_d=B.GD_ID, glass_t=B.GD_T, ac_bore=B.AC_BORE, ac_sh=B.AC_SHOULDER, mr0=B.MR_Z0, mr1=B.MR_Z1, post_top=B.AC_POST_TOP)   # 11-27 亚克力 (GT_ACR=1)
DY = (2 * L.GAP_HALF - IF['gap']) / 2            # 11-28 用户「顶部连接按5走」: 间隙跟主模型 (5.0, 铜柱), DY = 0; 原本设计区 4.6
P = dict(bar_t=5.0, bar_hx=83.0, bar_hy=4.5, rib_t=None, rib_h=0.0, rib_hx=81.5, hole=3.4, slot=0.3, nut_x=L.SO_X, nut_af=L.SO_AF, nut_l=L.SO_L,
         scr_l=20.0, head_d=7.0, head_h=1.5, cb_d=7.0, cb_h=2.0,                                # 长条 3 根 M3×20 超薄头; 中间沉孔 Φ7×2
         fx=8.5, pad_w=12.0, disc_d=12.0, fn_d=8.0, fn_h=3.7, fn_fl=7.6, fn_af=5.5,            # 蓝件锁点 ±8.5 (12-05 用户「尽量小」: 21→8.5, 绿件中心沉头Φ7 与法兰螺母沉孔Φ8 Z 重叠 0.7 段壁厚 1.0 卡死) / 圆端条宽 / 中央圆 / 法兰螺母沉孔
         pl_t=6.0, web=2.0, post_fn_h=4.07, bore=5.2, boss_d=12.0, sleeve=0.0, hfn_d=9.0, sleeve_d=8.0,                   # 蓝件: 底板 / 隔板 / 螺柱螺母沉孔深 / 外套内径 / 外径 / 套长
         post_d=5.0, post_l=None, post_m=6.0, over=0.5, brg=(5.0, 10.0, 3.0), top_scr=8.0,       # 螺柱 (长度由 Z 算) / 伸出轴承 / MR105ZZ / 顶螺丝 M3×8
         cw_t=4.0, cw_h=10.0, cw_w=7.0, cw_spine=8.0, cw_x=[27.0, 36.0, 45.0], cw_y=10.0, cw_scr=80.0, cw_head_d=5.5, cw_head_h=3.0, cw_post=8.0,   # 12-05 配重臂 led_cw: 只往 +y 伸细臂; 用户「黑箭头是锁螺丝方向, 端头装螺母」⇒ 每臂一根横向 M3 (y 向, 头在脊梁 −y 面), 臂高 cw_h 中心横孔, 螺纹伸出臂端挂螺母
         cw_scr2=30.0, cw_head2_d=8.0, cw_cb_d=8.0, cw_cb_h=3.0, cw_bw=10.0, cw_bl=6.0, cw_glass_r=88.5, cw_nut_t=2.4, cw_nut_af=5.5,   # 12-05 用户: 两种 M3 都要能用 (M3×80 头 Φ5.5 / M3×30 头 Φ8) ⇒ 臂根沉孔 Φ8 深 3 (脊梁背面 −y 起), 根部凸台 10×10 长 6 包沉孔 (壁 1); 臂高 7→10, 横孔中心 zp+5; 臂端 25→19 (M3×30 挂 2 颗螺母); 内臂 ±12→±18 避 fx=8.5 的 M3×16 头 (Φ7 占 5..12)
         cw_rs_x=[20.0, 67.0],   # 12-05 晚 用户「cw 两端锁螺丝」: 竖锁 57/67 → 内端 20 + 外端 67; 横孔 18/31.5/45 → 27/36/45
         cw_rs_w=9.0, cw_rs_l=12.0, cw_merge=1, cw_skirt_x0=15.5, cw_split=1, cw_fuse=0, cw_fz_hc=4.5, cw_fz_top=10.0, cw_fz_cb=3.0, cw_fz_x=[54.0, 63.0], cw_fz_cb2=3.8,   # 12-05 晚 用户「另一边也加, 深度 3.8, 别的一样」⇒ +y 面也 Φ8 水滴沉孔深 3.8 (中间剩 2.2)
         # 12-05 晚 用户「这两边是不是还能加 2 组」⇒ 合体版无竖锁, 外端加横孔 54/63 (间距 9 同前; 只能 M3×30)
         # 12-05 晚 用户 (合体版)「孔距下边缘 4.5, 整体低一点, 沉孔 Φ8 深 3」⇒ 横孔中心 z1+4.5, 块顶 z1+10 (原 11; Φ8 沉孔顶壁 1.5 底壁 0.5), 沉孔从 −y 面深 3
          # 12-05 晚 用户「cw 和 bar 长在一起可以吗, 各出一个版本」: cw_fuse=1 ⇒ 配重件并进绿件 (无竖锁螺丝/法兰螺母), 绿件正放打印 (中肋朝下, 两侧 2 悬空 2 mm); 出图用 TAG=_合体
          # 12-05 晚 用户「配重件高度和 post_holder 一样, 左右两边独立锁到 bar 上; 宽度≈屏厚 4.6+两屏」⇒ cw_split=1: 左右两件 (同一件 ×2), 坐绿件顶 zc→zp, y 宽 = 绿件 9, 横孔中心 zc+3, 无沉孔 (6 高放不下 Φ8), 各 2 颗 M3×12 竖锁; 蓝件 ±fx 螺丝头落蓝件顶 → M3×12   # 12-05 合件: cw_merge=1 垫块并入配重件 (裙边从 |x|=15.5 起, 离蓝件端 1.0)
           # 12-05 用户「配重件用两个类似 post_holder 的件固定在 bar 上, 在两端」⇒ cw_riser ×2 (左右对称): 坐绿件顶 zc→zp, 每个 2 颗 M3×16 (间距 10 = 两 Φ8 螺母沉孔间留壁 2), 穿脊梁+riser+绿件拧绿件底法兰螺母
         fix_l=12.0, comb_t=4.0, comb_hole=17.2, comb_ring=25.0, comb_beam_y=4.0, comb_teeth=[16.0, 26.0, 36.0, 46.0], tooth_w=6.0, tooth_y=15.0, slots_y=[6.5, 12.0],
         )
P['rib_t'] = IF['gap']   # 12-05 晚 用户「这个凸台取消吧, 就是卡屏幕的那个」⇒ rib_h 3→0 (绿件底面平; 合体版可底面朝下平放打印)
# 长条底中肋 = 两屏间隙 (11-28 4.6 → 5)
for _kv in [x for x in os.environ.get('SET', '').split(',') if x]:      # 12-04 临时改参数: SET="sleeve=2"
    _k, _v = _kv.split('='); assert _k.strip() in P, f'P 里没有 {_k}'; P[_k.strip()] = float(_v); print('SET', _k.strip(), '=', P[_k.strip()])
TAG = os.environ.get('TAG', '')
# 11-27 亚克力方案: 删堵头/旋母/螺纹参数 (fl_*/body_d/seat_d/lip_d/th_*/nut_*), 旧版见 git b66ff23
WIN = dict(top=(L.Z0 + 166 + 27.97375, L.Z0 + 166 + 37.97375), mid=L.SO_WIN_MID_Z, bot=L.SO_WIN_Z)
# 11-26 用户「轴承位置太深了，我放不进去」: 695 顶面 = 堵头顶面 (原低 6.07) ⇒ 螺柱整体抬 6.07, 蓝件底螺母沉孔由 4 加深 (螺母仍贴隔板)
z1, ecc = IF['z_led'], IF['ecc']; g0, g1 = IF['z_glass0'], IF['z_glass1']; zc = z1 + P['bar_t']; zp = zc + P['pl_t']
# 11-27 亚克力: 蓝件不动 (螺柱肩 = 绿顶 + 沉孔 10.07 + 隔板 2; 11-30 沉孔 → 9.07 ⇒ 肩降 1, 螺柱 44 → 标准 45; 同日用户「用 50」: 沉孔 4.07 (法兰螺母 3.7), 外套 10 → 15 保持外套顶不变), 螺柱顶 = 主模型 AC_POST_TOP (伸出 MR105 0.5) ⇒ 螺柱长度跟着算
bz0, bz1, pt = IF['mr0'], IF['mr1'], IF['post_top']; zs = zc + P['post_fn_h'] + P['web']; P['post_l'] = round(pt - zs, 2); zb = zs + P['sleeve']; zt = zp + P['comb_t']
NUTS = []
for row, (w0, w1) in WIN.items():
    for bd, sy in (('A', 1), ('B', -1)):
        for col, sx in (('-x', -1), ('0', 0), ('+x', 1)):
            if col == '0' and row == 'mid': continue
            low = ((sx < 0) == (bd == 'A')) if sx else bd == 'A'
            NUTS.append((bd, row, col, sx * P['nut_x'], ecc, w0 if low else w0 + P['nut_l']))
SX = [-P['nut_x'], 0.0, P['nut_x']]

def slot_x(x, y, d, h, a, b): return fuse(gbox(x - h, y - d / 2, a, x + h, y + d / 2, b), cyl(x - h, y, d, a, b), cyl(x + h, y, d, a, b))
def hexp(x, y, af, a, b):
    s = cyl(x, y, af * 1.3, a, b)
    for k in range(3): s = BRepAlgoAPI_Common(s, xf(xf(gbox(-af / 2, -af, a, af / 2, af, b), rotz(60 * k)), L.tr(x, y, 0))).Shape()
    return s
def fnut(x, y, z_top): return cut(fuse(cyl(x, y, P['fn_fl'], z_top - 1.0, z_top), hexp(x, y, P['fn_af'], z_top - P['fn_h'], z_top - 0.99)), cyl(x, y, 2.9, z_top - 9, z_top + 1))      # 法兰朝上
def pad(a, b):                                   # 绿件加宽区 = 蓝件底板外形: 圆端条 (中面) + 中央圆 (转轴)
    w = P['pad_w']; return fuse(gbox(-P['fx'], ecc - w / 2, a, P['fx'], ecc + w / 2, b), cyl(-P['fx'], ecc, w, a, b), cyl(P['fx'], ecc, w, a, b), cyl(0, 0, P['disc_d'], a, b))
def led_top_bar():
    s = fuse(xf(gbox(-P['bar_hx'], -P['bar_hy'], z1, P['bar_hx'], P['bar_hy'], zc), L.tr(0, ecc, 0)), *([xf(gbox(-P['rib_hx'], -P['rib_t'] / 2, z1 - P['rib_h'], P['rib_hx'], P['rib_t'] / 2, z1 + 0.01), L.tr(0, ecc, 0))] if P['rib_h'] > 0 else []), pad(z1, zc))
    for x in SX: s = cut(s, slot_x(x, ecc, P['hole'], P['slot'], z1 - 9, zc + 1) if x else cyl(x, ecc, P['hole'], z1 - 9, zc + 1))
    s = cut(s, cyl(0, ecc, P['cb_d'], zc - P['cb_h'], zc + 1))
    for sx in (1, -1): s = cut(s, cyl(sx * P['fx'], ecc, P['hole'], z1 - 9, zc + 1), cyl(sx * P['fx'], ecc, P['fn_d'], z1 - 9, z1 + P['fn_h']))
    for x in CW_RS_X: s = cut(s, cyl(x, ecc, P['hole'], z1 - 9, zc + 1), cyl(x, ecc, P['fn_d'], z1 - 9, z1 + P['fn_h']))   # 12-05 配重件 riser 锁孔 (同 ±fx: 底面法兰螺母沉孔)
    return clean(s)
CW_RS_X = [] if P['cw_fuse'] else [sx * x for sx in (1, -1) for x in P['cw_rs_x']]
def cw_riser(sx=1):                              # 12-05 配重件垫高块 (同一件 ×2): 圆端条 宽 cw_rs_w, 坐绿件顶 zc→zp (= 蓝件同高), 两颗 M3
    a, b = sorted(sx * x for x in P['cw_rs_x']); r = P['cw_rs_w'] / 2
    s = fuse(gbox(a, ecc - r, zc, b, ecc + r, zp), cyl(a, ecc, 2 * r, zc, zp), cyl(b, ecc, 2 * r, zc, zp))
    return clean(cut(s, *[cyl(sx * x, ecc, P['hole'], zc - 1, zp + 1) for x in P['cw_rs_x']]))
def post_holder():
    s = fuse(pad(zc, zp), cyl(0, 0, P['sleeve_d'], min(zs, zp) - 0.01, zb), *([cyl(0, 0, P['boss_d'], zp - 0.01, zs)] if zs > zp + 0.5 else []))   # 11-30 螺柱 50: 肩 253.58 ≈ 板顶, Φ12 下段消失   # 11-30 用户: 上段外套 Φ17→Φ8 (壁 1.4); 下段 Φ17→Φ12 包螺母沉孔 Φ11→Φ9 (壁 1.5)
    s = cut(s, cyl(0, 0, P['bore'], zs, zb + 1), cyl(0, 0, P['hole'], zc - 1, zs + 1), cyl(0, 0, P['hfn_d'], zc - 1, zc + P['post_fn_h']))   # 11-26 用户: 沉孔 Φ8→Φ11 (套筒能进), 外套 Φ14→Φ17 保壁厚 3
    for sx in (1, -1): s = cut(s, cyl(sx * P['fx'], ecc, P['hole'], zc - 1, zp + 1))
    return clean(s)
def comb():
    xm = P['comb_teeth'][-1] + P['tooth_w'] / 2; w, ty = P['tooth_w'] / 2, P['tooth_y']; s = gbox(-xm, -P['comb_beam_y'], zp, xm, P['comb_beam_y'], zt)
    for sx in (1, -1):
        for t in P['comb_teeth']: s = fuse(s, gbox(sx * t - w, -ty, zp, sx * t + w, ty, zt))
    s = cut(fuse(cyl(0, 0, P['comb_ring'], zp, zt), xf(s, L.tr(0, ecc, 0))), cyl(0, 0, P['comb_hole'], zp - 1, zt + 1))
    for sx in (1, -1): s = cut(s, cyl(sx * P['fx'], ecc, P['hole'], zp - 1, zt + 1))
    return clean(cut(s, *[cyl(sx * t, ecc + sy * y, 3.4, zp - 1, zt + 1) for sx in (1, -1) for t in P['comb_teeth'] for y in P['slots_y'] for sy in (1, -1)]))
def ycyl(x, z, d, y0, y1):                       # y 向圆柱 (横孔 / 横螺丝)
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder; from OCP.gp import gp_Ax2
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y0, z), gp_Dir(0, 1, 0)), d / 2, y1 - y0).Shape()
def ytear(x, z, d, y0, y1, zmax=None):                      # 水滴横孔 (尖朝上, 平放打印免支撑); 12-05 修: 原菱形内接于圆 (没起作用) → 菱形半对角 r√2 只取切点以上的尖
    r = d / 2; from OCP.gp import gp_Ax1
    t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0)), math.radians(45)); dm = xf(gbox(-r, y0, -r, r, y1, r), t)
    cap = BRepAlgoAPI_Common(dm, gbox(-2 * r, y0 - 1, r / math.sqrt(2) - 0.01, 2 * r, y1 + 1, 2 * r)).Shape()
    if zmax is not None: cap = BRepAlgoAPI_Common(cap, gbox(-2 * r, y0 - 1, -2 * r, 2 * r, y1 + 1, zmax - z)).Shape()   # 12-05 晚 尖削平 (平顶短桥)
    return fuse(ycyl(x, z, d, y0, y1), xf(cap, L.tr(x, 0, z)))
CW_Y0 = None
def cw_arms():                                   # 12-05 用户「稀疏结构, 从上往下看不完全遮挡」: 脊梁沿 x 坐蓝件顶 (同梳齿 Z, ±fx 两颗 M3×16 锁) + 两端 riser 上各 2 颗 M3×16, 臂只伸 +y
    global CW_Y0
    t0, t1, th, w = zp, zp + P['cw_t'], zp + P['cw_h'], P['cw_w']; hs = P['cw_spine'] / 2; xe = max(P['cw_rs_x']); CW_Y0 = ecc - hs; zh = t0 + P['cw_h'] / 2
    s = fuse(gbox(-xe, ecc - hs, t0, xe, ecc + hs, t1), cyl(-xe, ecc, 2 * hs, t0, t1), cyl(xe, ecc, 2 * hs, t0, t1), cyl(0, 0, P['disc_d'], t0, t1))   # 12-05 脊梁延长到 riser 外端螺丝
    for sx in (1, -1):
        for x in P['cw_x']:
            X = sx * x; s = fuse(s, gbox(X - w / 2, CW_Y0, t0, X + w / 2, P['cw_y'], th))   # 臂 = 方条 宽 cw_w 高 cw_h, 从脊梁背面通到臂端
            bw = P['cw_bw'] / 2; s = fuse(s, gbox(X - bw, CW_Y0, zh - bw, X + bw, CW_Y0 + P['cw_bl'], zh + bw))   # 臂根凸台 cw_bw×cw_bw 长 cw_bl, 包 Φ8 沉孔
    s = cut(s, cyl(0, 0, P['cw_post'], t0 - 1, th + 1), *[cyl(sx * P['fx'], ecc, P['hole'], t0 - 1, t1 + 1) for sx in (1, -1)], *[cyl(x, ecc, P['hole'], t0 - 1, t1 + 1) for x in CW_RS_X])
    s = cut(s, *[ytear(sx * x, zh, P['hole'], CW_Y0 - 1, P['cw_y'] + 1) for sx in (1, -1) for x in P['cw_x']])
    s = cut(s, *[ycyl(sx * x, zh, P['cw_cb_d'], CW_Y0 - 1, CW_Y0 + P['cw_cb_h']) for sx in (1, -1) for x in P['cw_x']])   # 螺丝头沉孔 Φ8 深 3 (头支承面 y = CW_Y0 + 3)
    return clean(s)
bar, hold, comb_s = led_top_bar(), post_holder(), comb()
def cw_merged():                                 # 12-05 用户「这三个件能合并吗」→ 按推荐: 配重件 + 两端垫块合成一件 (绿件仍单独)
    # 垫块改成脊梁下的整段裙边 (|x| ≥ cw_skirt_x0 到端头, 宽 = 脊梁, zc→zp): 底面基本平, 直接平放打印; 中间只在蓝件上方留 31 跨的桥
    hs = P['cw_spine'] / 2; xe = max(P['cw_rs_x']); s = cw_arms()
    for sx in (1, -1):
        a, b = sorted((sx * P['cw_skirt_x0'], sx * xe))
        s = fuse(s, gbox(a, ecc - hs, zc, b, ecc + hs, zp + 0.01), cyl(sx * xe, ecc, 2 * hs, zc, zp + 0.01))
    for sx in (1, -1):                           # 臂下补实到绿件顶 (zc): 平放打印臂不悬空; 质量在 +y 侧, 帮配重
        for x in P['cw_x']: s = fuse(s, gbox(sx * x - P['cw_w'] / 2, ecc + hs - 0.01, zc, sx * x + P['cw_w'] / 2, P['cw_y'], zp + 0.01))
    return clean(cut(s, *[cyl(sx * x, ecc, P['hole'], zc - 1, zp + P['cw_h'] + 1) for sx in (1, -1) for x in P['cw_rs_x']]))
def cw_side(sx=1):                               # 12-05 晚 独立左右件: 条 x 从 cw_skirt_x0 到 cw_rs_x 外端 (圆端), y = 绿件宽, zc→zp; 横孔 (水滴, 平放打印) + 竖锁孔
    global CW_Y0
    hy = P['bar_hy']; xe = max(P['cw_rs_x']); a, b = sorted((sx * P['cw_skirt_x0'], sx * xe)); CW_Y0 = ecc - hy
    top = z1 + P['cw_fz_top'] if P['cw_fuse'] else zp
    s = fuse(gbox(a, ecc - hy, zc, b, ecc + hy, top), cyl(sx * xe, ecc, 2 * hy, zc, top))
    if not P['cw_fuse']: s = cw_holes(cut(s, *[cyl(sx * x, ecc, P['hole'], zc - 1, zp + 1) for x in P['cw_rs_x']]), sx)
    return clean(s)
def cw_holes(s, sx):                              # 横孔 (水滴) + −y 面沉孔; 合体版在并进绿件之后再切 (孔/沉孔伸进绿件本体)
    hy = P['bar_hy']; zh = CW_ZH
    s = cut(s, *[ytear(sx * x, zh, P['hole'], ecc - hy - 1, ecc + hy + 1) for x in P['cw_x']])
    if P['cw_cb_h'] > 0: s = cut(s, *[ytear(sx * x, zh, P['cw_cb_d'], ecc - hy - 1, ecc - hy + P['cw_cb_h'], z1 + P['cw_fz_top'] - 1.0) for x in P['cw_x']])
    if P['cw_cb_h'] > 0 and P['cw_fz_cb2'] > 0: s = cut(s, *[ytear(sx * x, zh, P['cw_cb_d'], ecc + hy - P['cw_fz_cb2'], ecc + hy + 1, z1 + P['cw_fz_top'] - 1.0) for x in P['cw_x']])   # +y 面沉孔   # 12-05 晚 用户「方便打印, 沉孔上边也…」⇒ 沉孔也水滴尖顶, 削平留顶壁 1
    return s
CW_ZH = z1 + P['cw_fz_hc'] if P['cw_fuse'] else zc + P['pl_t'] / 2   # 横孔中心 Z
if P['cw_fuse']: P['cw_x'] = P['cw_x'] + P['cw_fz_x']
if P['cw_split']:
    P['cw_cb_h'] = P['cw_fz_cb'] if P['cw_fuse'] else 0.0   # 分体件高 6, Φ8 沉孔放不下: 螺丝头直接贴件 −y 面; 合体版 Φ8 深 3
    cw_s1 = cw_side(1); cw_s = BRepAlgoAPI_Fuse(cw_s1, cw_side(-1)).Shape(); P['cw_y'] = ecc + P['bar_hy']; P['cw_h'] = P['pl_t']; P['cw_t'] = 0.0; zt = zp   # 横螺丝伸出件 +y 面; 竖锁/蓝件螺丝头落 zp
else: cw_s = cw_merged() if P['cw_merge'] else cw_arms(); cw_s1 = cw_s
if P['cw_fuse']: bar = clean(cw_holes(cw_holes(fuse(bar, cw_s), 1), -1))   # 合体版: 绿件 = 绿件 + 左右配重件
cw_rs1 = cw_riser(1); cw_rs = BRepAlgoAPI_Fuse(cw_rs1, cw_riser(-1)).Shape()   # 12-05 riser ×2 (cw_merge=0 时用)
CW_SCR = [(sx * x, CW_ZH if P['cw_split'] else (zp + P['cw_h'] / 2)) for sx in (1, -1) for x in P['cw_x']]   # 配重螺丝 (x, z): 头支承面 y=CW_Y0+cw_cb_h, 杆沿 +y
post = cut(fuse(cyl(0, 0, P['post_d'], zs, pt), cyl(0, 0, 3.0, zs - P['post_m'], zs + 0.01)), cyl(0, 0, 2.5, pt - 10, pt + 1))
brg = cut(cyl(0, 0, P['brg'][1], bz0, bz1), cyl(0, 0, P['brg'][0], bz0 - 1, bz1 + 1))
def scr(x, y, zh, l, hd=None): return fuse(cyl(x, y, hd or P['head_d'], zh, zh + P['head_h']), cyl(x, y, 3.0, zh - l, zh + 0.01))
SCR = [(f'M3×{P["scr_l"]:g} 长条 x{x:+.2f}', scr(x, ecc, zc - (0 if x else P['cb_h']), P['scr_l'])) for x in SX] + [(f'M3×{P["fix_l"]:g} 蓝件 x{sx * P["fx"]:+g}', scr(sx * P['fx'], ecc, zt, P['fix_l'], P['cw_head2_d'])) for sx in (1, -1)] + [(f'M3×{P["top_scr"]:g} 顶', scr(0, 0, pt, P['top_scr']))] + [(f'M3×{P["cw_rs_l"]:g} 配重件 riser x{x:+g}', scr(x, ecc, zp + P['cw_t'], P['cw_rs_l'], P['cw_head2_d'])) for x in CW_RS_X]
FN = [(f'法兰螺母 绿件底 x{sx * P["fx"]:+g}', fnut(sx * P['fx'], ecc, z1 + P['fn_h'])) for sx in (1, -1)] + [('法兰螺母 蓝件底', fnut(0, 0, zc + P['post_fn_h']))] + [(f'法兰螺母 绿件底 riser x{x:+g}', fnut(x, ecc, z1 + P['fn_h'])) for x in CW_RS_X]
def yscr(x, z, hd, hh, l, yb):                 # 横向配重螺丝: 头在 yb 以下 (−y), 杆 yb → yb + l
    return fuse(ycyl(x, z, hd, yb - hh, yb), ycyl(x, z, 3.0, yb - 0.01, yb + l))
if FAST:                                         # 12-04 快速模式: 只出指定件, 不做全套校核
    _PT = dict(led_top_bar=(bar, not P['cw_fuse']), post_holder=(hold, False), led_comb=(comb_s, False), led_cw=(cw_s1, False), cw_riser=(cw_rs1, False), post=(post, None), mr105=(brg, None))
    _bad = [k for k in FAST if k not in _PT]; assert not _bad, f'FAST 只认 {list(_PT)}, 收到 {_bad}'
    from mf3_v1_2 import mesh
    R2 = lambda v: round(v, 2)
    print('Z: 绿顶', R2(zc), '蓝板顶', R2(zp), '螺柱肩', R2(zs), '外套顶', R2(zb), '螺柱顶', R2(pt), '螺柱长', P['post_l'])
    loc = [('led_top_bar', bar), ('post_holder', hold), ('led_comb', comb_s), *([] if P['cw_fuse'] else [('led_cw', cw_s)]), *([] if P['cw_merge'] else [('cw_riser', cw_rs)]), ('post', post), ('mr105', brg)]
    _yb = CW_Y0 + P['cw_cb_h']; _cx = CW_SCR[:len(P['cw_x'])]   # 横螺丝只放 +x 一侧 (对称)
    FST = [(n, t) for n, t in SCR if '长条' in n or '蓝件' in n or 'riser' in n] + [(n, t) for n, t in FN if 'riser' in n or '绿件底' in n] + \
          [(f'横螺丝 M3×{P["cw_scr"]:g} 头Φ{P["cw_head_d"]:g} x{x:+g}', yscr(x, z, P['cw_head_d'], P['cw_head_h'], P['cw_scr'], _yb)) for x, z in _cx] + \
          [(f'横螺丝 M3×{P["cw_scr2"]:g} 头Φ{P["cw_head2_d"]:g} x{x:+g}', yscr(x, z, P['cw_head2_d'] - 0.02, P['cw_head_h'], P['cw_scr2'], _yb)) for x, z in _cx]   # Φ8 头在 Φ8 沉孔里零间隙, 查时缩 0.02
    for k in FAST:
        s, flip = _PT[k]; FG.write_step(s, OUT / '零件' / f'{k}{TAG}.step')
        if flip is not None:
            V, T = mesh(s, 0.02); V = V * np.array([1, -1, -1]) if flip else V.copy(); V[:, 2] -= V[:, 2].min()
            f = f'{k}{TAG}_print.stl'
            with open(OUT / '零件' / f, 'wb') as fh:
                fh.write(f.encode().ljust(80, b' ') + struct.pack('<I', len(T)))
                for t in T:
                    q = V[t]; n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / (np.linalg.norm(n) + 1e-12); fh.write(struct.pack('<12fH', *n, *q.ravel(), 0))
            print(f'  {k}: 体积 {R2(FG.vol(s))} mm³, 打印高 {R2(V[:, 2].max())} → 零件/{f}')
        if k == 'led_cw':                        # 配重螺丝 + 端头螺母估算 (钢 7.85); 12-05 两种螺丝, 头支承面 y = 脊梁背面 + 沉孔深
            yb = CW_Y0 + P['cw_cb_h']; ng = 0.36; nt = P['cw_nut_t']; ac = P['cw_nut_af'] / math.sqrt(3)   # 螺母对角半径
            (OUT / '零件' / f'led_cw{TAG}_参数.json').write_text(json.dumps(dict(P=P, z1=z1, zc=zc, zp=zp, ecc=ecc, CW_Y0=CW_Y0, TAG=TAG), ensure_ascii=False, indent=1), encoding='utf-8')   # 预览图 cw_arms_preview_v1_2.py 读
            print(f'  横螺丝: 脊梁背面 y{R2(CW_Y0)}, 沉孔 Φ{P["cw_cb_d"]:g} 深 {P["cw_cb_h"]:g} ⇒ 头支承面 y{R2(yb)}; 臂端 y{P["cw_y"]:g}; 横孔中心 Z{R2(zp + P["cw_h"] / 2)}; 臂根凸台 {P["cw_bw"]:g}×{P["cw_bw"]:g} 长 {P["cw_bl"]:g} (沉孔壁 {R2((P["cw_bw"] - P["cw_cb_d"]) / 2)})')
            for L_, hd, hh in ((P['cw_scr2'], P['cw_head2_d'], P['cw_head_h']), (P['cw_scr'], P['cw_head_d'], P['cw_head_h'])):
                tip = yb + L_; nl = tip - P['cw_y']; nn = max(0, int(nl // nt)); sg = (math.pi * 1.5 ** 2 * L_ + math.pi * (hd / 2) ** 2 * hh) * 7.85e-3; sy = yb + L_ / 2
                print(f'  M3×{L_:g} (头 Φ{hd:g}): 尖 y{R2(tip)}, 伸出臂端 {R2(nl)} ⇒ 可挂 {nn} 颗 M3 螺母 (厚 {nt:g}); 螺丝 {R2(sg)} g @y{R2(sy)}; 每臂满装 Uy ≈ {R2(sg * sy + sum(ng * (P["cw_y"] + nt / 2 + nt * i) for i in range(nn)))} g·mm')
                for x, _ in CW_SCR[:len(P['cw_x'])]:
                    r = math.hypot(abs(x) + ac, tip); print(f'      x±{abs(x):g}: 尖端螺母最外角 r{R2(r)} → 玻璃内壁 r{P["cw_glass_r"]:g} 间隙 {R2(P["cw_glass_r"] - r)}{"  ✗ <5" if P["cw_glass_r"] - r < 5 else ""}')
        _g, _c = FG.cog(s); print(f'  {k}: 质量 {R2(_g * 1.27e-3)} g (PETG 实心), 质心 ({R2(_c[0])}, {R2(_c[1])}, {R2(_c[2])}), Uy {R2(_g * 1.27e-3 * _c[1])} g·mm')
        for m, t in loc:                         # 只查顶部连接这几件之间 (螺柱×螺母/螺纹为预期, 不查)
            if m == k or {k, m} == {'led_comb', 'led_cw'}: continue   # 梳齿/配重臂二选一
            v = FG.vol(FG.common(s, t))
            if v > 1e-2: print(f'  相交 {k} × {m}: {R2(v)} mm³')
        for m, t in FST:                         # 12-05 紧固件 (螺丝头/杆、法兰螺母) × 本件
            if k == 'led_comb' and '横螺丝' in m: continue
            v = FG.vol(FG.common(s, t))
            if v > 1e-2: print(f'  相交 {k} × {m}: {R2(v)} mm³')
    print('FAST 完成。没做: 整机/灯板/亚克力干涉、3MF、2D 图、参数.json — 定稿后不带 FAST 全跑一次')
    sys.exit(0)
NS = [(f'铜螺母 板{n[0]} {n[1]} {n[2]}', L.standoff(n[3], n[4], n[5])) for n in NUTS]
PARTS = [('① 绿 屏幕顶长条 led_top_bar', 'led_top_bar', bar, '#6AA84F'), ('② 蓝 螺柱衔接件 post_holder', 'post_holder', hold, '#3D85C6'), (f'③ 紫 螺柱 M3 Φ5×{P["post_l"]:g} 阳6', 'post', post, '#8E5BA6'),
         ('④ MR105ZZ', 'mr105', brg, '#555555'), *([] if P['cw_fuse'] else [('⑥ 配重件 led_cw (12-05 取代梳齿)', 'led_cw', cw_s, '#A4C2F4')])] + ([] if P['cw_merge'] else [('⑦ 配重件垫高 cw_riser ×2', 'cw_riser', cw_rs, '#9FC5E8')])
sh = lambda s, dy: xf(s, L.tr(0, dy, 0))
REF = [('灯板 A', sh(L.led_a, -DY), '#145A32'), ('灯板 B', sh(L.led_b, DY), '#0E3B22'), ('亚克力 Ø200×8', B.acrylic, '#BFE3F2'), ('顶盖 top_cap', B.top_cap, '#F1C232'), ('外卡环 glass_top_ring', B.glass_top_ring, '#D9534F'), ('玻璃罩', B.tube, '#A9CCE3'), ('管内弧形件', L.comp(B.glass_top_lugs), '#E69138'), ('夹条 led_bar', L.bar_s, '#999999')]
R2 = lambda v: round(v, 2)
print('Z: 屏顶', R2(z1), '绿顶', R2(zc), '蓝板顶', R2(zp), '螺柱肩', R2(zs), '外套顶', R2(zb), 'MR105', R2(bz0), R2(bz1), '螺柱顶', R2(pt), '顶螺丝头顶', R2(pt + 1.5), '亚克力', g0, g1, '螺柱长', P['post_l'])
for n, k, s, _ in PARTS: print('  ', n, R2(vol(s)), BRepCheck_Analyzer(s).IsValid())
A = [(n, s) for n, _, s, _ in PARTS] + SCR + FN + NS; INT = []
for i, (n, s) in enumerate(A):
    for m, t in A[i + 1:] + ([(r[0], r[1]) for r in REF] if not n.startswith('铜螺母') else []):
        v = L.common_v(s, t)
        if v > 1e-2: INT.append((n, m, R2(v)))
for q in INT: print('  干涉', *q)
for n, s in NS:
    v = L.common_v(s, L.bar_s)
    if v > 1e-2: print('  铜螺母×夹条', n, R2(v))
d = lambda a, b: R2(BRepExtrema_DistShapeShape(a, b).Value())
print('间隙: 外套↔螺柱', d(hold, post), '绿件↔铜螺母', min(d(bar, s) for n, s in NS if 'top' in n), '配重件↔蓝', d(cw_s, hold), '螺柱↔亚克力', d(post, B.acrylic), 'MR105↔亚克力', d(brg, B.acrylic), '顶螺丝↔顶盖', d(next(s_ for n_, s_ in SCR if n_.endswith('顶')), B.top_cap), '中螺丝头↔蓝件螺母', d(SCR[1][1], FN[2][1]), '外套顶↔亚克力底', R2(g0 - zb))
I = math.pi * (P['post_d'] ** 4) / 64; k = lambda a: 3 * 2e5 * I / a ** 3
bm = (bz0 + bz1) / 2
print(f'螺柱 10N 挠度: 套内不碰 {10 / k(bm - zs):.3f}, 从套口起 {10 / k(bm - zb):.3f}; 套内倾斜上限在轴承处 {((P["bore"] - P["post_d"]) / P["sleeve"] * (bm - zs)) if P["sleeve"] > 0 else float("nan"):.2f} (套长 0 = 无外套, 靠螺母压紧)')
def stl(s, f, flip, z):
    V, T = mesh(s, 0.02); V = V * np.array([1, -1, -1]) if flip else V.copy(); V[:, 2] -= V[:, 2].min()
    with open(OUT / '零件' / f, 'wb') as fh:
        fh.write(f.encode().ljust(80, b' ') + struct.pack('<I', len(T)))
        for t in T:
            q = V[t]; n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / (np.linalg.norm(n) + 1e-12); fh.write(struct.pack('<12fH', *n, *q.ravel(), 0))
for n, k_, s, c in PARTS + [('参考 亚克力 (中心 ±30)', 'ref_acrylic', BRepAlgoAPI_Common(B.acrylic, gbox(-30, -30, g0 - 1, 30, 30, g1 + 1)).Shape(), ''), ('参考 顶盖', 'ref_top_cap', B.top_cap, '')]: w = STEPControl_Writer(); w.Transfer(s, STEPControl_AsIs); w.Write(str(OUT / '零件' / f'{k_}.step'))
# 11-27 用户「螺丝也加进整机」: 紧固件逐颗写 STEP (装配坐标) + 名单, fasteners_v1_2 / 整机读
(OUT / '零件' / '紧固件').mkdir(exist_ok=True)
for _f in (OUT / '零件' / '紧固件').glob('*.step'): _f.unlink()
_FL = [(n, s_, 'scr') for n, s_ in SCR] + [(n, s_, 'nut') for n, s_ in FN]
for i, (n, s_, _) in enumerate(_FL): w = STEPControl_Writer(); w.Transfer(s_, STEPControl_AsIs); w.Write(str(OUT / '零件' / '紧固件' / f'{i:02d}.step'))
(OUT / '零件' / '紧固件' / '名单.json').write_text(json.dumps([dict(i=i, name=n, kind=k) for i, (n, _, k) in enumerate(_FL)], ensure_ascii=False, indent=1), encoding='utf-8')
stl(bar, 'led_top_bar_print.stl', not P['cw_fuse'], 0); stl(hold, 'post_holder_print.stl', False, 0); stl(cw_s1, 'led_cw_print.stl', False, 0)
if not P['cw_merge']: stl(cw_rs1, 'cw_riser_print.stl', False, 0)   # 12-05 riser 平放即打印姿态 (导出 +x 那颗, 两颗同件)
write3mf(str(OUT / '顶部连接.3mf'), [(n, s, c, 0.03) for n, _, s, c in PARTS] + [(n, s, '#C0C0C0', 0.03) for n, s in SCR] + [(n, s, '#E69138', 0.03) for n, s in FN] + [(n, s, '#B8860B', 0.03) for n, s in NS] + [(n, s, c, 0.08) for n, s, c in REF[:5]])
D = dict(zc=zc, zp=zp, zs=zs, zb=zb, pt=pt, bz0=bz0, bz1=bz1, ac0=g0, ac1=g1, zt=zt, led_t=1.6)
(OUT / '参数.json').write_text(json.dumps(dict(IF=IF, P=P, D=D, NUTS=NUTS, WIN=WIN), ensure_ascii=False, indent=1), encoding='utf-8')
M = ['# V1.2 顶部连接 第二版 (11-27 顶部 = 亚克力 8 + MR105)', '', f'由 `v1.2/scripts/top_stack_v1_2.py` 生成 ({time.strftime("%Y-%m-%d %H:%M")}); 亚克力/MR105/顶盖/外卡环读主模型 (GT_ACR=1), 本脚本不改主模型。', f'螺柱 M3 Φ5×{P["post_l"]:g} (阳牙 6, 顶内牙吃 M3×8)', '', '## Z', *[f'- {a}: {b:.2f}' for a, b in (('屏顶', z1), *D.items())], '', '## 重叠 (mm³; 螺纹、压装、占位块为预期)', *[f'- {a} × {b}: {v}' for a, b, v in INT]]
(OUT / '接口与校核.md').write_text('\n'.join(M) + '\n', encoding='utf-8')
