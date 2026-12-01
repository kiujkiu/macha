"""11-27 顶部连接 (亚克力 8 + MR105 版) 读进整机/分组: 从 v1.2/顶部连接/零件/*.step 读 (由 top_stack_v1_2.py 生成, 装配坐标)。
替代主模型里旧的 led_top (一体顶部件) / led_comb / Φ8 钢轴。螺丝/螺母见 顶部连接/顶部连接.3mf。"""
from pathlib import Path
from helpers import read_step
D = Path(__file__).resolve().parent.parent / '顶部连接' / '零件'
PARTS = [  # (名称, code, 颜色, 种类 P 打印 / E 外购)
    ('① 绿 屏幕顶长条 led_top_bar', 'led_top_bar', '#6AA84F', 'P'),
    ('② 蓝 螺柱衔接件 post_holder', 'post_holder', '#3D85C6', 'P'),
    ('③ 紫 M3 螺柱 Φ5×50+6', 'post', '#8E5BA6', 'E'),
    ('④ 梳齿 led_comb (顶部连接版)', 'led_comb', '#9FC5E8', 'P'),
]
_C = {}
def get(code):
    if code not in _C: _C[code] = read_step(D / f'{code}.step')
    return _C[code]

def fasteners():
    """[(名称, 形体, 'scr'|'nut')] 顶部连接的螺丝 / 法兰螺母 (top_stack_v1_2.py 写 零件/紧固件/)"""
    import json
    F = D / '紧固件'
    return [(e['name'], read_step(F / f"{e['i']:02d}.step"), e['kind']) for e in json.loads((F / '名单.json').read_text(encoding='utf-8'))]
