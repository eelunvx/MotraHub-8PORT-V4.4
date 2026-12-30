import json, math, heapq, sys, os
import numpy as np
G=json.load(open(sys.argv[1])); JOBS=json.load(open(sys.argv[2])); OUT=sys.argv[3]
STEP=0.10; NX=1601; NY=1301; N=NX*NY
XX=(np.arange(NX,dtype=np.float32)*STEP)[None,:]; YY=(np.arange(NY,dtype=np.float32)*STEP)[:,None]
names=set()
for p in G['pads']:
    if p.get('net'): names.add(p['net'])
for t in G['tracks']: names.add(t['net'])
for v in G['vias']: names.add(v['net'])
netid={n:i+1 for i,n in enumerate(sorted(names))}
occF=np.zeros((NY,NX),dtype=np.int32); occB=np.zeros((NY,NX),dtype=np.int32); occV=np.zeros((NY,NX),dtype=np.int32); padVB=np.zeros((NY,NX),dtype=bool)
def stamp_rect(grid,x1,y1,x2,y2,net,r,block=False):
    ix0=max(0,int(math.floor((x1-r)/STEP))); ix1=min(NX-1,int(math.ceil((x2+r)/STEP)))
    iy0=max(0,int(math.floor((y1-r)/STEP))); iy1=min(NY-1,int(math.ceil((y2+r)/STEP)))
    sub=grid[iy0:iy1+1,ix0:ix1+1]
    xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=(xx>=x1-r)&(xx<=x2+r)&(yy[:,None]>=y1-r)&(yy[:,None]<=y2+r)
    if block: sub[mask]=True
    elif net<0: sub[mask]=-1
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
for p in G['pads']:
    npth=(p.get('attr')==3); nid=netid.get(p['net'],-1) if (p.get('net') and not npth) else -1
    rt=0.40 if npth else 0.30; rv=0.60 if npth else 0.50; rp=0.60 if npth else 0.35
    for L,g in (('F',occF),('B',occB)):
        if npth or L in p['layers']: stamp_rect(g,p['x1'],p['y1'],p['x2'],p['y2'],nid,rt)
    stamp_rect(occV,p['x1'],p['y1'],p['x2'],p['y2'],nid,rv)
    ix0=max(0,int(math.floor((p['x1']-rp)/STEP))); ix1=min(NX-1,int(math.ceil((p['x2']+rp)/STEP)))
    iy0=max(0,int(math.floor((p['y1']-rp)/STEP))); iy1=min(NY-1,int(math.ceil((p['y2']+rp)/STEP)))
    xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    padVB[iy0:iy1+1,ix0:ix1+1] |= (xx>=p['x1']-rp)&(xx<=p['x2']+rp)&(yy[:,None]>=p['y1']-rp)&(yy[:,None]<=p['y2']+rp)
for t in G['tracks']:
    nid=netid.get(t['net'],-1); g=occF if t['layer']=='F' else occB
    stamp_seg(g,t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+0.3,nid)
    stamp_seg(occV,t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+0.5,nid)
for v in G['vias']:
    nid=netid.get(v['net'],-1)
    stamp_circle(occF,v['x'],v['y'],v['r']+0.3,nid); stamp_circle(occB,v['x'],v['y'],v['r']+0.3,nid)
    stamp_circle(occV,v['x'],v['y'],v['r']+0.5,-1)
def stub_clear(nid,L,x1,y1,x2,y2):
    g=occF if L=='F' else occB; d=math.hypot(x2-x1,y2-y1); ns=max(1,int(d/0.05))
    for k in range(ns+1):
        t=k/ns; ix=int(round((x1+(x2-x1)*t)/STEP)); iy=int(round((y1+(y2-y1)*t)/STEP))
        if ix<0 or ix>=NX or iy<0 or iy>=NY: return False
        v=g[iy,ix]
        if v!=0 and v!=nid: return False
    return True
if os.environ.get('DEBUG_POCKET'):
    from collections import deque
    nid=netid[JOBS[0]['net']]; sx,sy=JOBS[0]['start']; ix0=int(round(sx/STEP)); iy0=int(round(sy/STEP))
    for L,g in (('F',occF),('B',occB)):
        if g[iy0,ix0] not in (0,nid): print('POCKET',L,'start blocked',g[iy0,ix0]); continue
        seen={(ix0,iy0)}; q=deque([(ix0,iy0)])
        while q:
            ix,iy=q.popleft()
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                jx,jy=ix+dx,iy+dy
                if 0<=jx<NX and 0<=jy<NY:
                    v=g[jy,jx]
                    if (v==0 or v==nid) and (jx,jy) not in seen:
                        seen.add((jx,jy)); q.append((jx,jy))
        xs=[a for a,b in seen]; ys=[b for a,b in seen]
        print('POCKET',L,len(seen),'bbox',min(xs)*STEP,max(xs)*STEP,min(ys)*STEP,max(ys)*STEP)
        if L=='B':
            for gy in range(540,660,2):
                row=''
                for gx in range(680,840,2):
                    v=g[gy,gx]
                    if (gx,gy) in seen: c='*'
                    elif v==0: c='.'
                    elif v==nid: c='o'
                    else: c='#'
                    row+=c
                print(f'{gy*STEP:5.1f} '+row)
    sys.exit()
DIRS=[(1,0,1.0),(-1,0,1.0),(0,1,1.0),(0,-1,1.0),(1,1,1.41421356),(1,-1,1.41421356),(-1,1,1.41421356),(-1,-1,1.41421356)]
VIA_COST=float(os.environ.get('VIA_COST','14.0'))
def access(pt,nid,allowed,RAD=1.2,LIMIT=30):
    cx,cy=pt[0],pt[1]; out=[]
    for L in allowed:
        g=occF if L=='F' else occB; cand=[]
        ix0=max(0,int(math.floor((cx-RAD)/STEP))); ix1=min(NX-1,int(math.ceil((cx+RAD)/STEP)))
        iy0=max(0,int(math.floor((cy-RAD)/STEP))); iy1=min(NY-1,int(math.ceil((cy+RAD)/STEP)))
        for iy in range(iy0,iy1+1):
            for ix in range(ix0,ix1+1):
                x=ix*STEP; y=iy*STEP; d=math.hypot(x-cx,y-cy)
                if d>RAD: continue
                if d>0.02 and g[iy,ix]!=0 and g[iy,ix]!=nid: continue
                if not stub_clear(nid,L,cx,cy,x,y): continue
                cand.append((d,ix,iy))
        cand.sort()
        for d,ix,iy in cand[:LIMIT]: out.append((L,ix,iy,d))
    return out
def node_id(l,ix,iy): return (0 if l=='F' else 1)*N+iy*NX+ix
def decode(n):
    l=0 if n<N else 1; r=n-l*N; iy,ix=divmod(r,NX); return ('F' if l==0 else 'B'),ix,iy
def route(job):
    net=job['net']; nid=netid[net]
    src=access(job['start'],nid,job.get('sl',['F','B']),job.get('rad',1.2))
    tgt=access(job['end'],nid,job.get('el',['F','B']),job.get('rad',1.2))
    if not src or not tgt: print('PATCH access empty',net,job['start'],len(src),job['end'],len(tgt)); return None
    tset=set(); xs=[]; ys=[]
    for L,ix,iy,d in tgt: tset.add(node_id(L,ix,iy)); xs.append(ix); ys.append(iy)
    tminx,tmaxx,tminy,tmaxy=min(xs),max(xs),min(ys),max(ys)
    def h(ix,iy):
        dx=0 if tminx<=ix<=tmaxx else min(abs(ix-tminx),abs(ix-tmaxx)); dy=0 if tminy<=iy<=tmaxy else min(abs(iy-tminy),abs(iy-tmaxy))
        return max(dx,dy)+0.41421356*min(dx,dy)
    gscore={}; parent={}; heap=[]
    for L,ix,iy,d in src:
        n=node_id(L,ix,iy); c=d/STEP*0.5
        if c<gscore.get(n,1e9): gscore[n]=c; parent[n]=-1; heapq.heappush(heap,(c+h(ix,iy),c,n))
    POPLIM=job.get('poplim',600000); pops=0; goal=None
    while heap and pops<POPLIM:
        pops+=1; f,c,n=heapq.heappop(heap)
        if c>gscore.get(n,1e9)+1e-9: continue
        if n in tset: goal=n; break
        L,ix,iy=decode(n); isF=(L=='F'); gl=occF if isF else occB; go=occB if isF else occF
        for dx,dy,sc in DIRS:
            jx=ix+dx; jy=iy+dy
            if jx<0 or jx>=NX or jy<0 or jy>=NY: continue
            v=gl[jy,jx]
            if v!=0 and v!=nid: continue
            nn=node_id(L,jx,jy); nc=c+sc
            if nc<gscore.get(nn,1e9)-1e-9: gscore[nn]=nc; parent[nn]=n; heapq.heappush(heap,(nc+h(jx,jy),nc,nn))
        if not padVB[iy,ix] and (occV[iy,ix]==0 or occV[iy,ix]==nid):
            # exact via clearance for same-net routes: allow own net; for safety require all surrounding cells not padVB and occV okay
            ok=True
            for ox,oy in ((1,0),(-1,0),(0,1),(0,-1)):
                if padVB[iy+oy,ix+ox]: ok=False
            if ok:
                nn=node_id('B' if isF else 'F',ix,iy)
                if go[iy,ix]==0 or go[iy,ix]==nid:
                    nc=c+VIA_COST
                    if nc<gscore.get(nn,1e9)-1e-9: gscore[nn]=nc; parent[nn]=n; heapq.heappush(heap,(nc+h(ix,iy),nc,nn))
    if goal is None: print('PATCH nopath',net,'pops',pops); return None
    nodes=[]; n=goal
    while n!=-1: nodes.append(decode(n)); n=parent[n]
    nodes.reverse()
    segs=[]; vias=[]
    # exact start/end attachment to first/last cell
    L0,ix0,iy0=nodes[0]; x0,y0=ix0*STEP,iy0*STEP
    if math.hypot(job['start'][0]-x0,job['start'][1]-y0)>0.015: segs.append((L0,job['start'][0],job['start'][1],x0,y0,0.2))
    L1,ix1,iy1=nodes[-1]; x1,y1=ix1*STEP,iy1*STEP
    if math.hypot(job['end'][0]-x1,job['end'][1]-y1)>0.015: segs.append((L1,x1,y1,job['end'][0],job['end'][1],0.2))
    k=0
    while k<len(nodes):
        L=nodes[k][0]; j=k
        while j+1<len(nodes) and nodes[j+1][0]==L: j+=1
        pts=[(nodes[t][1]*STEP,nodes[t][2]*STEP) for t in range(k,j+1)]
        a=0
        while a<len(pts)-1:
            dx=round((pts[a+1][0]-pts[a][0])/STEP); dy=round((pts[a+1][1]-pts[a][1])/STEP); b2=a+1
            while b2<len(pts)-1:
                dx2=round((pts[b2+1][0]-pts[b2][0])/STEP); dy2=round((pts[b2+1][1]-pts[b2][1])/STEP)
                if dx2==dx and dy2==dy: b2+=1
                else: break
            if abs(pts[a][0]-pts[b2][0])>1e-9 or abs(pts[a][1]-pts[b2][1])>1e-9: segs.append((L,pts[a][0],pts[a][1],pts[b2][0],pts[b2][1],0.2))
            a=b2
        k=j+1
    for i in range(1,len(nodes)):
        if nodes[i][0]!=nodes[i-1][0]: vias.append((nodes[i][1]*STEP,nodes[i][2]*STEP))
    print('PATCH ok',net,'pops',pops,'segs',len(segs),'vias',len(vias),'layers',sorted(set(s[0] for s in segs)))
    return {'net':net,'segs':segs,'vias':vias}
out={'jobs':[]}
for j in JOBS:
    r=route(j)
    if r:
        out['jobs'].append(r)
        # stamp new route so subsequent jobs see it
        nid=netid[r['net']]
        for L,x1,y1,x2,y2,w in r['segs']:
            stamp_seg(occF if L=='F' else occB,x1,y1,x2,y2,0.4,nid); stamp_seg(occV,x1,y1,x2,y2,0.6,nid)
        for x,y in r['vias']:
            stamp_circle(occF,x,y,0.6,nid); stamp_circle(occB,x,y,0.6,nid); stamp_circle(occV,x,y,0.8,-1)
json.dump(out,open(OUT,'w'))
