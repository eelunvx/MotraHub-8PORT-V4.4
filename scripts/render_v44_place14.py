import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.collections import LineCollection
G=json.load(open('audit/V44_place14_final_full.json'))
T=json.load(open('audit/V44_place14_texts.json'))
Z=json.load(open('audit/V44_place14_zones.json'))
def draw(ax,x0,x1,y0,y1,title,zoom=False):
    ax.set_xlim(x0,x1); ax.set_ylim(y1,y0); ax.set_aspect('equal'); ax.axis('off'); ax.set_facecolor('#0d1b2a')
    # outer GND pours under tracks/pads
    for z in Z:
        if z['net']!='GND' or z['layer'] not in ('F.Cu','B.Cu'): continue
        col='#22c55e' if z['layer']=='F.Cu' else '#38bdf8'
        alpha=0.20 if z['layer']=='F.Cu' else 0.12
        for o in z['outlines']:
            xs=[p[0] for p in o]; ys=[p[1] for p in o]
            if max(xs)<x0 or min(xs)>x1 or max(ys)<y0 or min(ys)>y1: continue
            ax.add_patch(Polygon(o, closed=True, facecolor=col, edgecolor='none', alpha=alpha, zorder=1 if z['layer']=='F.Cu' else 1.5))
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
fig,ax=plt.subplots(figsize=(13,10.5),dpi=170,facecolor='#0d1b2a')
draw(ax,-1,161,-1,131,'MotraHub-8PORT V4.4 (place14) | DRC 0/0/0 | 133 edge GND stitching vias | Q4 1.7mm | USB matched | RS422 0.15mm')
plt.tight_layout(); plt.savefig('audit/V44_place14_full.png',facecolor=fig.get_facecolor()); plt.close(fig)
fig,ax=plt.subplots(figsize=(12,10),dpi=180,facecolor='#0d1b2a')
draw(ax,112,156,38,96,"V4.4 place14 zoom: Q4 -> 20V_BUS neck widened 1.3 -> 1.7 mm; adjacent EXT_HGATE via shifted; DRC 0","True"=="True")
plt.tight_layout(); plt.savefig('audit/V44_place14_power_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
print('rendered place14')
fig,ax=plt.subplots(figsize=(9,5),dpi=170,facecolor='#0d1b2a')
draw(ax,20,62,52,64,"V4.4 place14: USB_DP/USB_DM matched within 1 um (USB_DM meander at X35-36); DRC 0","True"=="True")
plt.tight_layout(); plt.savefig('audit/V44_place14_usb_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
print('rendered title zoom')
