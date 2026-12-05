# V1.2 快速改件 (12-04 起)

用户嫌改一个尺寸要等好几分钟。原因: 设计区脚本每跑一次都
1. `import build_v1_2` + `led_support_v1_2` —— 建整机, **~65 s**
2. 全套干涉 (每件 × 灯板/亚克力/外卡环/铜螺母…) + 3MF + 全部紧固件 STEP —— **~2 min**

只改一个件的一个尺寸时, 这两步都不需要。

## 规则 (给所有窗口/agent)
- **用户改单件尺寸 → 先 FAST 出那一件 (秒级) 交给用户打印, 再说要不要全跑。** 不要每改一次就全跑。
- 用户连续改 (3 → 2 → 平) 时每次都只 FAST; 定下来后**全跑一次**补校核/3MF/参数.json, 再出 2D 图。
- 用户要"都保存/都打印"时用 `TAG` 另存, 不要手动 cp。
- 不要 `python -c "import top_stack_v1_2"` —— 导入即全跑。

## top_stack_v1_2.py (顶部连接: 绿 led_top_bar / 蓝 post_holder / 梳齿 led_comb / 螺柱 post / MR105)

```bash
cd pov3d/v1.2/scripts
# 只出蓝件, 临时把外套改 2 (不改脚本), 另存后缀 _套2mm:
FAST=post_holder SET=sleeve=2 TAG=_套2mm ../../.venv/bin/python top_stack_v1_2.py
# 多件 / 多参数:
FAST=post_holder,led_comb SET="sleeve=0,web=2.5" ../../.venv/bin/python top_stack_v1_2.py
# 全跑 (定稿后; 也会刷新接口缓存):
../../.venv/bin/python top_stack_v1_2.py
```

- `FAST` 可选: `led_top_bar, post_holder, led_comb, led_cw, cw_riser, post, mr105` (逗号分隔; led_cw/cw_riser 还查紧固件头/杆/法兰螺母相交, 并打印横配重螺丝伸出/螺母数/玻璃间隙)
- `SET` 改的是脚本里 `P` 字典的键 (sleeve / web / pl_t / bore / hfn_d / post_fn_h / sleeve_d / comb_t …); 键名打错会直接报错
- `TAG` 加在文件名上: `零件/post_holder_套2mm.step` + `post_holder_套2mm_print.stl`; 不给就覆盖正式文件
- 输出: 打印高度、体积、这几件之间有没有相交 (螺柱×螺母/螺纹本来就重叠, 不查)
- **用户确认要长期用的值, 要改进脚本里的 P 默认值** (SET 只是临时)

### FAST 不做的事
整机/灯板/亚克力/外卡环/铜螺母干涉、3MF、紧固件 STEP、`参数.json` / `接口与校核.md`、2D 图。
会动 Z 叠层的改动 (pl_t、post_fn_h、web 改了螺柱长度) 定稿后必须全跑一次看干涉。

### 接口缓存
`顶部连接/接口缓存.json` = 主模型的几个常量 (灯板 Z/偏心/铜螺母、亚克力/MR105 Z)。
每次全跑自动刷新。**主模型 (build_v1_2 / led_support_v1_2) 改过之后, 先全跑一次再用 FAST**, 否则 FAST 用的是旧接口。
缓存不存在时 FAST 会提示先全跑。

## 其他脚本怎么加 (同一套路)
轻量几何库 `scripts/fast_geo_v1_2.py`: `cyl/gbox/cut/fuse/clean/xf/rotz/vol/tr/common/write_step` 与主模型同名同参,
`save_cache/load_cache` 存取主模型常量。给别的设计区脚本加 FAST 时:
1. 顶部: `FAST` 时 `B, L = FG.load_cache(...)`, 否则照常 import 并 `FG.save_cache`
2. 列出脚本实际用到的主模型常量名 (B_NAMES / L_NAMES)
3. 零件建完、全套校核之前: `if FAST:` 只导出指定件 + 件间相交, `sys.exit(0)`
参考 `top_stack_v1_2.py` 里 `12-04` 的三处。
