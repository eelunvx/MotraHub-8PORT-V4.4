import json, math, heapq, re, time, sys, os
import numpy as np
G=json.load(open('audit/V44_place04c_full.json'))
DRC=json.load(open('audit/V44_place04c_drc.json'))
STEP=0.10; NX=int(round(160/STEP))+1; NY=int(round(130/STEP))+1; N=NX*NY
XX=(np.arange(NX,dtype=np.float32)*STEP)[None,:]
YY=(np.arange(NY,dtype=np.float32)*STEP)[:,None]
# --- parse edges from DRC ---
edges=[]
for x in DRC.get('unconnected_items',[]):
    its=x.get('items',[])
    if len(its)!=2: continue
    info=[]
    for it in its:
        d=it.get('description',''); pos=it.get('pos',{})
        m=re.search(r'\[([^\]]+)\]',d)
        if not m: continue
        net=m.group(1)
        if d.startswith('Pad') or d.startswith('PTH pad'):
            typ='pad'; lay='both' if d.startswith('PTH') else ('F' if 'on F.Cu' in d else ('B' if 'on B.Cu' in d else 'F'))
        elif d.startswith('Track'):
            typ='track'; lay='F' if 'on F.Cu' in d else 'B'
        elif d.startswith('Via'):
            typ='via'; lay='both'
        else:
            typ='other'; lay='F'
        info.append({'typ':typ,'lay':lay,'x':float(pos.get('x',0)),'y':float(pos.get('y',0)),'net':net,'desc':d})
    if len(info)==2 and info[0]['net']==info[1]['net']:
        edges.append({'net':info[0]['net'],'a':info[0],'b':info[1]})
# net ids
names=set()
for p in G['pads']:
    if p['net']: names.add(p['net'])
for t in G['tracks']: names.add(t['net'])
for v in G['vias']: names.add(v['net'])
for e in edges: names.add(e['net'])
netid={n:i+1 for i,n in enumerate(sorted(names))}
print('nets',len(netid),'edges',len(edges),flush=True)
# --- grids ---
occF=np.zeros((NY,NX),dtype=np.int32); occB=np.zeros((NY,NX),dtype=np.int32)
occV=np.zeros((NY,NX),dtype=np.int32); padVB=np.zeros((NY,NX),dtype=bool)
def stamp_rect(grid,x1,y1,x2,y2,net,r):
    ix0=max(0,int(math.floor((x1-r)/STEP))); ix1=min(NX-1,int(math.ceil((x2+r)/STEP)))
    iy0=max(0,int(math.floor((y1-r)/STEP))); iy1=min(NY-1,int(math.ceil((y2+r)/STEP)))
    if ix0>ix1 or iy0>iy1: return
    sub=grid[iy0:iy1+1,ix0:ix1+1]
    xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=(xx>=x1-r)&(xx<=x2+r)&(yy[:,None]>=y1-r)&(yy[:,None]<=y2+r)
    if not mask.any(): return
    if net<0: sub[mask]=-1
    else:
        new=np.where((sub==0)|(sub==net),net,-1)
        sub[mask]=new[mask]
def stamp_circle(grid,x,y,r,net):
    ix0=max(0,int(math.floor((x-r)/STEP))); ix1=min(NX-1,int(math.ceil((x+r)/STEP)))
    iy0=max(0,int(math.floor((y-r)/STEP))); iy1=min(NY-1,int(math.ceil((y+r)/STEP)))
    if ix0>ix1 or iy0>iy1: return
    sub=grid[iy0:iy1+1,ix0:ix1+1]
    xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=((xx[None,:]-x)**2+(yy[:,None]-y)**2)<=r*r
    if not mask.any(): return
    if net<0: sub[mask]=-1
    else:
        new=np.where((sub==0)|(sub==net),net,-1)
        sub[mask]=new[mask]
def stamp_seg(grid,x1,y1,x2,y2,r,net):
    ix0=max(0,int(math.floor((min(x1,x2)-r)/STEP))); ix1=min(NX-1,int(math.ceil((max(x1,x2)+r)/STEP)))
    iy0=max(0,int(math.floor((min(y1,y2)-r)/STEP))); iy1=min(NY-1,int(math.ceil((max(y1,y2)+r)/STEP)))
    if ix0>ix1 or iy0>iy1: return
    sub=grid[iy0:iy1+1,ix0:ix1+1]
    xx=XX[0,ix0:ix1+1][None,:]; yy=YY[iy0:iy1+1,0][:,None]
    dx=x2-x1; dy=y2-y1; l2=dx*dx+dy*dy
    if l2<1e-9: mask=((xx-x1)**2+(yy-y1)**2)<=r*r
    else:
        t=np.clip(((xx-x1)*dx+(yy-y1)*dy)/l2,0,1)
        mask=((xx-(x1+t*dx))**2+(yy-(y1+t*dy))**2)<=r*r
    if not mask.any(): return
    if net<0: sub[mask]=-1
    else:
        new=np.where((sub==0)|(sub==net),net,-1)
        sub[mask]=new[mask]
# board edge (track center 0.6 clearance, grid 3 cells=0.75 conservative)
for g in (occF,occB):
    g[:3,:]=-1; g[-3:,:]=-1; g[:,:3]=-1; g[:,-3:]=-1
# pads (attr 3 = NPTH hole: larger keepout for track hole clearance 0.25 and via hole clearance)
for p in G['pads']:
    npth = (p.get('attr')==3)
    nid=netid.get(p['net'],-1) if (p['net'] and not npth) else -1
    layers=p['layers']
    rt = 0.40 if npth else 0.30
    rv = 0.60 if npth else 0.50
    rp = 0.60 if npth else 0.35
    for L,g in (('F',occF),('B',occB)):
        if npth or L in layers:
            stamp_rect(g,p['x1'],p['y1'],p['x2'],p['y2'],nid,rt)
            if os.environ.get('DEBUG_CELL') and g[592,13]==-1: print('pad made -1',p['ref'],p['num'],repr(p['net']),'nid',nid, 'L',L,flush=True)
    stamp_rect(occV,p['x1'],p['y1'],p['x2'],p['y2'],nid,rv)
if os.environ.get('DEBUG_CELL'): print('after pads cell',occF[592,13],flush=True)
# padVB bool grid (via center must stay outside all pads by 0.35; NPTH 0.6)
padVB=np.zeros((NY,NX),dtype=bool)
for p in G['pads']:
    r=0.60 if p.get('attr')==3 else 0.35
    ix0=max(0,int(math.floor((p['x1']-r)/STEP))); ix1=min(NX-1,int(math.ceil((p['x2']+r)/STEP)))
    iy0=max(0,int(math.floor((p['y1']-r)/STEP))); iy1=min(NY-1,int(math.ceil((p['y2']+r)/STEP)))
    xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=(xx>=p['x1']-r)&(xx<=p['x2']+r)&(yy[:,None]>=p['y1']-r)&(yy[:,None]<=p['y2']+r)
    padVB[iy0:iy1+1,ix0:ix1+1] |= mask
if os.environ.get('DEBUG_CELL'): print('after padVB cell',occF[592,13],flush=True)
# existing tracks
for t in G['tracks']:
    nid=netid.get(t['net'],-1)
    g=occF if t['layer']=='F' else occB
    stamp_seg(g,t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+0.3,nid)
    stamp_seg(occV,t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+0.5,nid)
# existing vias (block all via placement within 0.8; stamp track blocks 0.6)
for v in G['vias']:
    nid=netid.get(v['net'],-1)
    stamp_circle(occF,v['x'],v['y'],v['r']+0.3,nid)
    stamp_circle(occB,v['x'],v['y'],v['r']+0.3,nid)
    stamp_circle(occV,v['x'],v['y'],v['r']+0.3+0.2+0.3,-1)
if os.environ.get('DEBUG_CELL'): print('after tracks/vias cell',occF[592,13],flush=True)
print('grids ready',flush=True)

pads=G['pads']
def find_pad(ep):
    best=None; bd=1e9
    for p in pads:
        if p['net']!=ep['net']: continue
        d=math.hypot(p['x']-ep['x'],p['y']-ep['y'])
        if d<bd: bd=d; best=p
    return best if bd<0.8 else None
def stub_clear(nid,L,x1,y1,x2,y2):
    g=occF if L=='F' else occB
    d=math.hypot(x2-x1,y2-y1)
    ns=max(1,int(d/0.10))
    for k in range(ns+1):
        t=k/ns; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        ix=int(round(x/STEP)); iy=int(round(y/STEP))
        if ix<0 or ix>=NX or iy<0 or iy>=NY: return False
        v=g[iy,ix]
        if v!=0 and v!=nid: return False
    return True

# --- pre-fanout: escape stubs straight outward from IC pads that are endpoints of DRC edges ---
pad_ep_keys=set()
for e in edges:
    for ep in (e['a'],e['b']):
        if ep['typ']=='pad':
            p0=find_pad(ep)
            if p0 is not None: pad_ep_keys.add((p0['ref'],p0['num']))
pad_by_key={}
for p in G['pads']: pad_by_key[(p['ref'],p['num'])]=p
# component centers (mean of pads)
comp_pts={}
for p in G['pads']:
    if not p['ref'].startswith('J'):
        comp_pts.setdefault(p['ref'],[]).append((p['x'],p['y']))
comp_ctr={r:(sum(a for a,b in pts)/len(pts),sum(b for a,b in pts)/len(pts)) for r,pts in comp_pts.items()}
pre_routes=[]
pre_tip={}
def stub_cells_ok(nid,L,x1,y1,x2,y2):
    g=occF if L=='F' else occB
    d=math.hypot(x2-x1,y2-y1); ns=max(1,int(d/0.05))
    for k in range(ns+1):
        t=k/ns; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        ix=int(round(x/STEP)); iy=int(round(y/STEP))
        if ix<0 or ix>=NX or iy<0 or iy>=NY: return False
        v=g[iy,ix]
        if v!=0 and v!=nid: return False
    return True
for (ref,num) in sorted(pad_ep_keys):
    p=pad_by_key.get((ref,num))
    if p is None or ref.startswith('J') or not p.get('net'): continue
    nid=netid.get(p['net'],-1)
    if nid<0: continue
    cxr,cyr=comp_ctr.get(ref,(p['x'],p['y']))
    w=p['x2']-p['x1']; h=p['y2']-p['y1']
    dx=dy=0
    vx=p['x']-cxr; vy=p['y']-cyr
    if abs(vx)<0.02 and abs(vy)<0.02:
        continue
    if abs(vx)>=abs(vy):
        dx=1 if vx>0 else -1
    else:
        dy=1 if vy>0 else -1
    half=(w if dx else h)/2.0
    # choose longest clear stub from pad center, from 0.75 beyond pad edge down to 0.35
    chosen=None
    for ext in (0.75,0.65,0.55,0.45,0.35):
        ex=p['x']+dx*(half+ext); ey=p['y']+dy*(half+ext)
        if not stub_cells_ok(nid,'F',p['x'],p['y'],ex,ey): continue
        # verify clearance against already-added pre stubs: occupancy already stamped
        chosen=(ex,ey); break
    if chosen is not None:
        ex,ey=chosen
        pre_tip[(ref,num)]=(ex,ey)
        pre_routes.append({'net':p['net'],'layer':'F','x1':p['x'],'y1':p['y'],'x2':ex,'y2':ey,'w':0.2})
        stamp_seg(occF,p['x'],p['y'],ex,ey,0.4,nid)
        stamp_seg(occV,p['x'],p['y'],ex,ey,0.6,nid)
print('prefanout stubs',len(pre_routes),flush=True)
# block routing through IC body interiors (prevents A* returning through pad slot / via under package)
for ref in []:
    pp=[p for p in G['pads'] if p['ref']==ref]
    if len(pp)<8: continue
    xs=[p['x'] for p in pp]; ys=[p['y'] for p in pp]
    x1,y1,x2,y2=min(xs)+0.65,min(ys)+0.65,max(xs)-0.65,max(ys)-0.65
    if x2<=x1 or y2<=y1: continue
    for g in (occF,occB):
        ix0=max(0,int(math.floor(x1/STEP))); ix1=min(NX-1,int(math.ceil(x2/STEP)))
        iy0=max(0,int(math.floor(y1/STEP))); iy1=min(NY-1,int(math.ceil(y2/STEP)))
        g[iy0:iy1+1,ix0:ix1+1]=-2

# --- endpoint access ---
pads=G['pads']
def find_pad(ep):
    best=None; bd=1e9
    for p in pads:
        if p['net']!=ep['net']: continue
        d=math.hypot(p['x']-ep['x'],p['y']-ep['y'])
        if d<bd: bd=d; best=p
    return best if bd<0.8 else None

def stub_clear(nid,L,x1,y1,x2,y2):
    g=occF if L=='F' else occB
    d=math.hypot(x2-x1,y2-y1)
    ns=max(1,int(d/0.10))
    for k in range(ns+1):
        t=k/ns; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        ix=int(round(x/STEP)); iy=int(round(y/STEP))
        if ix<0 or ix>=NX or iy<0 or iy>=NY: return False
        v=g[iy,ix]
        if v!=0 and v!=nid: return False
    return True

def access_cells(ep, nid):
    typ=ep['typ']; out=[]
    if typ=='pad':
        p=find_pad(ep)
        if p is None:
            if os.environ.get('DEBUG_NET'): print('DBG nopad',ep)
            return []
        layers=p['layers'] if p['layers'] else ['F']
        tip=pre_tip.get((p['ref'],p['num']))
        if tip is not None and p['ref'].startswith('U'):
            tx,ty=tip
            for L in layers:
                g=occF if L=='F' else occB
                cand=[]
                ix0=max(0,int(math.floor((tx-0.35)/STEP))); ix1=min(NX-1,int(math.ceil((tx+0.35)/STEP)))
                iy0=max(0,int(math.floor((ty-0.35)/STEP))); iy1=min(NY-1,int(math.ceil((ty+0.35)/STEP)))
                for iy in range(iy0,iy1+1):
                    for ix in range(ix0,ix1+1):
                        x=ix*STEP; y=iy*STEP; d=math.hypot(x-tx,y-ty)
                        if d>0.35: continue
                        if g[iy,ix]!=0 and g[iy,ix]!=nid: continue
                        if not stub_clear(nid,L,tx,ty,x,y): continue
                        cand.append((d,ix,iy))
                cand.sort()
                for d,ix,iy in cand[:16]: out.append((L,ix,iy,d+0.8))
            return out
        cx,cy=p['x'],p['y']
        for L in layers:
            g=occF if L=='F' else occB
            found=[]
            for RAD in (1.0, 1.8, 2.8):
                cand=[]
                ix0=max(0,int(math.floor((cx-RAD)/STEP))); ix1=min(NX-1,int(math.ceil((cx+RAD)/STEP)))
                iy0=max(0,int(math.floor((cy-RAD)/STEP))); iy1=min(NY-1,int(math.ceil((cy+RAD)/STEP)))
                for iy in range(iy0,iy1+1):
                    for ix in range(ix0,ix1+1):
                        x=ix*STEP; y=iy*STEP; d=math.hypot(x-cx,y-cy)
                        if d>RAD: continue
                        if g[iy,ix]!=0 and g[iy,ix]!=nid: continue
                        if not stub_clear(nid,L,cx,cy,x,y): continue
                        cand.append((d,ix,iy))
                if cand:
                    cand.sort()
                    found=cand[:28]
                    break
            for d,ix,iy in found: out.append((L,ix,iy,d))
    else:
        layers=['F','B'] if ep['lay']=='both' else [ep['lay']]
        cx,cy=ep['x'],ep['y']
        for L in layers:
            g=occF if L=='F' else occB
            cand=[]
            iy0=max(0,int(math.floor((cy-1.1)/STEP))); iy1=min(NY-1,int(math.ceil((cy+1.1)/STEP)))
            ix0=max(0,int(math.floor((cx-1.1)/STEP))); ix1=min(NX-1,int(math.ceil((cx+1.1)/STEP)))
            for iy in range(iy0,iy1+1):
                for ix in range(ix0,ix1+1):
                    x=ix*STEP; y=iy*STEP; d=math.hypot(x-cx,y-cy)
                    if d>1.1: continue
                    if g[iy,ix]!=0 and g[iy,ix]!=nid: continue
                    if not stub_clear(nid,L,cx,cy,x,y): continue
                    cand.append((d,ix,iy))
            cand.sort()
            for d,ix,iy in cand[:24]: out.append((L,ix,iy,d))
    if not out and os.environ.get('DEBUG_NET'):
        pp=find_pad(ep) if typ=='pad' else None
        print('DBG access_empty',ep.get('typ'),ep.get('x'),ep.get('y'),'pad',pp and (pp['x'],pp['y'],pp['layers'],pp['net']),'nid',nid,flush=True)
        if pp:
            ix=int(round(pp['x']/STEP)); iy=int(round(pp['y']/STEP))
            print('  center grid',ix,iy,'vals',occF[iy,ix],occB[iy,ix],'nbhd',occF[iy-2:iy+3,ix-2:ix+3].tolist(),flush=True)
    return out

def node_id(l,ix,iy): return (0 if l=='F' else 1)*N + iy*NX + ix
def decode(nid):
    l=0 if nid<N else 1; r=nid-l*N; iy,ix=divmod(r,NX); return ('F' if l==0 else 'B'),ix,iy

DIRS=[(1,0,1.0),(-1,0,1.0),(0,1,1.0),(0,-1,1.0),(1,1,1.41421356),(1,-1,1.41421356),(-1,1,1.41421356),(-1,-1,1.41421356)]
VIA_COST=14.0

def route_one(epA,epB,net,nid):
    src=access_cells(epA,nid); tgt=access_cells(epB,nid)
    if not src or not tgt: return None,'access'
    tset=set(); tminx=99999;tmaxx=-1;tminy=99999;tmaxy=-1
    for L,ix,iy,d in tgt:
        n=node_id(L,ix,iy); tset.add(n)
        if ix<tminx:tminx=ix
        if ix>tmaxx:tmaxx=ix
        if iy<tminy:tminy=iy
        if iy>tmaxy:tmaxy=iy
    def h(ix,iy):
        dx=0 if tminx<=ix<=tmaxx else min(abs(ix-tminx),abs(ix-tmaxx))
        dy=0 if tminy<=iy<=tmaxy else min(abs(iy-tminy),abs(iy-tmaxy))
        return max(dx,dy)+0.41421356*min(dx,dy)
    gscore={}; parent={}; heap=[]
    for L,ix,iy,d in src:
        n=node_id(L,ix,iy)
        c=d/STEP*0.5
        if c<gscore.get(n,1e9):
            gscore[n]=c; parent[n]=-1; heapq.heappush(heap,(c+h(ix,iy),c,n))
    goal=None; pops=0; POPLIM=int(os.environ.get('POPLIM','600000')); dbg=os.environ.get('DEBUG_NET')
    while heap:
        if pops>=POPLIM: break
        pops+=1
        f,c,n=heapq.heappop(heap)
        if c>gscore.get(n,1e9)+1e-9: continue
        if n in tset: goal=n; break
        L,ix,iy=decode(n); isF=(L=='F'); gl=occF if isF else occB; go=occB if isF else occF
        # orthogonal/diagonal moves
        for dx,dy,sc in DIRS:
            jx=ix+dx; jy=iy+dy
            if jx<0 or jx>=NX or jy<0 or jy>=NY: continue
            v=gl[jy,jx]
            if v!=0 and v!=nid: continue
            if dx!=0 and dy!=0:
                v1=gl[iy,jx]; v2=gl[jy,ix]
                if (v1!=0 and v1!=nid) or (v2!=0 and v2!=nid): continue
            nn=node_id(L,jx,jy); nc=c+sc
            if nc<gscore.get(nn,1e9)-1e-9:
                gscore[nn]=nc; parent[nn]=n; heapq.heappush(heap,(nc+h(jx,jy),nc,nn))
        # via transition
        if not padVB[iy,ix]:
            vv=occV[iy,ix]
            x=ix*STEP; y=iy*STEP
            if (vv==0 or vv==nid) and 0.82<=x<=159.18 and 0.82<=y<=129.18:
                ov=go[jy,jx] if False else None
                # check other layer track allowed at cell
                v_other=go[iy,ix]
                if v_other==0 or v_other==nid:
                    nn=node_id('B' if isF else 'F',ix,iy); nc=c+VIA_COST
                    if nc<gscore.get(nn,1e9)-1e-9:
                        gscore[nn]=nc; parent[nn]=n; heapq.heappush(heap,(nc+h(ix,iy),nc,nn))
    if goal is None:
        if dbg:
            print('DBG nopath',net,'pops',pops,'heap',len(heap),'visited',len(gscore),'src',len(src),'tgt',len(tgt),'tgtbox',tminx,tmaxx,tminy,tmaxy,'srcsample',src[:3],'tgtsample',tgt[:3],flush=True)
        if os.environ.get('DEBUG_NET'): print('DBG fail src',len(src),'tgt',len(tgt),'pops',pops,'heap',len(heap),'src0',src[:3],'tgt0',tgt[:3],flush=True)
        return None,'nopath'
    nodes=[]; n=goal
    while n!=-1:
        L,ix,iy=decode(n); nodes.append((L,ix,iy)); n=parent[n]
    nodes.reverse()
    # build segments/vias
    segs=[]; vias=[]
    # layer runs
    k=0
    while k<len(nodes):
        L=nodes[k][0]; j=k
        while j+1<len(nodes) and nodes[j+1][0]==L: j+=1
        pts=[(nodes[t][1]*STEP,nodes[t][2]*STEP) for t in range(k,j+1)]
        # simplify same direction runs
        runs=[]
        a=0
        while a<len(pts)-1:
            dx=round((pts[a+1][0]-pts[a][0])/STEP); dy=round((pts[a+1][1]-pts[a][1])/STEP)
            b=a+1
            while b<len(pts)-1:
                dx2=round((pts[b+1][0]-pts[b][0])/STEP); dy2=round((pts[b+1][1]-pts[b][1])/STEP)
                if dx2==dx and dy2==dy: b+=1
                else: break
            runs.append((pts[a][0],pts[a][1],pts[b][0],pts[b][1]))
            a=b
        for x1,y1,x2,y2 in runs:
            if abs(x1-x2)>1e-9 or abs(y1-y2)>1e-9: segs.append((L,x1,y1,x2,y2,0.2))
        k=j+1
    # close gaps between route start/end cells and pre-fanout stub tips
    def close_tip(ep, node, at_start):
        if ep.get('typ')!='pad': return
        pp=find_pad(ep)
        if pp is None: return
        tip=pre_tip.get((pp['ref'],pp['num']))
        if tip is None: return
        tx,ty=tip; cx,cy=node[1]*STEP,node[2]*STEP
        if math.hypot(cx-tx,cy-ty)<0.02: return
        L=node[0]
        if L not in (pp['layers'] or ['F']): return
        if at_start: segs.insert(0,(L,tx,ty,cx,cy,0.20))
        else: segs.append((L,cx,cy,tx,ty,0.20))
    def has_tip(ep):
        if ep.get('typ')!='pad': return False
        pp=find_pad(ep)
        return pp is not None and pre_tip.get((pp['ref'],pp['num'])) is not None
    tipA=has_tip(epA); tipB=has_tip(epB)
    close_tip(epA,nodes[0],True)
    close_tip(epB,nodes[-1],False)
    # layer-change vias
    for i in range(1,len(nodes)):
        if nodes[i][0]!=nodes[i-1][0]:
            vias.append((nodes[i][1]*STEP,nodes[i][2]*STEP))
    # stubs to exact endpoint points (skip pad endpoints already joined to their pre-fanout tip)
    if nodes:
        L0,ix0,iy0=nodes[0]; x0,y0=ix0*STEP,iy0*STEP
        if (not tipA) and math.hypot(epA['x']-x0,epA['y']-y0)>0.004:
            segs.append((L0,epA['x'],epA['y'],x0,y0,0.2))
        L1,ix1,iy1=nodes[-1]; x1,y1=ix1*STEP,iy1*STEP
        if (not tipB) and math.hypot(epB['x']-x1,epB['y']-y1)>0.004:
            segs.append((L1,x1,y1,epB['x'],epB['y'],0.2))
    return (segs,vias),'ok'

def apply_route(segs,vias,nid):
    for L,x1,y1,x2,y2,w in segs:
        g=occF if L=='F' else occB
        stamp_seg(g,x1,y1,x2,y2,0.4,nid)
        stamp_seg(occV,x1,y1,x2,y2,0.6,nid)
    for x,y in vias:
        stamp_circle(occF,x,y,0.6,nid)
        stamp_circle(occB,x,y,0.6,nid)
        stamp_circle(occV,x,y,0.8,-1)

# --- order edges: local short first, then diff pairs, UART, LED buses, USB, rest ---
u1nets=set(p['net'] for p in G['pads'] if p['ref']=='U1' and p.get('net'))
PRIO_NETS=[x.strip() for x in os.environ.get('PRIO_NETS','').split(',') if x.strip()]
prio_map={n:i for i,n in enumerate(PRIO_NETS)}
def cat(e):
    net=e['net']; refs=(e['a'].get('ref',''),e['b'].get('ref',''))
    if net in prio_map: return -1
    if net in u1nets: return 1
    if re.match(r'^P\d_(TX|RX)',net): return 2
    if re.match(r'^U\d_(RX|TX)$',net): return 3
    if net.startswith('LED') and not re.match(r'^LED\d+_A$',net): return 4
    if net.startswith('USB'): return 5
    if re.search(r'^(P\d_)?(OVP|ILIM|DVDT|SHDN)$',net) or net.startswith('EXT_'): return 7
    if any(r.startswith('U') or r.startswith('J') for r in refs): return 6
    return 8
for e in edges:
    e['len']=math.hypot(e['a']['x']-e['b']['x'],e['a']['y']-e['b']['y'])
    e['cat']=cat(e)
edges.sort(key=lambda e:(e['cat'],prio_map.get(e['net'],0),e['len'],e['net']))
# optional limit for test
limit=int(os.environ.get('LIMIT','0'))
dbgnet=os.environ.get('DEBUG_NET')
if dbgnet: edges=[e for e in edges if e['net']==dbgnet]
onlynets=[x.strip() for x in os.environ.get('ONLY_NETS','').split(',') if x.strip()]
if onlynets: edges=[e for e in edges if e['net'] in onlynets]
if os.environ.get('SHOW_ORDER'): print([(e['net'],e['a'].get('ref'),e['a'].get('num'),e['b'].get('ref'),round(math.hypot(e['a']['x']-e['b']['x'],e['a']['y']-e['b']['y']),1)) for e in edges])
if limit>0: edges=edges[:limit]
out_tracks=[dict(x) for x in pre_routes]; out_vias=[]; fails=[]
t0=time.time()
for idx,e in enumerate(edges):
    net=e['net']; nid=netid[net]
    res,status=route_one(e['a'],e['b'],net,nid)
    if res is None:
        fails.append((net,status,e['a']['x'],e['a']['y'],e['b']['x'],e['b']['y']))
        print('FAIL',idx,net,status,e['a']['desc'][:40],'->',e['b']['desc'][:40],flush=True)
        continue
    segs,vias=res
    for L,x1,y1,x2,y2,w in segs: out_tracks.append({'net':net,'layer':L,'x1':round(x1,4),'y1':round(y1,4),'x2':round(x2,4),'y2':round(y2,4),'w':w})
    for x,y in vias: out_vias.append({'net':net,'x':round(x,4),'y':round(y,4)})
    apply_route(segs,vias,nid)
    if (idx+1)%10==0 or idx==len(edges)-1:
        print(f'{idx+1}/{len(edges)} tracks={len(out_tracks)} vias={len(out_vias)} fails={len(fails)} t={time.time()-t0:.1f}s',flush=True)
print('DONE tracks',len(out_tracks),'vias',len(out_vias),'fails',len(fails))
json.dump({'tracks':out_tracks,'vias':out_vias,'fails':fails},open('audit/V44_place05_routes.json','w'))
