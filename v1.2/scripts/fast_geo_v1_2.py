"""快速模式用的轻量几何库 + 主模型接口缓存 (12-04 用户「改东西太慢」).

设计区脚本 (如 top_stack_v1_2.py) 全跑时 import build_v1_2 / led_support_v1_2 要 ~65 s (建整机),
再加全套干涉 + 3MF 又 ~2 min. 只改一个件时用 FAST 模式:
  - 不导入主模型, 主模型常量从缓存 JSON 读 (全跑时自动刷新缓存)
  - 几何函数 cyl/gbox/cut/fuse/clean/xf/rotz/vol/tr 与主模型同名同参, 不走 geocache
用法见 v1.2/README_快速改件.md
"""
import json, math
from pathlib import Path
from types import SimpleNamespace
from OCP.gp import gp_Trsf, gp_Ax1, gp_Ax2, gp_Pnt, gp_Dir, gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse, BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs

V12 = Path(__file__).resolve().parent.parent

def cog(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); c = g.CentreOfMass(); return g.Mass(), (c.X(), c.Y(), c.Z())
def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
def cyl(x, y, d, z0, z1, ang=None, a0=0):
    if ang is None: return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), d / 2, z1 - z0).Shape()
    ax = gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1), gp_Dir(math.cos(math.radians(a0)), math.sin(math.radians(a0)), 0))
    return BRepPrimAPI_MakeCylinder(ax, d / 2, z1 - z0, math.radians(ang)).Shape()
def gbox(x0, y0, z0, x1, y1, z1): return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()
def _op(cls, a, b):
    o = cls(a, b); o.Build(); assert o.IsDone(); return o.Shape()
cut = lambda a, *bs: [a := _op(BRepAlgoAPI_Cut, a, b) for b in bs][-1]
fuse = lambda a, *bs: [a := _op(BRepAlgoAPI_Fuse, a, b) for b in bs][-1]
common = lambda a, b: _op(BRepAlgoAPI_Common, a, b)
def clean(s):
    u = ShapeUpgrade_UnifySameDomain(s, True, True, True); u.Build(); return u.Shape()
def xf(s, t): return BRepBuilderAPI_Transform(s, t, True).Shape()
def rotz(deg):
    t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(deg)); return t
def tr(dx, dy, dz):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(dx, dy, dz)); return t
def revol(*a, **k): raise NotImplementedError('fast 模式没有 revol, 用全跑')
def write_step(s, f):
    w = STEPControl_Writer(); w.Transfer(s, STEPControl_AsIs); w.Write(str(f))

def save_cache(path, mods):
    """mods = {'B': (模块, [常量名...]), 'L': (...)} → JSON"""
    d = {k: {n: getattr(m, n) for n in names} for k, (m, names) in mods.items()}
    Path(path).write_text(json.dumps(d, ensure_ascii=False, indent=1, default=list), encoding='utf-8')
def load_cache(path):
    """返回 {'B': 命名空间, 'L': ...}, 命名空间里同时带上上面的几何函数 (B.cyl / L.tr 照常能用)"""
    p = Path(path)
    if not p.exists(): raise SystemExit(f'没有接口缓存 {p}: 先全跑一次 (不带 FAST) 生成')
    G = dict(vol=vol, cyl=cyl, gbox=gbox, cut=cut, fuse=fuse, clean=clean, xf=xf, rotz=rotz, tr=tr, revol=revol, common=common, V12=V12)
    return {k: SimpleNamespace(**G, **{n: tuple(v) if isinstance(v, list) else v for n, v in d.items()}) for k, d in json.loads(p.read_text(encoding='utf-8')).items()}
