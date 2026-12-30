import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read(); ns={'b':b}
pre=src.split("# 1) reroute")[0] + src[src.index('def find_target_via'):src.index('summary=[]')]
exec(pre.replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
pads,vias,segs=ns['get_items']()
def ov(a,b,cl=0): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
targets={'P0':(42.7,25.7),'P1':(74.7,25.7),'P2':(106.7,25.7),'P3':(130.7,32.8),'P4':(28.7,107.6),'P5':(64.4,104.6),'P6':(92.2,106.3),'P7':(124.2,106.3)}
fp0=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
for port,(tx,ty) in targets.items():
    res=None
    cands=[]
    for rot in (0,90,180,270):
        p1=next(p for p in fp0.Pads() if p.GetNumber()=='1'); p2=next(p for p in fp0.Pads() if p.GetNumber()=='2')
        for ix in range(-10,11):
            for iy in range(-10,11):
                cx=round(tx+ix*0.25,2); cy=round(ty+iy*0.25,2)
                fp=pcbnew.FOOTPRINT(fp0); fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
                p1=next(p for p in fp.Pads() if p.GetNumber()=='1'); p2=next(p for p in fp.Pads() if p.GetNumber()=='2')
                bb=p1.GetBoundingBox(); r1=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
                bb=p2.GetBoundingBox(); r2=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
                ok=True
                for r in (r1,r2):
                    for pd in pads:
                        if ov(r,pd['r'],0.18): ok=False;break
                    if ok:
                        for v in vias:
                            if ns['rect_dist'](r,v['x'],v['y'])<0.45: ok=False;break
                    if not ok:break
                if ok: cands.append((math.hypot(cx-tx,cy-ty),cx,cy,rot,(r1,r2),p1,p2))
            # not break; collect all
    cands.sort(key=lambda x:x[0])
    for d,cx,cy,rot,(r1,r2),p1,p2 in cands[:40]:
        c1=(p1.GetPosition().x/1e6,p1.GetPosition().y/1e6); c2=(p2.GetPosition().x/1e6,p2.GetPosition().y/1e6)
        a=ns['find_target_via'](c1,r1,b.FindNet('3V3'),'G2X','1')
        if not a: continue
        bb=ns['find_target_via'](c2,r2,b.FindNet('GND'),'G2X','2')
        if not bb: continue
        res=(round(d,2),cx,cy,rot,a,bb); break
    print(port,'RESULT',res)
