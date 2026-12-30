import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read()
pre=src.split("# 1) reroute")[0] + src[src.index('def find_target_via'):src.index('summary=[]')]
ns={'b':b}; exec(pre.replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
n3=b.FindNet('3V3'); ng=b.FindNet('GND')
pads,vias,segs=ns['get_items']()
def ov(a,b,cl=0): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
def pad_rect(cx,cy,rot,which):
    sx=-0.48 if which==1 else 0.48
    pts=[]
    for ux,uy in [(-0.28,-0.31),(0.28,-0.31),(0.28,0.31),(-0.28,0.31)]:
        dx=sx+ux; dy=uy
        if rot==0: X,Y=dx,dy
        elif rot==90: X,Y=-dy,dx
        elif rot==180: X,Y=-dx,-dy
        else: X,Y=dy,-dx
        pts.append((cx+X,cy+Y))
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    return (min(xs),min(ys),max(xs),max(ys))
def ctr(cx,cy,rot,which):
    sx=-0.48 if which==1 else 0.48
    if rot==0: return (cx+sx,cy)
    if rot==90: return (cx,cy+sx)
    if rot==180: return (cx-sx,cy)
    return (cx,cy-sx)
def find_via_near(cxy,rect,net,otherrect):
    for ir in range(6,21):
        r=ir*0.1
        for ang in range(0,360,10):
            x=round(cxy[0]+r*math.cos(math.radians(ang)),2); y=round(cxy[1]+r*math.sin(math.radians(ang)),2)
            if ns['rect_dist'](rect,x,y)<0.3+0.18: continue
            if ns['rect_dist'](otherrect,x,y)<0.3+0.19: continue
            if not ns['via_clear'](x,y,net): continue
            path=ns['try_path'](cxy,(x,y),net,[('G2C','*')])
            if path: return (x,y,path)
    return None
targets={'P0':(42.7,25.7),'P1':(74.7,25.7),'P2':(106.7,25.7),'P3':(130.7,32.8),'P4':(28.7,107.6),'P5':(64.4,104.6),'P6':(92.2,106.3),'P7':(124.2,106.3)}
for port,(tx,ty) in targets.items():
    lp=[x for x in pads if ov(x['r'],(tx-6,ty-6,tx+6,ty+6),0)]
    lv=[x for x in vias if tx-6<=x['x']<=tx+6 and ty-6<=x['y']<=ty+6]
    ls=[x for x in segs if x['layer']=='F.Cu' and ov((min(x['p1'][0],x['p2'][0])-0.3,min(x['p1'][1],x['p2'][1])-0.3,max(x['p1'][0],x['p2'][0])+0.3,max(x['p1'][1],x['p2'][1])+0.3),(tx-6,ty-6,tx+6,ty+6),0)]
    res=None
    for dtarget in [0.5*i for i in range(1,13)]:
        if res: break
        # coordinates roughly ring; simpler scan grid sorted by distance later
    cands=[]
    for rot in (0,90,180,270):
        for ix in range(-12,13):
            for iy in range(-12,13):
                cx=round(tx+ix*0.25,2); cy=round(ty+iy*0.25,2); d=math.hypot(cx-tx,cy-ty)
                if d>4.0: continue
                cands.append((d,cx,cy,rot))
    cands.sort()
    for d,cx,cy,rot in cands:
        r1=pad_rect(cx,cy,rot,1); r2=pad_rect(cx,cy,rot,2); ok=True
        for r in (r1,r2):
            for pd in lp:
                if ov(r,pd['r'],0.16): ok=False;break
            if ok:
                for v in lv:
                    if ns['rect_dist'](r,v['x'],v['y'])<0.3+0.16: ok=False;break
            if ok:
                for sg in ls:
                    if max(sg['p1'][0],sg['p2'][0])+sg['w']/2+0.16<r[0] or min(sg['p1'][0],sg['p2'][0])-sg['w']/2-0.16>r[2] or max(sg['p1'][1],sg['p2'][1])+sg['w']/2+0.16<r[1] or min(sg['p1'][1],sg['p2'][1])-sg['w']/2-0.16>r[3]: continue
                    for i in range(9):
                        t=i/8; x=sg['p1'][0]+(sg['p2'][0]-sg['p1'][0])*t; y=sg['p1'][1]+(sg['p2'][1]-sg['p1'][1])*t
                        if r[0]-sg['w']/2-0.16<=x<=r[2]+sg['w']/2+0.16 and r[1]-sg['w']/2-0.16<=y<=r[3]+sg['w']/2+0.16: ok=False;break
                    if not ok:break
            if not ok:break
        if not ok: continue
        c1=ctr(cx,cy,rot,1); c2=ctr(cx,cy,rot,2)
        a=find_via_near(c1,r1,n3,r2)
        if not a: continue
        bidx=find_via_near(c2,r2,ng,r1)
        if not bidx: continue
        # ensure vias not too close each other (<0.8 diff net)
        if math.hypot(a[0]-bidx[0],a[1]-bidx[1])<0.85: continue
        res=(round(d,2),cx,cy,rot,c1,c2,a,bidx); break
    print(port,'RESULT',res,flush=True)
