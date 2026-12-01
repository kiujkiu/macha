import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
f='/mnt/c/Windows/Fonts/simhei.ttf'; font_manager.fontManager.addfont(f); plt.rcParams['font.family']=font_manager.FontProperties(fname=f).get_name()
z1,pt,a0,a1,b0,b1=242.508,303.58,298.08,306.08,300.08,303.08
R=lambda ax,x,y,w,h,**k: ax.add_patch(Rectangle((x,y),w,h,**({'ec':'k','lw':.6}|k)))
fig,ax=plt.subplots(figsize=(16,11))
W=34
cols=[('A  现在: 螺柱 45+6\n(蓝件托, 绿 5 厚)',5,45,'#2e7d32',True),
      ('B  螺柱 60+6 (柱身 60)\n阳牙扎进 A 板 → 不行',5,60,'#c62828',False),
      ('C  螺柱 54+6 (总长 60)\n绿件加厚到 10, 螺母埋绿件 → 可行',10,54,'#1565c0',False)]
for i,(t,bt,L,c,blue) in enumerate(cols):
    x=i*W; zc=z1+bt; zs=pt-L
    R(ax,x-13,228,26,z1-228,fc='#cfe5d3',hatch='..')                       # 屏 A
    R(ax,x-13,z1,26,bt,fc='#d5e8cc',hatch='////')                            # 绿
    if blue:
        zp=zc+6; R(ax,x-13,zc,26,6,fc='#cfe2f3',hatch='\\\\'); R(ax,x-6,zp,12,zs-zp,fc='#cfe2f3',hatch='\\\\'); R(ax,x-4,zs,8,10,fc='#cfe2f3',hatch='\\\\')
        R(ax,x-4.5,zc,9,9.07,fc='white'); R(ax,x-3.8,zs-2-3.7,7.6,3.7,fc='#f6b26b')     # 沉孔 + 螺母贴隔板
    elif bt==10:
        R(ax,x-2.6,zs,5.2,zc-zs,fc='white'); R(ax,x-3.8,zs-6+0.3,7.6,4,fc='#f6b26b')   # 绿件里 Φ5.2 孔 + 埋螺母
    bad=zs-6<z1-0.01
    R(ax,x-13,a0,26,8,fc='#e6f4fa'); R(ax,x-5,b0,10,3,fc='#999')
    R(ax,x-2.5,zs,5,L,fc='#dccbe6',ec='#6a3d9a',lw=1.2)
    R(ax,x-1.5,zs-6,3,6,fc='#ffcdd2' if bad else '#b39ddb',ec='r' if bad else '#6a3d9a',lw=1.5 if bad else 1)
    ax.text(x,a1+3,t,ha='center',va='bottom',fontsize=11,color=c)
    # 右侧尺寸: 柱身 / 阳牙
    xd=x+15 if bt==5 else x+25
    for (za,zb_,s) in ((zs,pt,f'柱身 {L}'),(zs-6,zs,'牙 6')):
        ax.annotate('',(xd,za),(xd,zb_),arrowprops=dict(arrowstyle='<->',lw=.7,color=c)); ax.text(xd+.8,(za+zb_)/2,s,fontsize=9,color=c,va='center')
    ax.text(x-13.5,zs,f'肩 {zs:.2f}',fontsize=9,color=c,va='center',ha='right')
    if bad: ax.text(x,z1-12,f'阳牙扎进屏 {z1-(zs-6):.1f}',ha='center',va='top',color='r',fontsize=11,bbox=dict(fc='white',ec='r'))
    if bt==10: ax.text(x+14,z1+2,'牙底离屏 1.07\n螺母 4 侧插埋入',fontsize=9,va='center',color='#1565c0')
# 左侧总尺寸链: 绿件 5 顶 → 轴承
xl=-26
for z,s in ((z1,'屏 A 顶 242.51'),(z1+5,'绿顶 247.51 (5 厚)'),(a0,'亚克力底 298.08'),(b0,'MR105 底 300.08'),(pt,'MR105 顶 303.08 / 螺柱顶 303.58')):
    ax.plot([xl,3*W-14],[z,z],color='gray',lw=.4,ls='--'); ax.text(xl-1,z,s,ha='right',va='center',fontsize=9)
for za,zb_,s in ((z1,b0,'屏顶→轴承底 57.57'),(z1,pt,'屏顶→柱顶 61.07')):
    pass
ax.annotate('',(xl+3,z1),(xl+3,b0),arrowprops=dict(arrowstyle='<->',lw=.8)); ax.text(xl+3.8,270,'屏顶→轴承底\n57.57',fontsize=9,va='center')
ax.annotate('',(xl+11,z1),(xl+11,pt),arrowprops=dict(arrowstyle='<->',lw=.8)); ax.text(xl+11.8,285,'屏顶→柱顶\n61.07',fontsize=9,va='center')
ax.text(-60,236,'剖面 y=0 (转轴)\n轴下是 A 板, 不是缝\n绿 = led_top_bar\n蓝 = post_holder\n橙 = 法兰螺母\n灰 = MR105\n紫 = 螺柱 Φ5',fontsize=9,va='top')
ax.set_xlim(-62,3*W-8); ax.set_ylim(225,322); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('屏幕顶 bar → 轴承: 螺柱长度对比 (1:1 示意, 单位 mm)',fontsize=14)
fig.savefig('/tmp/claude-1000/-mnt-d-claude-workspace-macha/ed57ae94-8eba-4bd6-beac-d39f001f4a0f/scratchpad/螺柱长度对比.png',dpi=110,bbox_inches='tight')
