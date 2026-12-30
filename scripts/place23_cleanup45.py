import json, math, re, sys, collections
import numpy as np, pcbnew
G=json.load(open('/work/audit/_place22_geom_for_cleanup.json'))
STEP=0.10; NX=1601; NY=1301
XX=(np.arange(NX,dtype=np.float32)*STEP)[None,:]; YY=(np.arange(NY,dtype=np.float32)*STEP)[:,None]
names=set()
for p in G['pads']:
    if p.get('net'): names.add(p['net'])
for t in G['tracks']: names.add(t['net'])
for v in G['vias']: names.add(v['net'])
netid={n:i+1 for i,n in enumerate(sorted(names))}
occF=np.zeros((NY,NX),dtype=np.int16); occB=np.zeros((NY,NX),dtype=np.int16)
def stamp_rect(grid,x1,y1,x2,y2,net,r):
    ix0=max(0,int(math.floor((x1-r)/STEP))); ix1=min(NX-1,int(math.ceil((x2+r)/STEP)))
    iy0=max(0,int(math.floor((y1-r)/STEP))); iy1=min(NY-1,int(math.ceil((y2+r)/STEP)))
    if ix1<ix0 or iy1<iy0: return
    sub=grid[iy0:iy1+1,ix0:ix1+1]; xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=(xx>=x1-r)&(xx<=x2+r)&(yy[:,None]>=y1-r)&(yy[:,None]<=y2+r)
    if net<0: sub[mask]=-1
    else: sub[mask]=np.where((sub[mask]==0)|(sub[mask]==net),net,-1)
def stamp_circle(grid,x,y,r,net):
    ix0=max(0,int(math.floor((x-r)/STEP))); ix1=min(NX-1,int(math.ceil((x+r)/STEP)))
    iy0=max(0,int(math.floor((y-r)/STEP))); iy1=min(NY-1,int(math.ceil((y+r)/STEP)))
    if ix1<ix0 or iy1<iy0: return
    sub=grid[iy0:iy1+1,ix0:ix1+1]; xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
    mask=((xx[None,:]-x)**2+(yy[:,None]-y)**2)<=r*r
    if net<0: sub[mask]=-1
    else: sub[mask]=np.where((sub[mask]==0)|(sub[mask]==net),net,-1)
def stamp_seg(grid,x1,y1,x2,y2,r,net):
    ix0=max(0,int(math.floor((min(x1,x2)-r)/STEP))); ix1=min(NX-1,int(math.ceil((max(x1,x2)+r)/STEP)))
    iy0=max(0,int(math.floor((min(y1,y2)-r)/STEP))); iy1=min(NY-1,int(math.ceil((max(y1,y2)+r)/STEP)))
    if ix1<ix0 or iy1<iy0: return
    sub=grid[iy0:iy1+1,ix0:ix1+1]; xx=XX[0,ix0:ix1+1][None,:]; yy=YY[iy0:iy1+1,0][:,None]
    dx=x2-x1; dy=y2-y1; l2=dx*dx+dy*dy
    if l2<1e-9: mask=((xx-x1)**2+(yy-y1)**2)<=r*r
    else:
        t=np.clip(((xx-x1)*dx+(yy-y1)*dy)/l2,0,1); mask=((xx-(x1+t*dx))**2+(yy-(y1+t*dy))**2)<=r*r
    if net<0: sub[mask]=-1
    else: sub[mask]=np.where((sub[mask]==0)|(sub[mask]==net),net,-1)
for g in (occF,occB):
    g[:3,:]=-1; g[3:,:]=np.where(g[3:,:]==0,g[3:,:],g[3:,:]); g[-3:,:]=-1; g[:,:3]=-1; g[:,-3:]=-1
# stamp pads, tracks, vias
pad_centers=collections.defaultdict(list)
for p in G['pads']:
    npth=(p.get('attr')==3); nid=netid.get(p['net'],-1) if (p.get('net') and not npth) else -1
    rt=0.48 if npth else 0.32
    for L,g in (('F',occF),('B',occB)):
        if npth or L in p['layers']: stamp_rect(g,p['x1'],p['y1'],p['x2'],p['y2'],nid,rt)
    if p.get('net') and not npth:
        cx=(p['x1']+p['x2'])/2; cy=(p['y1']+p['y2'])/2
        for L in p['layers']: pad_centers[(p['net'],L)].append((cx,cy,p['x1'],p['y1'],p['x2'],p['y2']))
for t in G['tracks']:
    nid=netid.get(t['net'],-1); g=occF if t['layer']=='F' else occB
    stamp_seg(g,t['x1'],t['y1'],t['x2'],t['y2'],t['w']/2+0.32,nid)
for v in G['vias']:
    nid=netid.get(v['net'],-1)
    stamp_circle(occF,v['x'],v['y'],v['r']+0.32,nid); stamp_circle(occB,v['x'],v['y'],v['r']+0.32,nid)

def clear_seg(net,L,x1,y1,x2,y2):
    nid=netid[net]; g=occF if L=='F' else occB
    dx=x2-x1; dy=y2-y1; d=math.hypot(dx,dy); ns=max(1,int(d/0.04))
    for k in range(ns+1):
        t=k/ns; x=x1+dx*t; y=y1+dy*t
        ix=int(round(x/STEP)); iy=int(round(y/STEP))
        if ix<0 or ix>=NX or iy<0 or iy>=NY: return False
        v=g[iy,ix]
        if v!=0 and v!=nid: return False
    return True

def clear_path(net,L,pts):
    for a,b in zip(pts,pts[1:]):
        if not clear_seg(net,L,a[0],a[1],b[0],b[1]): return False
    return True

def is_legal45(x1,y1,x2,y2):
    dx=x2-x1; dy=y2-y1; L=math.hypot(dx,dy)
    if L<1e-9: return True
    ang=math.degrees(math.atan2(dy,dx))%180
    return min(abs(ang),abs(ang-180))<0.6 or abs(ang-90)<0.6 or min(abs(ang-45),abs(ang-135))<0.6

def gen_candidates(x1,y1,x2,y2):
    dx=x2-x1; dy=y2-y1; adx=abs(dx); ady=abs(dy); D=min(adx,ady); R=max(adx,ady)-D
    sx=1 if dx>=0 else -1; sy=1 if dy>=0 else -1; major_x=adx>=ady
    def mv(a,b): return (a*sx,b*sy) if major_x else (b*sy,a*sx)  # a=diagonal amount, b=residual major amount
    cands=[]
    # 2-segment variants
    p_diag=(x1+sx*D, y1+sy*D)
    p_maj=(x1+(R*sx if major_x else 0), y1+(0 if major_x else R*sy))
    cands.append([(x1,y1),p_diag,(x2,y2)])
    cands.append([(x1,y1),p_maj,(x2,y2)])
    # centered diagonal split
    for frac in (0.5,0.25,0.75):
        d1=D*frac
        if major_x:
            p1=(x1+sx*d1,y1+sy*d1); p2=(p1[0]+sx*R,p1[1]); 
        else:
            p1=(x1+sx*d1,y1+sy*d1); p2=(p1[0],p1[1]+sy*R)
        cands.append([(x1,y1),p1,p2,(x2,y2)])
    # staircases: alternate diag + major
    for n in (2,3,4,6,8,12,16,24,32):
        for start_diag in (True,False):
            pts=[(x1,y1)]; cx,cy=x1,y1
            for i in range(n):
                steps=[('d',D/n),('m',R/n)] if start_diag else [('m',R/n),('d',D/n)]
                for typ,amt in steps:
                    if typ=='d': cx+=sx*amt; cy+=sy*amt
                    else:
                        if major_x: cx+=sx*amt
                        else: cy+=sy*amt
                    pts.append((cx,cy))
            # snap final endpoint exactly
            pts[-1]=(x2,y2)
            # remove zero-length consecutive duplicates
            clean=[pts[0]]
            for p in pts[1:]:
                if abs(p[0]-clean[-1][0])>1e-7 or abs(p[1]-clean[-1][1])>1e-7: clean.append(p)
            if len(clean)>=2: cands.append(clean)
    return cands

def simplify_collinear(pts):
    out=[pts[0]]
    for i in range(1,len(pts)-1):
        ax,ay=out[-1]; bx,by=pts[i]; cx,cy=pts[i+1]
        cross=(bx-ax)*(cy-by)-(by-ay)*(cx-bx)
        if abs(cross)<1e-7*max(1,math.hypot(bx-ax,by-ay)*math.hypot(cx-bx,cy-by)):
            continue
        out.append((bx,by))
    out.append(pts[-1])
    # dedup
    clean=[out[0]]
    for p in out[1:]:
        if abs(p[0]-clean[-1][0])>1e-7 or abs(p[1]-clean[-1][1])>1e-7: clean.append(p)
    return clean

def route_wrapped(net,L,x1,y1,x2,y2):
    # first try direct legal45 already handled elsewhere
    for pts in gen_candidates(x1,y1,x2,y2):
        pts=simplify_collinear(pts)
        if len(pts)<2: continue
        # candidate itself must be all 45/H/V
        if not all(is_legal45(a[0],a[1],b[0],b[1]) for a,b in zip(pts,pts[1:])): continue
        if clear_path(net,L,pts): return pts
    return None

# select tracks to clean
def skip_net(n):
    if n in ('GND','3V3','USB_DP','USB_DM','USB_VBUS_SENSE','20V_BUS','EXT_CONN_VBUS','EXT_VBUS_FUSED','EXT_SW','U59_SW','EXT_OVP','U59_BOOT'): return True
    if re.search(r'(RX|TX)_[PN]$',n): return True
    return False

# key points per net/layer from original tracks, vias, pads
keypts=collections.defaultdict(set)
for t in G['tracks']:
    keypts[(t['net'],t['layer'])].add((round(t['x1'],3),round(t['y1'],3)))
    keypts[(t['net'],t['layer'])].add((round(t['x2'],3),round(t['y2'],3)))
for v in G['vias']:
    for L in ('F','B'): keypts[(v['net'],L)].add((round(v['x'],3),round(v['y'],3)))
for k,lst in pad_centers.items():
    for cx,cy,x1,y1,x2,y2 in lst: keypts[k].add((round(cx,3),round(cy,3)))

final=[]; stats=collections.Counter(); failed=[]
for idx,t in enumerate(G['tracks']):
    net=t['net']; L=t['layer']; w=t['w']; x1,y1,x2,y2=t['x1'],t['y1'],t['x2'],t['y2']
    if is_legal45(x1,y1,x2,y2) or skip_net(net):
        final.append((net,L,x1,y1,x2,y2,w)); stats['kept_legal_or_skip']+=1; continue
    # split at interior key points
    dx=x2-x1; dy=y2-y1; l2=dx*dx+dy*dy
    pts=[0.0,1.0]
    if l2>1e-9:
        for (px,py) in keypts.get((net,L),()):
            if (abs(px-x1)<0.005 and abs(py-y1)<0.005) or (abs(px-x2)<0.005 and abs(py-y2)<0.005): continue
            u=((px-x1)*dx+(py-y1)*dy)/l2
            if 1e-4<u<1-1e-4:
                qx=x1+u*dx; qy=y1+u*dy
                if math.hypot(px-qx,py-qy)<0.01: pts.append(u)
    pts=sorted(set(round(u,6) for u in pts))
    for u1,u2 in zip(pts,pts[1:]):
        ax=x1+dx*u1; ay=y1+dy*u1; bx=x1+dx*u2; by=y1+dy*u2
        if math.hypot(bx-ax,by-ay)<1e-4: continue
        if is_legal45(ax,ay,bx,by):
            final.append((net,L,ax,ay,bx,by,w)); stats['split_legal']+=1; continue
        route=route_wrapped(net,L,ax,ay,bx,by)
        if route is None:
            final.append((net,L,ax,ay,bx,by,w)); failed.append((net,L,ax,ay,bx,by,math.hypot(bx-ax,by-ay)))
            stats['failed_keep_original']+=1
        else:
            for a,b in zip(route,route[1:]):
                final.append((net,L,a[0],a[1],b[0],b[1],w))
                g=occF if L=='F' else occB
                stamp_seg(g,a[0],a[1],b[0],b[1],w/2+0.32,netid[net])  # block later nets
            stats['rerouted_segments']+=1; stats['new_segments_added']+=len(route)-1
print('STATS',dict(stats),'failed',len(failed),'final',len(final))
print('longest failed:')
for f in sorted(failed,key=lambda x:-x[-1])[:15]: print(' ',f[0],f[1],round(f[-1],2),(round(f[2],2),round(f[3],2)),'->',(round(f[4],2),round(f[5],2)))
# apply rebuild
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
allt=list(b.GetTracks())
for t in allt:
    if not isinstance(t,pcbnew.PCB_VIA): b.Remove(t)
for net,L,x1,y1,x2,y2,w in final:
    n=b.FindNet(net)
    if n is None: print('MISSING NET',net); continue
    tr=pcbnew.PCB_TRACK(b); tr.SetStart(V(x1,y1)); tr.SetEnd(V(x2,y2)); tr.SetWidth(pcbnew.FromMM(w)); tr.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); tr.SetNet(n); b.Add(tr)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
print('saved')
