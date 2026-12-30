import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.collections import LineCollection
G=json.load(open('audit/V44_place09_final_full.json'))
T=json.load(open('audit/V44_place09_texts.json'))
def draw(ax,x0,x1,y0,y1,title,zoom=False):
    ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_aspect('equal'); ax.axis('off'); ax.set_facecolor('#0d1b2a')
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,facecolor='#0d1b2a',edgecolor='none',zorder=0))
    for p in G['pads']:
        if p['x2']<x0 or p['x1']>x1 or p['y2']<y0 or p['y1']>y1: continue
        col='#cbd5e1' if 'F' in p['layers'] else '#64748b'
        ax.add_patch(Rectangle((p['x1'],p['y1']),max(p['x2']-p['x1'],.05),max(p['y2']-p['y1'],.05),facecolor=col,edgecolor='#94a3b8',lw=0.2,zorder=3))
    for ly,c in [('B','#38bdf8'),('F','#ef4444')]:
        segs=[]; ws=[]
        for t in G.get('tracks',[]):
            if t['layer']!=ly: continue
            if max(t['x1'],t['x2'])<x0 or min(t['x1'],t['x2'])>x1 or max(t['y1'],t['y2'])<y0 or min(t['y1'],t['y2'])>y1: continue
            segs.append([(t['x1'],t['y1']),(t['x2'],t['y2'])]); ws.append(max(t['w']*5,1.0) if zoom else max(t['w']*2.2,0.7))
        if segs:
            ax.add_collection(LineCollection(segs,colors=c,linewidths=ws,zorder=6 if ly=='F' else 5,capstyle='round'))
    for t in G.get('vias',[]):
        if x0-1<=t['x']<=x1+1 and y0-1<=t['y']<=y1+1:
            ax.add_patch(Circle((t['x'],t['y']),t['r'],facecolor='#facc15',edgecolor='#111827',lw=0.3,zorder=7))
            ax.add_patch(Circle((t['x'],t['y']),t['drill']/2,facecolor='#0d1b2a',edgecolor='none',zorder=8))
    # board-level silk texts
    for t in T.get('board_texts',[]):
        tx=t['x']; ty=t['y']
        if not (x0<=tx<=x1 and y0<=ty<=y1): continue
        fs=max(2.6,t['size']*(22 if zoom else 5.0)) if zoom else max(2.3,t['size']*4.6)
        ax.text(tx,ty,t['text'],color='#fef08a',fontsize=fs,ha='center',va='center',zorder=11,fontweight='bold' if t['size']>=1.0 else 'normal')
    for t in T.get('ref_texts',[]):
        tx=t['x']; ty=t['y']
        if not (x0<=tx<=x1 and y0<=ty<=y1): continue
        ax.text(tx,ty,t['ref'],color='#fde047',fontsize=6 if zoom else 2.8,ha='center',va='center',zorder=11,fontweight='bold')
    ax.add_patch(Rectangle((0,0),160,130,facecolor='none',edgecolor='#facc15',lw=0.8,zorder=10))
    ax.set_title(title,color='white',fontsize=10,pad=4)
# full
fig,ax=plt.subplots(figsize=(13,10.5),dpi=170,facecolor='#0d1b2a')
draw(ax,-1,161,-1,131,'MotraHub-8PORT V4.4 (place09) FINAL  |  DRC 0/0, parity 760/760  |  UART restored, 41 silk texts, 1873 segs, 456 vias')
plt.tight_layout(); plt.savefig('audit/V44_place09_full.png',facecolor=fig.get_facecolor()); plt.close(fig)
# core+U1 crystal
fig,ax=plt.subplots(figsize=(12,10),dpi=180,facecolor='#0d1b2a')
draw(ax,64,100,46,84,'V4.4 place09 zoom: U1 core + Y1/C9/C10 top-layer crystal + silk','True'=='True')
plt.tight_layout(); plt.savefig('audit/V44_place09_core_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
# U59 power
fig,ax=plt.subplots(figsize=(13,10),dpi=180,facecolor='#0d1b2a')
draw(ax,100,142,46,78,'V4.4 place09 zoom: U59 / 3V3 buck / 20V_BUS','True'=='True')
plt.tight_layout(); plt.savefig('audit/V44_place09_u59_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
# top edge ports P0-P3 with silk LEDs
fig,ax=plt.subplots(figsize=(14,8),dpi=170,facecolor='#0d1b2a')
draw(ax,0,160,0,46,'V4.4 place09 zoom: top RJ45 P0-P3 / LED COMM+ACT silkscreen','True'=='True')
plt.tight_layout(); plt.savefig('audit/V44_place09_ports_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
# bottom edge ports P4-P7
fig,ax=plt.subplots(figsize=(14,8),dpi=170,facecolor='#0d1b2a')
draw(ax,0,160,88,130,'V4.4 place09 zoom: bottom RJ45 P4-P7 / LED + warning silkscreen','True'=='True')
plt.tight_layout(); plt.savefig('audit/V44_place09_ports_bottom_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
# USB + SYNC left
fig,ax=plt.subplots(figsize=(10,10),dpi=180,facecolor='#0d1b2a')
draw(ax,0,25,45,85,'V4.4 place09 zoom: J2 USB-C + SYNC IO + silk','True'=='True')
plt.tight_layout(); plt.savefig('audit/V44_place09_usb_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
print('rendered stage9')
