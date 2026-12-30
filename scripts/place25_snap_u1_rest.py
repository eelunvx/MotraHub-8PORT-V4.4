import pcbnew, math, re, collections
import numpy as np
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
STEP=0.10; NX=1601; NY=1301
XX=(np.arange(NX,dtype=np.float32)*STEP)[None,:]; YY=(np.arange(NY,dtype=np.float32)*STEP)[:,None]
names=set()
for fp in b.GetFootprints():
 for p in fp.Pads():
  n=p.GetNetname()
  if n: names.add(n)
for t in b.GetTracks(): names.add(t.GetNetname())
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
# stamp pads
for fp in b.GetFootprints():
 for p in fp.Pads():
  n=p.GetNetname(); npth=(p.GetAttribute()==3); nid=netid.get(n,-1) if (n and not npth) else -1
  rt=0.48 if npth else 0.32; bb=p.GetBoundingBox()
  for L,g in (('F',occF),('B',occB)):
   if npth or p.IsOnLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu):
    stamp_rect(g,mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom()),nid,rt)
# stamp tracks/vias
trs=[]
for t in b.GetTracks():
 if t.GetClass()=='PCB_VIA':
  nid=netid.get(t.GetNetname(),-1); x=mm(t.GetPosition().x); y=mm(t.GetPosition().y); r=mm(t.GetWidth(pcbnew.F_Cu)/2)
  stamp_circle(occF,x,y,r+0.32,nid); stamp_circle(occB,x,y,r+0.32,nid)
 else:
  trs.append(t); nid=netid.get(t.GetNetname(),-1); L='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
  stamp_seg(occF if L=='F' else occB,mm(t.GetStart().x),mm(t.GetStart().y),mm(t.GetEnd().x),mm(t.GetEnd().y),mm(t.GetWidth())/2+0.32,nid)
def clear_xy(net,L,x,y):
 nid=netid[net]; g=occF if L=='F' else occB
 ix=int(round(x/STEP)); iy=int(round(y/STEP))
 if ix<0 or ix>=NX or iy<0 or iy>=NY: return False
 v=g[iy,ix]; return v==0 or v==nid
def clear_via(net,x,y,r=0.3):
 for L in ('F','B'):
  nid=netid[net]; g=occF if L=='F' else occB
  ix0=max(0,int(math.floor((x-r)/STEP))); ix1=min(NX-1,int(math.ceil((x+r)/STEP)))
  iy0=max(0,int(math.floor((y-r)/STEP))); iy1=min(NY-1,int(math.ceil((y+r)/STEP)))
  xx=XX[0,ix0:ix1+1]; yy=YY[iy0:iy1+1,0]
  sub=g[iy0:iy1+1,ix0:ix1+1]; mask=((xx[None,:]-x)**2+(yy[:,None]-y)**2)<=r*r
  if np.any((sub!=0)&(sub!=nid)&mask): return False
 return True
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
 return all(clear_seg(net,L,a[0],a[1],b_[0],b_[1]) for a,b_ in zip(pts,pts[1:]))
def is_legal45(x1,y1,x2,y2):
 dx=x2-x1; dy=y2-y1; L=math.hypot(dx,dy)
 if L<1e-9: return True
 ang=math.degrees(math.atan2(dy,dx))%180
 return min(abs(ang),abs(ang-180))<0.6 or abs(ang-90)<0.6 or min(abs(ang-45),abs(ang-135))<0.6
def gen_candidates(x1,y1,x2,y2):
 dx=x2-x1; dy=y2-y1; adx=abs(dx); ady=abs(dy); D=min(adx,ady); R=max(adx,ady)-D
 sx=1 if dx>=0 else -1; sy=1 if dy>=0 else -1; major_x=adx>=ady
 cands=[]
 p_diag=(x1+sx*D, y1+sy*D); p_maj=(x1+(R*sx if major_x else 0), y1+(0 if major_x else R*sy))
 cands.append([(x1,y1),p_diag,(x2,y2)]); cands.append([(x1,y1),p_maj,(x2,y2)])
 for frac in (0.5,0.25,0.75):
  d1=D*frac; p1=(x1+sx*d1,y1+sy*d1); p2=(p1[0]+sx*R,p1[1]) if major_x else (p1[0],p1[1]+sy*R)
  cands.append([(x1,y1),p1,p2,(x2,y2)])
 for n in (2,3,4,6,8,12,16):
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
   pts[-1]=(x2,y2)
   clean=[pts[0]]
   for p in pts[1:]:
    if abs(p[0]-clean[-1][0])>1e-7 or abs(p[1]-clean[-1][1])>1e-7: clean.append(p)
   if len(clean)>=2: cands.append(clean)
 return cands
def simplify(pts):
 out=[pts[0]]
 for i in range(1,len(pts)-1):
  ax,ay=out[-1]; bx,by=pts[i]; cx,cy=pts[i+1]
  cross=(bx-ax)*(cy-by)-(by-ay)*(cx-bx)
  if abs(cross)<1e-7*max(1,math.hypot(bx-ax,by-ay)*math.hypot(cx-bx,cy-by)): continue
  out.append((bx,by))
 out.append(pts[-1]); clean=[out[0]]
 for p in out[1:]:
  if abs(p[0]-clean[-1][0])>1e-7 or abs(p[1]-clean[-1][1])>1e-7: clean.append(p)
 return clean
def route(net,L,x1,y1,x2,y2):
 for pts in gen_candidates(x1,y1,x2,y2):
  pts=simplify(pts)
  if len(pts)<2: continue
  if not all(is_legal45(a[0],a[1],c[0],c[1]) for a,c in zip(pts,pts[1:])): continue
  if clear_path(net,L,pts): return pts
 return None
exclude=set(['GND','3V3','OSC_IN','OSC_OUT','USB_DP_MCU','USB_DM_MCU'])
def isprot(n): return n in exclude or n=='STATUS_LED' or re.match(r'P[0-7]_(RX|TX)_[PN]$',n) or n.startswith('USB_')
vias=[]
for t in b.GetTracks():
 if t.GetClass()=='PCB_VIA': vias.append((t,mm(t.GetPosition().x),mm(t.GetPosition().y),t.GetNetname()))
def incs(x,y,n):
 out=[]
 for tr in b.GetTracks():
  if tr.GetClass()=='PCB_VIA': continue
  if tr.GetNetname()!=n: continue
  for which,pt in [('s',tr.GetStart()),('e',tr.GetEnd())]:
   if math.hypot(mm(pt.x)-x,mm(pt.y)-y)<0.08: out.append((tr,which)); break
 return out
cands=[]
for t,x,y,n in vias:
 if isprot(n) or not (68<=x<92 and 50<=y<75): continue
 if abs(x*2-round(x*2))<0.01 and abs(y*2-round(y*2))<0.01: continue
 cur=incs(x,y,n)
 if len(cur)!=2: continue
 cands.append((t,x,y,n))
print('candidates',len(cands))
BLACKLIST={(91.5,60.0),(70.5,66.5)}
moved=[]; skipped=[]
for t,x,y,n in sorted(cands,key=lambda c:(c[2],c[1])):
 inc=incs(x,y,n)
 if len(inc)!=2:
  skipped.append((x,y,n)); continue
 # build target list
 tgs=[]
 for gx2 in range(math.floor((x-1.6)*2),math.ceil((x+1.6)*2)+1):
  for gy2 in range(math.floor((y-1.6)*2),math.ceil((y+1.6)*2)+1):
   gx=gx2/2; gy=gy2/2
   d=math.hypot(gx-x,gy-y)
   if d<=1.6: tgs.append((d,gx,gy))
 tgs.sort()
 recs=[]
 for tr,which in inc:
  if which=='s': ox,oy=mm(tr.GetEnd().x),mm(tr.GetEnd().y)
  else: ox,oy=mm(tr.GetStart().x),mm(tr.GetStart().y)
  recs.append((ox,oy,'F' if tr.GetLayer()==pcbnew.F_Cu else 'B',tr.GetWidth()))
 success=None
 for d,gx,gy in tgs:
  if (gx,gy) in BLACKLIST: continue
  if not clear_via(n,gx,gy,0.22): continue
  paths=[]
  for ox,oy,L,w in recs:
   pts=route(n,L,ox,oy,gx,gy)
   if pts is None: break
   paths.append((pts,L,w))
  if len(paths)==len(recs): success=(gx,gy,paths); break
 if not success:
  skipped.append((x,y,n)); continue
 gx,gy,paths=success
 # apply board changes
 for tr,which in inc: b.Remove(tr)
 t.SetPosition(V(gx,gy))
 for pts,L,w in paths:
  for a,c in zip(pts,pts[1:]):
   if math.hypot(a[0]-c[0],a[1]-c[1])<1e-4: continue
   tr=pcbnew.PCB_TRACK(b); tr.SetStart(V(a[0],a[1])); tr.SetEnd(V(c[0],c[1])); tr.SetWidth(w); tr.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); tr.SetNet(b.FindNet(n)); b.Add(tr)
 # stamp new via/paths into grid
 nid=netid[n]
 stamp_circle(occF,gx,gy,0.30+0.32,nid); stamp_circle(occB,gx,gy,0.30+0.32,nid)
 for pts,L,w in paths:
  g=occF if L=='F' else occB
  for a,c in zip(pts,pts[1:]): stamp_seg(g,a[0],a[1],c[0],c[1],mm(w)/2+0.32,nid)
 moved.append((x,y,n,gx,gy,len(paths)))
print('moved',len(moved),'skipped',len(skipped))
for x,y,n,gx,gy,k in sorted(moved,key=lambda z:(z[1],z[0])):
 print(f'({x:5.2f},{y:5.2f}) {n:12s} -> ({gx},{gy}) segs_ok')
print('SKIPPED:',[(round(x,2),round(y,2),n) for x,y,n in skipped])
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save(P); print('saved')
