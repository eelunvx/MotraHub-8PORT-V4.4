import pcbnew, math, collections, time
b=pcbnew.LoadBoard('/work/audit/V44_place04a.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def mm(v): return v/1e6
def add_trk(net,x1,y1,x2,y2,w,layer):
    n=b.FindNet(net)
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(n); b.Add(t); return t
def add_via(net,x,y,size=0.6,drill=0.3):
    n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(size)); v.SetDrill(pcbnew.FromMM(drill)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(n); b.Add(v); return v

F=pcbnew.F_Cu; B=pcbnew.B_Cu; CELL=2.0
class Grid:
    def __init__(self): self.d={}
    def key(self,x,y): return (int(math.floor(x/CELL)),int(math.floor(y/CELL)))
    def add_box(self,idx,x1,y1,x2,y2,pad=0.8):
        for ix in range(int(math.floor((x1-pad)/CELL)),int(math.floor((x2+pad)/CELL))+1):
            for iy in range(int(math.floor((y1-pad)/CELL)),int(math.floor((y2+pad)/CELL))+1):
                self.d.setdefault((ix,iy),[]).append(idx)
    def add_pt(self,idx,x,y,pad=1.0):
        x1=x-pad; x2=x+pad; y1=y-pad; y2=y+pad
        for ix in range(int(math.floor(x1/CELL)),int(math.floor(x2/CELL))+1):
            for iy in range(int(math.floor(y1/CELL)),int(math.floor(y2/CELL))+1):
                self.d.setdefault((ix,iy),[]).append(idx)
    def query_box(self,x1,y1,x2,y2):
        out=[]; seen=set()
        for ix in range(int(math.floor(x1/CELL)),int(math.floor(x2/CELL))+1):
            for iy in range(int(math.floor(y1/CELL)),int(math.floor(y2/CELL))+1):
                for idx in self.d.get((ix,iy),()):
                    if idx not in seen: seen.add(idx); out.append(idx)
        return out

# collect pads / tracks / vias
pads=[]; fp_boxes=[]
for fp in b.GetFootprints():
    x1=1e9; y1=1e9; x2=-1e9; y2=-1e9
    for p in fp.Pads():
        if not (p.GetLayerSet().Contains(pcbnew.F_Cu) or p.GetLayerSet().Contains(pcbnew.B_Cu) or mm(p.GetDrillSize().x)>0):
            continue
        bb=p.GetBoundingBox(); px1,py1,px2,py2=mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())
        pads.append({'idx':len(pads),'net':p.GetNetname(),'ref':fp.GetReference(),'num':p.GetNumber(),'attr':p.GetAttribute(),'drill':mm(p.GetDrillSize().x),
                     'x1':px1,'y1':py1,'x2':px2,'y2':py2,'cx':(px1+px2)/2,'cy':(py1+py2)/2})
        x1=min(x1,px1); y1=min(y1,py1); x2=max(x2,px2); y2=max(y2,py2)
    fp_boxes.append((x1,y1,x2,y2))
trks=[]; vias=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        vias.append({'idx':len(vias),'net':t.GetNetname(),'x':mm(t.GetPosition().x),'y':mm(t.GetPosition().y),'r':mm(t.GetWidth(pcbnew.F_Cu)/2)})
    else:
        trks.append({'idx':len(trks),'net':t.GetNetname(),'layer':t.GetLayer(),'x1':mm(t.GetStart().x),'y1':mm(t.GetStart().y),'x2':mm(t.GetEnd().x),'y2':mm(t.GetEnd().y),'w':mm(t.GetWidth())/2})
pg=Grid(); tg=Grid(); vg=Grid()
for p in pads: pg.add_box(p['idx'],p['x1'],p['y1'],p['x2'],p['y2'])
for t in trks: tg.add_box(t['idx'],min(t['x1'],t['x2']),min(t['y1'],t['y2']),max(t['x1'],t['x2']),max(t['y1'],t['y2']),1.2)
for v in vias: vg.add_pt(v['idx'],v['x'],v['y'],1.2)

def pt_bbox_dist(x,y,b):
    dx=0.0 if b['x1']<=x<=b['x2'] else min(abs(x-b['x1']),abs(x-b['x2']))
    dy=0.0 if b['y1']<=y<=b['y2'] else min(abs(y-b['y1']),abs(y-b['y2']))
    return math.hypot(dx,dy)
def seg_rect_hit(x1,y1,x2,y2,rx1,ry1,rx2,ry2):
    # Liang-Barsky
    dx=x2-x1; dy=y2-y1; t0=0.0; t1=1.0
    for p,q in [(-dx,x1-rx1),(dx,rx2-x1),(-dy,y1-ry1),(dy,ry2-y1)]:
        if abs(p)<1e-12:
            if q<0: return False
        else:
            r=q/p
            if p<0:
                if r>t1: return False
                if r>t0: t0=r
            else:
                if r<t0: return False
                if r<t1: t1=r
    return True
def pt_seg_dist(px,py,x1,y1,x2,y2):
    dx=x2-x1; dy=y2-y1; l2=dx*dx+dy*dy
    if l2<1e-12: return math.hypot(px-x1,py-y1)
    t=((px-x1)*dx+(py-y1)*dy)/l2; t=max(0.0,min(1.0,t))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def seg_seg_dist(a1,a2,b1,b2):
    # check intersection / min of point-seg
    def orient(ax,ay,bx,by,cx,cy): return (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
    o1=orient(*a1,*a2,*b1); o2=orient(*a1,*a2,*b2); o3=orient(*b1,*b2,*a1); o4=orient(*b1,*b2,*a2)
    if o1*o2<0 and o3*o4<0: return 0.0
    return min(pt_seg_dist(a1[0],a1[1],*b1,*b2),pt_seg_dist(a2[0],a2[1],*b1,*b2),
               pt_seg_dist(b1[0],b1[1],*a1,*a2),pt_seg_dist(b2[0],b2[1],*a1,*a2))
def inside_any_fp(x,y,pad=0.15):
    for (x1,y1,x2,y2) in fp_boxes:
        if x1-pad<=x<=x2+pad and y1-pad<=y<=y2+pad: return True
    return False

def via_ok(net,x,y):
    vr=0.3; margin=0.004
    if not (0.82<=x<=159.18 and 0.82<=y<=129.18): return False
    for pi in pg.query_box(x-1.0,y-1.0,x+1.0,y+1.0):
        p=pads[pi]; d=pt_bbox_dist(x,y,p)
        if p['net']==net:
            if d < vr+0.05: return False
        else:
            if d < vr+0.2+margin: return False
    for ti in tg.query_box(x-1.2,y-1.2,x+1.2,y+1.2):
        t=trks[ti]
        if t['net']==net: continue
        if pt_seg_dist(x,y,t['x1'],t['y1'],t['x2'],t['y2']) < vr + t['w'] + 0.2 + margin: return False
    for vi in vg.query_box(x-1.2,y-1.2,x+1.2,y+1.2):
        v=vias[vi]
        if v['net']==net: continue
        if math.hypot(x-v['x'],y-v['y']) < vr+v['r']+0.2+margin: return False
    return True

def stub_ok(net,x1,y1,x2,y2,w,ignore_pad_idx=None,ignore_via_idx=None):
    r=w/2+0.2+0.004
    bx1=min(x1,x2)-r; bx2=max(x1,x2)+r; by1=min(y1,y2)-r; by2=max(y1,y2)+r
    for pi in pg.query_box(bx1-0.8,by1-0.8,bx2+0.8,by2+0.8):
        p=pads[pi]
        if p['net']==net: continue
        if seg_rect_hit(x1,y1,x2,y2,p['x1']-r,p['y1']-r,p['x2']+r,p['y2']+r): return False
    for ti in tg.query_box(bx1-1.0,by1-1.0,bx2+1.0,by2+1.0):
        t=trks[ti]
        if t['net']==net or t['layer']!=F: continue
        if seg_seg_dist((x1,y1),(x2,y2),(t['x1'],t['y1']),(t['x2'],t['y2'])) < w/2+t['w']+0.2+0.002: return False
    for vi in vg.query_box(bx1-1.0,by1-1.0,bx2+1.0,by2+1.0):
        v=vias[vi]
        if v['net']==net or vi==ignore_via_idx: continue
        if pt_seg_dist(v['x'],v['y'],x1,y1,x2,y2) < w/2+v['r']+0.2+0.002: return False
    return True

# --- special: L3 pad2 3V3 output cluster ---
poly_w=1.8
add_trk('3V3',128.72,65.5,132.8,65.5,poly_w,F)
for vx,vy in [(131.8,64.5),(133.0,64.5),(131.8,66.5),(133.0,66.5)]:
    add_via('3V3',vx,vy)
    vias.append({'idx':len(vias),'net':'3V3','x':vx,'y':vy,'r':0.3}); vg.add_pt(vias[-1]['idx'],vx,vy)
# register track
trks.append({'idx':len(trks),'net':'3V3','layer':F,'x1':128.72,'y1':65.5,'x2':132.8,'y2':65.5,'w':poly_w/2})
tg.add_box(trks[-1]['idx'],min(128.72,132.8),65.5,max(128.72,132.8),65.5,1.2)

def pad_connected_existing(p):
    # skip if an existing track endpoint/overlap touches pad bbox for same net
    for t in trks:
        if t['net']!=p['net'] or t['layer'] not in (F,B): continue
        # quick bbox
        if seg_rect_hit(t['x1'],t['y1'],t['x2'],t['y2'],p['x1']-0.05,p['y1']-0.05,p['x2']+0.05,p['y2']+0.05): return True
    return False

def process(net, width=0.3, special_skip=()):
    targets=[]
    for p in pads:
        if p['net']!=net or p['attr']!=1 or p['drill']>0: continue
        if (p['ref'],p['num']) in special_skip: continue
        if pad_connected_existing(p): continue
        targets.append(p)
    print(net,'targets',len(targets))
    fails=[]
    for p in targets:
        cx,cy=p['cx'],p['cy']; w=width
        if net=='GND' and p['ref']=='U59' and p['num']=='9': w=0.5
        connected=False
        # reuse existing same-net via within 4mm
        cand=[]
        for vi in vg.query_box(cx-4,cy-4,cx+4,cy+4):
            v=vias[vi]
            if v['net']!=net: continue
            d=math.hypot(v['x']-cx,v['y']-cy)
            if d<4.2: cand.append((d,v,vi))
        for d,v,vi in sorted(cand,key=lambda z:z[0]):
            if pt_bbox_dist(v['x'],v['y'],p) < v['r']+0.02: continue
            if stub_ok(net,cx,cy,v['x'],v['y'],w,ignore_via_idx=vi):
                add_trk(net,cx,cy,v['x'],v['y'],w,F)
                trks.append({'idx':len(trks),'net':net,'layer':F,'x1':cx,'y1':cy,'x2':v['x'],'y2':v['y'],'w':w/2})
                tg.add_box(trks[-1]['idx'],min(cx,v['x']),min(cy,v['y']),max(cx,v['x']),max(cy,v['y']),1.2)
                connected=True; break
        if connected: continue
        # search new via
        found=None
        rmax=5.0; step=0.25
        offsets=[]
        n=int(rmax/step)
        for ix in range(-n,n+1):
            for iy in range(-n,n+1):
                dx=ix*step; dy=iy*step; dist=math.hypot(dx,dy)
                if dist<0.3 or dist>rmax: continue
                x=cx+dx; y=cy+dy
                score=dist + (2.0 if inside_any_fp(x,y) else 0.0)
                offsets.append((score,dist,x,y))
        offsets.sort(key=lambda z:z[0])
        for score,dist,x,y in offsets:
            if not via_ok(net,x,y): continue
            if not stub_ok(net,cx,cy,x,y,w): continue
            found=(x,y); break
        if not found:
            # wider fallback 8mm
            offsets=[]
            rmax=8.0; n=int(rmax/step)
            for ix in range(-n,n+1):
                for iy in range(-n,n+1):
                    dx=ix*step; dy=iy*step; dist=math.hypot(dx,dy)
                    if dist<=5.0 or dist>rmax: continue
                    x=cx+dx; y=cy+dy
                    score=dist + (3.0 if inside_any_fp(x,y) else 0.0)
                    offsets.append((score,dist,x,y))
            offsets.sort(key=lambda z:z[0])
            for score,dist,x,y in offsets:
                if not via_ok(net,x,y): continue
                if not stub_ok(net,cx,cy,x,y,w): continue
                found=(x,y); break
        if not found:
            fails.append((p['ref'],p['num'],round(cx,2),round(cy,2))); continue
        x,y=found
        add_trk(net,cx,cy,x,y,w,F)
        trks.append({'idx':len(trks),'net':net,'layer':F,'x1':cx,'y1':cy,'x2':x,'y2':y,'w':w/2})
        tg.add_box(trks[-1]['idx'],min(cx,x),min(cy,y),max(cx,x),max(cy,y),1.2)
        add_via(net,x,y)
        vias.append({'idx':len(vias),'net':net,'x':x,'y':y,'r':0.3}); vg.add_pt(vias[-1]['idx'],x,y)
    print(net,'fails',len(fails),fails[:60])
    return fails
t0=time.time()
f3=process('3V3',0.25,special_skip={('L3','2')})
fg=process('GND',0.25)
# --- manual fixes for 9 GND pads that cannot auto-escape ---
# U14..U17 pin3 GND: bridge into own EP GND pad (same net, short F.Cu)
for r in ['U14','U15','U16','U17']:
    add_trk('GND', {'U14':33.77,'U15':65.78,'U16':97.78,'U17':129.78}[r],102.47, {'U14':32.0,'U15':64.0,'U16':96.0,'U17':128.0}[r],102.47,0.3,F)
# U22 pin2 GND: escape through central corridor, left over top between U22 columns to via
poly_u22=[(15.64,58.0),(14.5,58.0),(14.5,59.6),(12.0,59.6)]
for a,bb in zip(poly_u22,poly_u22[1:]): add_trk('GND',a[0],a[1],bb[0],bb[1],0.2,F)
add_via('GND',12.0,59.6)
# J2 GND pads: exit left along board-edge corridor x=0.77 (clear of S1 left edge 1.12 by 0.25)
# top GND (A12/B12 y54.75) up to via at (3.5,51.5); bottom GND (A1/B1 y61.25) down to via at (3.5,64.5)
for gx,gy,pts,vy in [
    (1.25,54.75,[(1.25,54.75),(0.77,54.75),(0.77,51.5),(3.5,51.5)],51.5),
    (1.25,61.25,[(1.25,61.25),(0.77,61.25),(0.77,64.5),(3.5,64.5)],64.5)]:
    for a,bb in zip(pts,pts[1:]): add_trk('GND',a[0],a[1],bb[0],bb[1],0.2,F)
    add_via('GND',3.5,vy)
print('time',round(time.time()-t0,1),'tracks',len(b.GetTracks()))
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/audit/V44_place04b.kicad_pcb')
print('saved')
