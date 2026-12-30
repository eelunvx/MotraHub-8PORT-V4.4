import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.collections import LineCollection
G=json.load(open('audit/V44_place23_full.json'))
Z=json.load(open('audit/V44_place23_zones.json'))
def draw(ax,x0,x1,y0,y1,title,labels=True):
    ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_aspect('equal'); ax.axis('off'); ax.set_facecolor('#0d1b2a')
    for gx in range(int(x0),int(x1)+1):
        ax.plot([gx,gx],[y0,y1],color='#334155',lw=0.3,zorder=0)
    for gy in range(int(y0),int(y1)+1):
        ax.plot([x0,x1],[gy,gy],color='#334155',lw=0.3,zorder=0)
    for z in Z:
        if z['net']!='GND' or z['layer'] not in ('F.Cu','B.Cu'): continue
        col='#22c55e' if z['layer']=='F.Cu' else '#38bdf8'; alpha=0.16 if z['layer']=='F.Cu' else 0.08
        for o in z['outlines']:
            xs=[p[0] for p in o]; ys=[p[1] for p in o]
            if max(xs)<x0 or min(xs)>x1 or max(ys)<y0 or min(ys)>y1: continue
            ax.add_patch(Polygon(o,closed=True,facecolor=col,edgecolor='none',alpha=alpha,zorder=1))
    for p in G['pads']:
        if p['x2']<x0 or p['x1']>x1 or p['y2']<y0 or p['y1']>y1: continue
        col='#cbd5e1' if 'F' in p['layers'] else '#64748b'
        ax.add_patch(Rectangle((p['x1'],p['y1']),max(p['x2']-p['x1'],.06),max(p['y2']-p['y1'],.06),facecolor=col,edgecolor='#94a3b8',lw=0.3,zorder=3))
    for ly,c in [('B','#38bdf8'),('F','#ef4444')]:
        segs=[]; ws=[]
        for t in G['tracks']:
            if t['layer']!=ly: continue
            if max(t['x1'],t['x2'])<x0 or min(t['x1'],t['x2'])>x1 or max(t['y1'],t['y2'])<y0 or min(t['y1'],t['y2'])>y1: continue
            segs.append([(t['x1'],t['y1']),(t['x2'],t['y2'])]); ws.append(max(t['w']*10,1.2))
        if segs: ax.add_collection(LineCollection(segs,colors=c,linewidths=ws,zorder=6 if ly=='F' else 5,capstyle='round'))
    for t in G['vias']:
        if x0-0.8<=t['x']<=x1+0.8 and y0-0.8<=t['y']<=y1+0.8:
            col='#facc15' if t['net'] not in ('GND','3V3') else ('#4ade80' if t['net']=='GND' else '#fb923c')
            ax.add_patch(Circle((t['x'],t['y']),t['r'],facecolor=col,edgecolor='#111827',lw=0.4,zorder=7))
            ax.add_patch(Circle((t['x'],t['y']),t['drill']/2,facecolor='#0d1b2a',edgecolor='none',zorder=8))
            if labels and t['net'] not in ('GND','3V3'):
                ax.text(t['x']+0.15,t['y']-0.15,t['net'],color='#111827',fontsize=4.2,ha='left',va='top',zorder=12,bbox=dict(facecolor='#fef08a',edgecolor='none',alpha=0.75,pad=0.3))
    ax.set_title(title,color='white',fontsize=11,pad=4)
for name,box in [('left',(64,79,52,68)),('bottomleft',(66,81,66,76))]:
    fig,ax=plt.subplots(figsize=(13,11 if name=='left' else 8),dpi=190,facecolor='#0d1b2a')
    draw(ax,*box,f'place24 baseline U1 {name} (red F.Cu / blue B.Cu, yellow signal via, green GND, orange 3V3)')
    plt.tight_layout(); plt.savefig(f'audit/place24_u1_base_{name}.png',facecolor=fig.get_facecolor()); plt.close(fig)
print('ok')
