import pcbnew, math, json
BOARD='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(BOARD)
net3=b.FindNet('3V3'); netg=b.FindNet('GND')
# (ref, cx, cy, rot, target_x, target_y, target_pin_ref, target_pin_num)
caps=[
 ('C100',29.29,37.02,0,30.69,37.02,'U2','14'),
 ('C101',61.29,37.02,0,62.69,37.02,'U3','14'),
 ('C102',93.29,37.02,0,94.69,37.02,'U4','14'),
 ('C103',125.29,37.02,0,126.69,37.02,'U5','14'),
 ('C104',39.71,91.97,0,41.11,91.97,'U6','14'),
 ('C105',71.71,91.97,0,73.11,91.97,'U7','14'),
 ('C106',103.71,91.97,0,105.11,91.97,'U8','14'),
 ('C107',135.71,91.97,0,137.11,91.97,'U9','14'),
 ('C108',71.92,57.70,0,72.325,58.5,'U1','6'),
 ('C109',75.80,69.27,90,75.0,69.675,'U1','28'),
 ('C110',86.80,68.88,0,86.0,69.675,'U1','50'),
 ('C111',75.80,54.73,90,74.0,54.325,'U1','100'),
]
# geometry helpers
def get_items():
    pads=[]; vias=[]; segs=[]
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            bb=pad.GetBoundingBox(); pads.append({'ref':fp.GetReference(),'num':pad.GetNumber(),'net':pad.GetNetname(),'r':(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)})
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            p=t.GetPosition(); vias.append({'net':t.GetNetname(),'x':p.x/1e6,'y':p.y/1e6,'d':0.6})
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
    # sample to be safe
    best=min(pt_seg(a,c,d),pt_seg(b,c,d),pt_seg(c,a,b),pt_seg(d,a,b))
    for i in range(1,10):
        t=i/10; p=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
        best=min(best,pt_seg(p,c,d),pt_seg(p,a,b)*0+pt_seg(p,c,d))
    for i in range(1,10):
        t=i/10; p=(c[0]+(d[0]-c[0])*t,c[1]+(d[1]-c[1])*t)
        best=min(best,pt_seg(p,a,b))
    return best
def seg_rect(p1,p2,r,cl):
    x1,y1=p1; x2,y2=p2
    if max(x1,x2)+cl<r[0] or min(x1,x2)-cl>r[2] or max(y1,y2)+cl<r[1] or min(y1,y2)-cl>r[3]: return False
    for i in range(41):
        t=i/40; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        if r[0]-cl<=x<=r[2]+cl and r[1]-cl<=y<=r[3]+cl: return True
    return False
def seg_clear(p1,p2,net,w,ignore_pads):
    pads,vias,segs=get_items(); cl=0.16
    for pd in pads:
        if (pd['ref'],pd['num']) in ignore_pads: continue
        if seg_rect(p1,p2,pd['r'],w/2+cl): return False
    for v in vias:
        if math.hypot(v['x']-p1[0],v['y']-p1[1])<0.4 or math.hypot(v['x']-p2[0],v['y']-p2[1])<0.4: continue
        if pt_seg((v['x'],v['y']),p1,p2)<0.3+w/2+0.2: return False
    for sg in segs:
        if sg['layer']!='F.Cu': continue
        if sg['net']==net: continue
        if seg_seg(p1,p2,sg['p1'],sg['p2'])<w/2+sg['w']/2+cl: return False
    return True
def via_clear(x,y,net):
    if not (x>=1.0 and y>=1.0 and x<=159.0 and y<=129.0): return False
    pads,vias,segs=get_items(); rad=0.3
    for pd in pads:
        if rect_dist(pd['r'],x,y)<rad+0.2: return False
    for v in vias:
        if v['net']==net: continue
        if math.hypot(v['x']-x,v['y']-y)<0.6+0.2: return False
    for sg in segs:
        if sg['net']==net: continue
        if pt_seg((x,y),sg['p1'],sg['p2'])<rad+sg['w']/2+0.2: return False
    return True
def add_track(p1,p2,net,w=0.25):
    tr=pcbnew.PCB_TRACK(b); tr.SetStart(pcbnew.VECTOR2I_MM(*p1)); tr.SetEnd(pcbnew.VECTOR2I_MM(*p2)); tr.SetWidth(int(w*1e6)); tr.SetLayer(pcbnew.F_Cu); tr.SetNet(net); b.Add(tr)
def add_via(x,y,net):
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I_MM(x,y)); v.SetWidth(int(0.6e6)); v.SetDrill(int(0.3e6)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(net); b.Add(v)
def find_via(pad_xy,pad_rect,net,ignore_pads,prefer_angle=None):
    best=None
    for ir in range(8,23):
        r=ir*0.1
        angles=list(range(0,360,10))
        if prefer_angle is not None: angles=sorted(angles,key=lambda a:min(abs(a-prefer_angle),360-abs(a-prefer_angle)))
        for ang in angles:
            x=round(pad_xy[0]+r*math.cos(math.radians(ang)),2); y=round(pad_xy[1]+r*math.sin(math.radians(ang)),2)
            # own pad clearance: via radius 0.3 + pad? ignore own pad; require center outside own pad expanded by 0.45
            if rect_dist(pad_rect,x,y)<0.3+0.22: continue
            if not via_clear(x,y,net): continue
            if not seg_clear(pad_xy,(x,y),net,0.25,ignore_pads): continue
            return (x,y)
    return None
# add footprints
targets={}
for ref,cx,cy,rot,tx,ty,tref,tnum in caps:
    fp=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
    fp.SetFPID(pcbnew.LIB_ID('CTRL-8PORT','C_0402_1005Metric'))
    fp.SetReference(ref); fp.SetValue('100nF/25V')
    fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
    # assign nets by proximity to target pin
    pads=sorted(fp.Pads(), key=lambda p: math.hypot(p.GetPosition().x/1e6-tx,p.GetPosition().y/1e6-ty))
    # avoid two pads same distance (shouldn't happen)
    pads[0].SetNet(net3); pads[1].SetNet(netg)
    b.Add(fp)
    targets[ref]={'fp':fp,'target':(tx,ty),'tref':tref,'tnum':tnum,'pads':{p.GetNumber():p for p in fp.Pads()}}
print('footprints added')

for ref,cx,cy,rot,tx,ty,tref,tnum in caps:
    fp=targets[ref]['fp']
    for p in fp.Pads():
        net = net3 if p.GetNetname()=='3V3' else netg
        xy=(p.GetPosition().x/1e6,p.GetPosition().y/1e6)
        bb=p.GetBoundingBox(); pr=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
        spots=[]
        for ir in range(8,31):
            r=ir*0.1
            for ang in range(0,360,10):
                x=round(xy[0]+r*math.cos(math.radians(ang)),2); y=round(xy[1]+r*math.sin(math.radians(ang)),2)
                if rect_dist(pr,x,y)<0.52: continue
                if via_clear(x,y,net): spots.append((round(r,2),x,y,ang))
            if spots: break
        print(ref,p.GetNumber(),p.GetNetname(),xy,'via_clear best',spots[:3])
