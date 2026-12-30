import pcbnew, math, json
BOARD='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(BOARD)
net3=b.FindNet('3V3'); netg=b.FindNet('GND')
# (ref, cx, cy, rot, target_ref, target_pin, lib_fp)
caps=[
 ('C100',28.79,37.02,180,'U2','14','C_0402_1005Metric'),
 ('C101',60.79,37.02,180,'U3','14','C_0402_1005Metric'),
 ('C102',92.79,37.02,180,'U4','14','C_0402_1005Metric'),
 ('C103',124.79,37.02,180,'U5','14','C_0402_1005Metric'),
 ('C104',40.21,91.97,0,'U6','14','C_0402_1005Metric'),
 ('C105',72.21,91.97,0,'U7','14','C_0402_1005Metric'),
 ('C106',104.21,91.97,0,'U8','14','C_0402_1005Metric'),
 ('C107',136.21,91.97,0,'U9','14','C_0402_1005Metric'),
 ('C108',70.53,58.50,180,'U1','6','C_0201_0603Metric'),
 ('C109',70.53,59.80,0,'U1','11','C_0201_0603Metric'),
 ('C110',75.80,71.67,270,'U1','28','C_0201_0603Metric'),
 ('C111',86.00,71.47,270,'U1','50','C_0201_0603Metric'),
]
def get_items():
    pads=[]; vias=[]; segs=[]
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if not (pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu)): continue
            bb=pad.GetBoundingBox(); pads.append({'ref':fp.GetReference(),'num':pad.GetNumber(),'net':pad.GetNetname(),'r':(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)})
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            p=t.GetPosition(); vias.append({'net':t.GetNetname(),'x':p.x/1e6,'y':p.y/1e6})
        else:
            s=t.GetStart(); e=t.GetEnd(); segs.append({'net':t.GetNetname(),'layer':t.GetLayerName(),'p1':(s.x/1e6,s.y/1e6),'p2':(e.x/1e6,e.y/1e6),'w':t.GetWidth()/1e6})
    return pads,vias,segs
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def seg_seg(a,b,c,d):
    best=min(pt_seg(a,c,d),pt_seg(b,c,d),pt_seg(c,a,b),pt_seg(d,a,b))
    for i in range(1,10):
        t=i/10; best=min(best,pt_seg((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),c,d))
        best=min(best,pt_seg((c[0]+(d[0]-c[0])*t,c[1]+(d[1]-c[1])*t),a,b))
    return best
def seg_rect(p1,p2,r,cl):
    x1,y1=p1; x2,y2=p2
    if max(x1,x2)+cl<r[0] or min(x1,x2)-cl>r[2] or max(y1,y2)+cl<r[1] or min(y1,y2)-cl>r[3]: return False
    for i in range(41):
        t=i/40; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        if r[0]-cl<=x<=r[2]+cl and r[1]-cl<=y<=r[3]+cl: return True
    return False
def nname(net): return net.GetNetname() if hasattr(net,'GetNetname') else net
def seg_clear(p1,p2,net,w,ignore_pads):
    nm=nname(net); pads,vias,segs=get_items(); cl=0.16
    for pd in pads:
        if (pd['ref'],pd['num']) in ignore_pads: continue
        if pd['net']==nm: continue
        if seg_rect(p1,p2,pd['r'],w/2+cl): return False
    for v in vias:
        if v['net']==nm: continue
        if math.hypot(v['x']-p1[0],v['y']-p1[1])<0.4 or math.hypot(v['x']-p2[0],v['y']-p2[1])<0.4: continue
        if pt_seg((v['x'],v['y']),p1,p2)<0.3+w/2+0.2: return False
    for sg in segs:
        if sg['layer']!='F.Cu' or sg['net']==nm: continue
        if seg_seg(p1,p2,sg['p1'],sg['p2'])<w/2+sg['w']/2+cl: return False
    return True
def via_clear(x,y,net,ignore_pad=None):
    if not (1.0<=x<=159.0 and 1.0<=y<=129.0): return False
    nm=nname(net); pads,vias,segs=get_items(); rad=0.3
    for pd in pads:
        if ignore_pad is not None and (pd['ref'],pd['num'])==ignore_pad: continue
        d=rect_dist(pd['r'],x,y)
        if pd['net']==nm:
            if d<rad+0.02: return False
        elif d<rad+0.2: return False
    for v in vias:
        d=math.hypot(v['x']-x,v['y']-y)
        if v['net']==nm:
            if d<0.6: return False
        elif d<0.8: return False
    for sg in segs:
        if sg['net']==nm: continue
        if pt_seg((x,y),sg['p1'],sg['p2'])<rad+sg['w']/2+0.2: return False
    return True
def add_track(p1,p2,net,w=0.25,width_override=None):
    tr=pcbnew.PCB_TRACK(b); tr.SetStart(pcbnew.VECTOR2I_MM(*p1)); tr.SetEnd(pcbnew.VECTOR2I_MM(*p2)); tr.SetWidth(int((width_override or w)*1e6)); tr.SetLayer(pcbnew.F_Cu); tr.SetNet(net); b.Add(tr)
def add_via(x,y,net):
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I_MM(x,y)); v.SetWidth(int(0.6e6)); v.SetDrill(int(0.3e6)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(net); b.Add(v)
def try_path(p1,p2,net,ignore_pads,w=0.25,clearance=0.16):
    if seg_clear(p1,p2,net,w,ignore_pads): return [p1,p2]
    dx=p2[0]-p1[0]; dy=p2[1]-p1[1]
    cands=[]
    for frac in (0.25,0.5,0.75):
        mx=p1[0]+dx*frac; my=p1[1]+dy*frac
        for off in (0.35,-0.35,0.7,-0.7,1.1,-1.1,1.5,-1.5):
            if abs(dx)>=abs(dy): cands.append((round(mx,2),round(my+off,2)))
            else: cands.append((round(mx+off,2),round(my,2)))
    for m in cands:
        if math.hypot(m[0]-p1[0],m[1]-p1[1])<0.15 or math.hypot(m[0]-p2[0],m[1]-p2[1])<0.15: continue
        if seg_clear(p1,m,net,w,ignore_pads) and seg_clear(m,p2,net,w,ignore_pads): return [p1,m,p2]
    return None
def add_poly(pts,net,w=0.25):
    for a,c in zip(pts,pts[1:]): add_track(a,c,net,w)
def modify_track(net,p1,p2,new_p1,new_p2,tol=1e-3):
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA' or t.GetLayer()!=pcbnew.F_Cu or t.GetNetname()!=net: continue
        s=t.GetStart(); e=t.GetEnd(); a=(s.x/1e6,s.y/1e6); c=(e.x/1e6,e.y/1e6)
        if (math.hypot(a[0]-p1[0],a[1]-p1[1])<tol and math.hypot(c[0]-p2[0],c[1]-p2[1])<tol) or (math.hypot(a[0]-p2[0],a[1]-p2[1])<tol and math.hypot(c[0]-p1[0],c[1]-p1[1])<tol):
            t.SetStart(pcbnew.VECTOR2I_MM(*new_p1)); t.SetEnd(pcbnew.VECTOR2I_MM(*new_p2)); return True
    return False
# 1) reroute EXT_ADC around C110
ok=modify_track('EXT_ADC',(73.2,74.7),(76.8,71.1),(73.2,74.7),(75.2,72.55)); print('modify EXT_ADC',ok)
ext_net=b.FindNet('EXT_ADC')
for a,c in zip([(75.2,72.55),(76.3,72.55)],[(76.3,72.55),(76.8,71.1)]): add_track(a,c,ext_net,0.2,0.2)
# 2) reroute pin50 3V3 around C111 (will connect to cap pad at 86.00,71.15)
ok=modify_track('3V3',(86.0,69.675),(88.05,72.5),(86.0,69.675),(86.0,71.15)); print('modify 3V3',ok)
for a,c in zip([(86.0,71.15),(86.8,71.15),(86.8,72.5)],[(86.8,71.15),(86.8,72.5),(88.05,72.5)]): add_track(a,c,net3,0.25)
# 3) add footprints
targets={}
for ref,cx,cy,rot,tref,tnum,libfp in caps:
    tfp=b.FindFootprintByReference(tref); tp=next(p for p in tfp.Pads() if p.GetNumber()==tnum)
    tx,ty=tp.GetPosition().x/1e6,tp.GetPosition().y/1e6
    fp=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty',libfp)
    fp.SetFPID(pcbnew.LIB_ID('CTRL-8PORT',libfp)); fp.SetReference(ref); fp.SetValue('100nF/25V')
    fp.Reference().SetLayer(pcbnew.F_Fab); fp.Value().SetLayer(pcbnew.F_Fab)
    fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
    p1=next(p for p in fp.Pads() if p.GetNumber()=='1'); p2=next(p for p in fp.Pads() if p.GetNumber()=='2')
    p1.SetNet(net3); p2.SetNet(netg)   # schematic pin1=3V3, pin2=GND
    b.Add(fp)
    targets[ref]={'fp':fp,'target':(tx,ty),'tref':tref,'tnum':tnum,'libfp':libfp}
print('footprints added',len(targets))
def find_target_via(pxy,prect,net,ref,padnum,allow_existing=True):
    # existing same-net via within 1.2 mm if connectable
    pads,vias,segs=get_items()
    nm=nname(net); cands=[]
    for v in vias:
        if v['net']!=nm: continue
        d=math.hypot(v['x']-pxy[0],v['y']-pxy[1])
        if 0.45<d<=1.2: cands.append((d,v['x'],v['y']))
    cands.sort()
    if not allow_existing: cands=[]
    for d,x,y in cands:
        path=try_path(pxy,(x,y),net,[(ref,padnum)])
        if path: return ('existing',(x,y),path)
    # new via spot, nearest radius, then path
    for ir in range(7,26):
        r=ir*0.1
        best=None
        for ang in range(0,360,10):
            x=round(pxy[0]+r*math.cos(math.radians(ang)),2); y=round(pxy[1]+r*math.sin(math.radians(ang)),2)
            if rect_dist(prect,x,y)<0.3+0.2: continue
            if not via_clear(x,y,net,(ref,padnum)): continue
            path=try_path(pxy,(x,y),net,[(ref,padnum)])
            if path: return ('new',(x,y),path)
    return None
summary=[]
for ref,cx,cy,rot,tref,tnum,libfp in caps:
    info=targets[ref]; fp=info['fp']; tx,ty=info['target']
    p3=next(p for p in fp.Pads() if p.GetNetname()=='3V3'); pg=next(p for p in fp.Pads() if p.GetNetname()=='GND')
    p3xy=(p3.GetPosition().x/1e6,p3.GetPosition().y/1e6); pgxy=(pg.GetPosition().x/1e6,pg.GetPosition().y/1e6)
    def prect(p):
        bb=p.GetBoundingBox(); return (bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
    rec={'ref':ref,'pins':{},'lib':libfp}
    # GND via/path
    res=find_target_via(pgxy,prect(pg),netg,ref,pg.GetNumber(),allow_existing=True)
    if not res:
        print('FAIL',ref,'GND',pgxy); rec['pins']['GND']={'ok':False}
    else:
        mode,v,path=res; add_poly(path,netg)
        if mode=='new': add_via(v[0],v[1],netg)
        rec['pins']['GND']={'mode':mode,'xy':pgxy,'via':v,'r':round(math.hypot(v[0]-pgxy[0],v[1]-pgxy[1]),2)}
    # 3V3 connection
    if ref=='C108':
        # direct to pin6, which already has a 3V3 via at (73.9,58.5)
        path=try_path(p3xy,(tx,ty),net3,[(ref,p3.GetNumber()),(tref,tnum)])
        if path: add_poly(path,net3); rec['pins']['3V3']={'mode':'pin_existing_via','via':(73.9,58.5),'pin':(tx,ty)}; rec['pin_direct']=True
        else: print('FAIL C108 direct'); rec['pins']['3V3']={'ok':False}; rec['pin_direct']=False
    elif ref=='__disabled__':
        # strap to adjacent C108 3V3 pad, which has direct path to U1 pin6 and its existing 3V3 via (73.9,58.5)
        target_pad=(70.85,58.50)
        path=try_path(p3xy,target_pad,net3,[(ref,p3.GetNumber()),('C108','2')])
        if path:
            add_poly(path,net3); rec['pins']['3V3']={'mode':'strap_C108_pin6_via','via':(73.9,58.5),'to':target_pad}; rec['pin_direct']=True
        else:
            print('FAIL C109 strap path'); rec['pins']['3V3']={'ok':False}; rec['pin_direct']=False
    elif ref=='C111':
        rec['pins']['3V3']={'mode':'existing_trace','via':(88.05,72.5)}; rec['pin_direct']=True
    else:
        res=find_target_via(p3xy,prect(p3),net3,ref,p3.GetNumber())
        if not res:
            print('FAIL',ref,'3V3',p3xy); rec['pins']['3V3']={'ok':False}; rec['pin_direct']=False
        else:
            mode,v,path=res; add_poly(path,net3)
            if mode=='new': add_via(v[0],v[1],net3)
            rec['pins']['3V3']={'mode':mode,'xy':p3xy,'via':v,'r':round(math.hypot(v[0]-p3xy[0],v[1]-p3xy[1]),2)}
            if ref!='C111':
                dpath=try_path(p3xy,(tx,ty),net3,[(ref,p3.GetNumber()),(tref,tnum)])
                if dpath: add_poly(dpath,net3); rec['pin_direct']=True
                else: rec['pin_direct']=False
    d=math.hypot(p3xy[0]-tx,p3xy[1]-ty); rec['pin_dist']=round(d,2)
    rec['ok']=('ok' not in rec['pins'].get('GND',{})) and ('ok' not in rec['pins'].get('3V3',{}))
    summary.append(rec)
    print(ref,'target',tref,tnum,'d',rec['pin_dist'],'direct',rec.get('pin_direct'),'ok',rec['ok'],'pins',{k:(v.get('mode'),v.get('via'),v.get('r')) for k,v in rec['pins'].items()})
print('SUMMARY',json.dumps(summary))
filler=pcbnew.ZONE_FILLER(b); print('fill',filler.Fill(b.Zones()))
pcbnew.SaveBoard(BOARD,b); print('saved')
