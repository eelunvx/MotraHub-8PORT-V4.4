import json, math, sys, os, pickle
import numpy as np
import pcbnew
G=json.load(open('/work/audit/V44_place07_cand2_full.json'))
STEP=0.10; NX=1601; NY=1301
XX=(np.arange(NX,dtype=np.float32)*STEP)[None,:]; YY=(np.arange(NY,dtype=np.float32)*STEP)[:,None]
names=set()
for p in G['pads']:
    if p.get('net'): names.add(p['net'])
for t in G['tracks']: names.add(t['net'])
for v in G['vias']: names.add(v['net'])
netid={n:i+1 for i,n in enumerate(sorted(names))}
occF=np.zeros((NY,NX),dtype=np.int32); occB=np.zeros((NY,NX),dtype=np.int32)
def stamp_rect(grid,x1,y1,x2,y2,net,r):
    ix0=max(0,int(math.floor((x1-r)/STEP))); ix1=min(NX-1,int(math.ceil((x2+r)/STEP)))
    iy0=max(0,int(math.floor((y1-r)/STEP))); iy1=min(NY-1,int(math.ceil((y2+r)/STEP)))
    sub=grid[iy0:iy1+1,ix0:ix1+1]; xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=(xx>=x1-r)&(xx<=x2+r)&(yy[:,None]>=y1-r)&(yy[:,None]<=y2+r)
    if net<0: sub[mask]=-1
    else: sub[mask]=np.where((sub[mask]==0)|(sub[mask]==net),net,-1)
def stamp_circle(grid,x,y,r,net):
    ix0=max(0,int(math.floor((x-r)/STEP))); ix1=min(NX-1,int(math.ceil((x+r)/STEP)))
    iy0=max(0,int(math.floor((y-r)/STEP))); iy1=min(NY-1,int(math.ceil((y+r)/STEP)))
    sub=grid[iy0:iy1+1,ix0:ix1+1]; xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=((xx[None,:]-x)**2+(yy[:,None]-y)**2)<=r*r
    if net<0: sub[mask]=-1
    else: sub[mask]=np.where((sub[mask]==0)|(sub[mask]==net),net,-1)
def stamp_seg(grid,x1,y1,x2,y2,r,net):
    ix0=max(0,int(math.floor((min(x1,x2)-r)/STEP))); ix1=min(NX-1,int(math.ceil((max(x1,x2)+r)/STEP)))
    iy0=max(0,int(math.floor((min(y1,y2)-r)/STEP))); iy1=min(NY-1,int(math.ceil((max(y1,y2)+r)/STEP)))
    sub=grid[iy0:iy1+1,ix0:ix1+1]; xx=XX[0,ix0:ix1+1][None,:]; yy=YY[iy0:iy1+1,0][:,None]
    dx=x2-x1; dy=y2-y1; l2=dx*dx+dy*dy
    if l2<1e-9: mask=((xx-x1)**2+(yy-y1)**2)<=r*r
    else:
        t=np.clip(((xx-x1)*dx+(yy-y1)*dy)/l2,0,1); mask=((xx-(x1+t*dx))**2+(yy-(y1+t*dy))**2)<=r*r
    if net<0: sub[mask]=-1
    else: sub[mask]=np.where((sub[mask]==0)|(sub[mask]==net),net,-1)
for g in (occF,occB):
    g[:3,:]=-1; g[-3:,:]=-1; g[:,:3]=-1; g[:,-3:]=-1
padlist={}
for p in G['pads']:
    npth=(p.get('attr')==3); nid=netid.get(p['net'],-1) if (p.get('net') and not npth) else -1
    rt=0.40 if npth else 0.30
    for L,g in (('F',occF),('B',occB)):
        if npth or L in p['layers']: stamp_rect(g,p['x1'],p['y1'],p['x2'],p['y2'],nid,rt)
    if p.get('net') and not npth:
        for L in p['layers']:
            padlist.setdefault((p['net'],L),[]).append((p['x1'],p['y1'],p['x2'],p['y2']))
for t in G['tracks']:
    nid=netid.get(t['net'],-1); g=occF if t['layer']=='F' else occB
    stamp_seg(g,t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+0.3,nid)
for v in G['vias']:
    nid=netid.get(v['net'],-1)
    stamp_circle(occF,v['x'],v['y'],v['r']+0.3,nid); stamp_circle(occB,v['x'],v['y'],v['r']+0.3,nid)
via_pts={}
for v in G['vias']: via_pts.setdefault(v['net'],set()).add((round(v['x'],4),round(v['y'],4)))
def in_pad(net,L,x,y):
    for (x1,y1,x2,y2) in padlist.get((net,L),[]):
        if x1-1e-6<=x<=x2+1e-6 and y1-1e-6<=y<=y2+1e-6: return True
    return False
def seg_clear(net,L,x1,y1,x2,y2):
    nid=netid[net]; g=occF if L=='F' else occB
    dx=x2-x1; dy=y2-y1; d=math.hypot(dx,dy); ns=max(1,int(d/0.04))
    for k in range(ns+1):
        t=k/ns; x=x1+dx*t; y=y1+dy*t
        if in_pad(net,L,x,y): continue
        ix=int(round(x/STEP)); iy=int(round(y/STEP))
        if ix<0 or ix>=NX or iy<0 or iy>=NY: return False
        v=g[iy,ix]
        if v!=0 and v!=nid: return False
    return True
SKIP={'P6_TX_P','U4_RX','USB_DP','P3_RX_N','USB_VBUS_SENSE','EXT_SW','U59_SW','EXT_OVP','EXT_VBUS_FUSED','U59_BOOT'}
# build split segment list per net/layer
from collections import defaultdict
keypts=defaultdict(set)  # (net,L)-> set of points
segs=[]
for idx,t in enumerate(G['tracks']):
    net=t['net']; L=t['layer']; a=(round(t['x1'],4),round(t['y1'],4)); b=(round(t['x2'],4),round(t['y2'],4))
    segs.append({'net':net,'L':L,'a':a,'b':b,'w':round(t.get('w',0.2),4),'idx':idx})
    keypts[(net,L)].add(a); keypts[(net,L)].add(b)
for v in G['vias']:
    p=(round(v['x'],4),round(v['y'],4))
    for L in ('F','B'):
        if (v['net'],L) in keypts: keypts[(v['net'],L)].add(p)
for s in segs:
    net=s['net']; L=s['L']; a=s['a']; b=s['b']; ax,ay=a; bx,by=b
    dx=bx-ax; dy=by-ay; l2=dx*dx+dy*dy
    if l2<1e-12: continue
    extra=[]
    for p in keypts[(net,L)]:
        if p==a or p==b: continue
        px,py=p; t=((px-ax)*dx+(py-ay)*dy)/l2
        if 1e-6<t<1-1e-6:
            if math.hypot(px-(ax+t*dx),py-(ay+t*dy))<0.0025:
                extra.append((t,p))
    s['cuts']=sorted(extra)
# subedges per net/L
edges=defaultdict(list)
for s in segs:
    net=s['net']; L=s['L']; a=s['a']; b=s['b']; pts=[(0,a)]+s['cuts']+[(1,b)]
    for i in range(len(pts)-1):
        p1=pts[i][1]; p2=pts[i+1][1]
        if p1==p2: continue
        edges[(net,L)].append({'u':p1,'v':p2,'w':s['w']})
# graph build per net/L, simplify each connected component/chains
new_segs=[]; changed_old=set(); total_old=0; total_new=0; simplified_chains=0
for (net,L),elist in edges.items():
    adj=defaultdict(list)
    for ei,e in enumerate(elist):
        adj[e['u']].append((e['v'],e['w'])); adj[e['v']].append((e['u'],e['w']))
        total_old+=1
    # fixed nodes
    fixed=set()
    vias=via_pts.get(net,set())
    for p in adj:
        deg=len(adj[p]); ws=set(w for _,w in adj[p])
        if deg!=2 or len(ws)>1 or p in vias or in_pad(net,L,p[0],p[1]): fixed.add(p)
    # edge lookup used
    used=set()
    def eid(p,q,w): return (p,q,w) if p<=q else (q,p,w)
    for st in list(fixed):
        for nxt,w in adj[st]:
            k=eid(st,nxt,w)
            if k in used: continue
            # follow chain
            chain=[st,nxt]; ws=[w]; used.add(k)
            cur=nxt; prev=st
            while cur not in fixed:
                nbs=[(q,ww) for q,ww in adj[cur] if not (q==prev and ww==ws[-1])]
                if len(nbs)!=1:
                    break
                q,ww=nbs[0]; kk=eid(cur,q,ww)
                if kk in used: break
                used.add(kk); chain.append(q); ws.append(ww); prev,cur=cur,q
            if len(chain)==2 or net in SKIP:
                for i in range(len(chain)-1):
                    x,y=chain[i],chain[i+1]; new_segs.append((net,L,x[0],x[1],y[0],y[1],ws[0])); total_new+=1
                continue
            # simplify chain greedy, keep same width all (fixed ensures)
            simp=[chain[0]]; i=0; k=len(chain)-1
            while i<k:
                chosen=i+1
                for j in range(k,i+1,-1):
                    if seg_clear(net,L,chain[i][0],chain[i][1],chain[j][0],chain[j][1]):
                        chosen=j; break
                simp.append(chain[chosen]); i=chosen
            if len(simp)==len(chain):
                # might still collinear same -> keep original
                for x,y in zip(chain[:-1],chain[1:]): new_segs.append((net,L,x[0],x[1],y[0],y[1],ws[0])); total_new+=1
            else:
                simplified_chains+=1
                for x,y in zip(simp[:-1],simp[1:]): new_segs.append((net,L,x[0],x[1],y[0],y[1],ws[0])); total_new+=1
    # leftover edges (cycles or unvisited) keep
    for p in adj:
        for q,w in adj[p]:
            k=eid(p,q,w)
            if k not in used:
                used.add(k); new_segs.append((net,L,p[0],p[1],q[0],q[1],w)); total_new+=1

print('old subedges',total_old,'new',total_new,'simplified chains',simplified_chains,'out segs',len(new_segs))
# apply to board: remove all non-via tracks, add new_segs
b=pcbnew.LoadBoard('/work/audit/V44_place07_cand2.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
ALL=list(b.GetTracks()); nr=0
for t in ALL:
    if isinstance(t,pcbnew.PCB_VIA): continue
    b.Remove(t); nr+=1
print('removed tracks',nr)
for net,L,x1,y1,x2,y2,w in new_segs:
    n=b.FindNet(net)
    if n is None: print('MISSING NET',net); continue
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(max(w,0.2))); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(n); b.Add(t)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/audit/V44_place07_smooth.kicad_pcb'); print('saved place07_smooth')
