import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.collections import LineCollection
G=json.load(open('audit/V44_place03_geom.json'))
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
            if t['type']!='trk' or t['layer']!=ly: continue
            if max(t['x1'],t['x2'])<x0 or min(t['x1'],t['x2'])>x1 or max(t['y1'],t['y2'])<y0 or min(t['y1'],t['y2'])>y1: continue
            segs.append([(t['x1'],t['y1']),(t['x2'],t['y2'])]); ws.append(max(t['w']*5,1.0) if zoom else max(t['w']*2.2,0.7))
        if segs:
            ax.add_collection(LineCollection(segs,colors=c,linewidths=ws,zorder=6 if ly=='F' else 5,capstyle='round'))
    for t in G.get('tracks',[]):
        if t['type']=='via' and x0-1<=t['x']<=x1+1 and y0-1<=t['y']<=y1+1:
            ax.add_patch(Circle((t['x'],t['y']),t['r'],facecolor='#facc15',edgecolor='#111827',lw=0.3,zorder=7))
            ax.add_patch(Circle((t['x'],t['y']),t['drill']/2,facecolor='#0d1b2a',edgecolor='none',zorder=8))
    for t in G.get('texts',[]):
        tx=(t['x1']+t['x2'])/2; ty=(t['y1']+t['y2'])/2
        if not (x0<=tx<=x1 and y0<=ty<=y1): continue
        isref=bool(t.get('ref'))
        if not isref and not zoom: continue
        ax.text(tx,ty,t['text'],color='#fde047' if isref else '#fb923c',fontsize=5 if zoom else 2.7,ha='center',va='center',zorder=10,fontweight='bold' if isref else 'normal')
    ax.add_patch(Rectangle((0,0),160,130,facecolor='none',edgecolor='#facc15',lw=0.8,zorder=10))
    ax.set_title(title,color='white',fontsize=10,pad=4)
# full board
fig,ax=plt.subplots(figsize=(13,10.5),dpi=170,facecolor='#0d1b2a')
draw(ax,-1,161,-1,131,'MotraHub-8PORT V4.4 stage3  |  F.Cu red / B.Cu blue / vias yellow  |  all power nets connected  |  DRC 0')
plt.tight_layout(); plt.savefig('audit/V44_place03_layout.png',facecolor=fig.get_facecolor()); plt.close(fig)
# input/left top port zoom
fig,ax=plt.subplots(figsize=(14,10),dpi=170,facecolor='#0d1b2a')
draw(ax,18,80,8,62,'V4.4 stage3 zoom: P0/P1 20V_BUS -> eFuse -> Pn_VCC outputs + B.Cu trunk',True)
plt.tight_layout(); plt.savefig('audit/V44_place03_top_ports_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
# host stage Q3/Q4/U21/C5 input zone
fig,ax=plt.subplots(figsize=(14,10),dpi=170,facecolor='#0d1b2a')
draw(ax,103,159,40,108,'V4.4 stage3 zoom: J3 -> F2/D2 -> U59 -> Q3/Q4 -> U21 -> C5/C68 + fused/20V B.Cu trunks',True)
plt.tight_layout(); plt.savefig('audit/V44_place03_power_host_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
# bottom port zoom
fig,ax=plt.subplots(figsize=(14,10),dpi=170,facecolor='#0d1b2a')
draw(ax,18,80,92,128,'V4.4 stage3 zoom: P4/P5 bottom 20V_BUS -> eFuse -> Pn_VCC outputs',True)
plt.tight_layout(); plt.savefig('audit/V44_place03_bottom_ports_zoom.png',facecolor=fig.get_facecolor()); plt.close(fig)
print('rendered stage3')
