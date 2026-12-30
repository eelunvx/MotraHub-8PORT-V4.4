import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read()
pre=src.split("# 1) reroute")[0] + src[src.index('def find_target_via'):src.index('summary=[]')]
ns={'b':b}; exec(pre.replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
n3=b.FindNet('3V3'); ng=b.FindNet('GND'); pads,vias,segs=ns['get_items']()
crt=[]
for fp in b.GetFootprints():
    cy=fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        bb=cy.BBox(); crt.append((fp.GetReference(),(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)))

def ov(a,b,cl=0): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
def pad_geom(cx,cy,rot):
    # returns rect1,rect2,center1,center2 using verified KiCad rotation
    if rot==0: c1=(cx-0.48,cy); c2=(cx+0.48,cy); hw,hh=0.28,0.31
    elif rot==180: c1=(cx+0.48,cy); c2=(cx-0.48,cy); hw,hh=0.28,0.31
    elif rot==90: c1=(cx,cy+0.48); c2=(cx,cy-0.48); hw,hh=0.31,0.28
    else: c1=(cx,cy-0.48); c2=(cx,cy+0.48); hw,hh=0.31,0.28
    def rect(c): return (c[0]-hw,c[1]-hh,c[0]+hw,c[1]+hh)
    return rect(c1),rect(c2),c1,c2
def seg_clear_extra(p1,p2,other,netw=0.25):
    # existing board seg_clear already called; also avoid other cap pad
    return not ns['seg_rect'](p1,p2,other,netw/2+0.2)
def find_via(cxy,own,other,net):
    for ir in range(6,21):
        r=ir*0.1
        for ang in range(0,360,10):
            x=round(cxy[0]+r*math.cos(math.radians(ang)),2); y=round(cxy[1]+r*math.sin(math.radians(ang)),2)
            if ns['rect_dist'](own,x,y)<0.3+0.15: continue
            if ns['rect_dist'](other,x,y)<0.3+0.21: continue
            if not ns['via_clear'](x,y,net): continue
            path=ns['try_path'](cxy,(x,y),net,[('G2F','*')])
            if not path: continue
            if not all(seg_clear_extra(a,c,other) for a,c in zip(path,path[1:])): continue
            return (x,y,path)
    return None
targets={'P0':(42.7,25.7),'P1':(74.7,25.7),'P2':(106.7,25.7),'P3':(130.7,32.8),'P4':(28.7,107.6),'P5':(64.4,104.6),'P6':(92.2,106.3),'P7':(124.2,106.3)}
for port,(tx,ty) in targets.items():
    lp=[x for x in pads if ov(x['r'],(tx-7,ty-7,tx+7,ty+7),0)]
    lv=[x for x in vias if tx-7<=x['x']<=tx+7 and ty-7<=x['y']<=ty+7]
    ls=[x for x in segs if x['layer']=='F.Cu' and not (max(x['p1'][0],x['p2'][0])+0.4<tx-7 or min(x['p1'][0],x['p2'][0])-0.4>tx+7 or max(x['p1'][1],x['p2'][1])+0.4<ty-7 or min(x['p1'][1],x['p2'][1])-0.4>ty+7)]
    cands=[]
    for rot in (0,90,180,270):
        for ix in range(-14,15):
            for iy in range(-14,15):
                cx=round(tx+ix*0.25,2); cy=round(ty+iy*0.25,2); d=math.hypot(cx-tx,cy-ty)
                if d<=4.0: cands.append((d,cx,cy,rot))
    cands.sort(); res=None
    for d,cx,cy,rot in cands:
        r1,r2,c1,c2=pad_geom(cx,cy,rot); ok=True
        hcxl=0.955 if rot in (0,180) else 0.5; hcyl=0.5 if rot in (0,180) else 0.955
        cr=(cx-hcxl,cy-hcyl,cx+hcxl,cy+hcyl)
        for ref,cb in crt:
            if ov(cr,cb,0): ok=False;break
        if not ok: continue
        for r in (r1,r2):
            for pd in lp:
                if ov(r,pd['r'],0.2): ok=False;break
            if ok:
                for v in lv:
                    if ns['rect_dist'](r,v['x'],v['y'])<0.3+0.201: ok=False;break
            if ok:
                for sg in ls:
                    if ns['seg_rect'](sg['p1'],sg['p2'],r,sg['w']/2+0.2): ok=False;break
            if not ok:break
        if not ok: continue
        a=find_via(c1,r1,r2,n3)
        if not a: continue
        bb=find_via(c2,r2,r1,ng)
        if not bb: continue
        if math.hypot(a[0]-bb[0],a[1]-bb[1])<0.85: continue
        res=(round(d,2),cx,cy,rot,c1,c2,a,bb); break
    print(port,'RESULT',res,flush=True)
