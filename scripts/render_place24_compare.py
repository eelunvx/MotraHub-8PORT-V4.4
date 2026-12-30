import json, math, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.collections import LineCollection
A=json.load(open('audit/V44_place23_full.json')); B=json.load(open('audit/place24_full.json'))
ZA=json.load(open('audit/V44_place23_zones.json')); ZB=json.load(open('audit/place24_zones.json'))
moved=[(72.5,55.5),(77.5,56.0),(75.5,56.5),(69.0,57.0),(76.0,59.0),(75.0,63.5),(71.0,65.0),(69.0,66.5),(74.0,67.5),(66.5,68.0),(72.0,69.0),(76.5,71.0),(71.5,72.0),(73.5,72.5),(77.0,73.5),(69.5,73.5)]
def panel(ax,G,Z,x0,x1,y0,y1,title,mark=False):
    ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_aspect('equal'); ax.axis('off'); ax.set_facecolor('#0b1622')
    for gx in range(int(x0),int(x1)+1): ax.plot([gx,gx],[y0,y1],color='#273548',lw=0.35,zorder=0)
    for gy in range(int(y0),int(y1)+1): ax.plot([x0,x1],[gy,gy],color='#273548',lw=0.35,zorder=0)
    for z in Z:
        if z['net']!='GND' or z['layer'] not in ('F.Cu','B.Cu'): continue
        col='#22c55e' if z['layer']=='F.Cu' else '#38bdf8'; alpha=0.13 if z['layer']=='F.Cu' else 0.07
        for o in z['outlines']:
            xs=[p[0] for p in o]; ys=[p[1] for p in o]
            if max(xs)<x0 or min(xs)>x1 or max(ys)<y0 or min(ys)>y1: continue
            ax.add_patch(Polygon(o,closed=True,facecolor=col,edgecolor='none',alpha=alpha,zorder=1))
    for p in G['pads']:
        if p['x2']<x0 or p['x1']>x1 or p['y2']<y0 or p['y1']>y1: continue
        col='#cbd5e1' if 'F' in p['layers'] else '#64748b'
        ax.add_patch(Rectangle((p['x1'],p['y1']),max(p['x2']-p['x1'],.06),max(p['y2']-p['y1'],.06),facecolor=col,edgecolor='#94a3b8',lw=0.25,zorder=3))
    for ly,c in [('B','#38bdf8'),('F','#ef4444')]:
        segs=[]; ws=[]
        for t in G['tracks']:
            if t['layer']!=ly: continue
            if max(t['x1'],t['x2'])<x0 or min(t['x1'],t['x2'])>x1 or max(t['y1'],t['y2'])<y0 or min(t['y1'],t['y2'])>y1: continue
            segs.append([(t['x1'],t['y1']),(t['x2'],t['y2'])]); ws.append(max(t['w']*10,1.1))
        if segs: ax.add_collection(LineCollection(segs,colors=c,linewidths=ws,zorder=6 if ly=='F' else 5,capstyle='round'))
    for v in G['vias']:
        if not (x0-.5<=v['x']<=x1+.5 and y0-.5<=v['y']<=y1+.5): continue
        col='#facc15' if v['net'] not in ('GND','3V3') else ('#4ade80' if v['net']=='GND' else '#fb923c')
        ax.add_patch(Circle((v['x'],v['y']),v['r'],facecolor=col,edgecolor='#111827',lw=0.4,zorder=7))
        ax.add_patch(Circle((v['x'],v['y']),v['drill']/2,facecolor='#0b1622',edgecolor='none',zorder=8))
    if mark:
        for x,y in moved:
            if x0<=x<=x1 and y0<=y<=y1:
                ax.add_patch(Circle((x,y),0.62,facecolor='none',edgecolor='#f472b6',lw=1.0,zorder=9))
                ax.add_patch(Circle((x,y),0.43,facecolor='none',edgecolor='#f472b6',lw=0.5,ls=':',zorder=9))
    ax.set_title(title,color='white',fontsize=11,pad=4)
fig,axes=plt.subplots(1,2,figsize=(18,12),dpi=170,facecolor='#0b1622')
panel(axes[0],A,ZA,65,83,52,76,'Before: place23 U1 left/lower-left (signal vias off 0.5 mm lattice)',False)
panel(axes[1],B,ZB,65,83,52,76,'After: place24 stage-1, 16 signal vias snapped to 0.5 mm lattice (rings = moved)',True)
plt.tight_layout(); plt.savefig('audit/place24_u1_before_after.png',facecolor=fig.get_facecolor()); plt.close(fig)
print('saved audit/place24_u1_before_after.png')
