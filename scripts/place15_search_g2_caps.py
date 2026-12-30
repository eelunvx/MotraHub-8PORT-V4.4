import pcbnew, math, collections
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read(); ns={'b':b}
exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
# rebuild items once
ns2={'b':b}; exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns2)
pads,vias,segs=ns2['get_items']()
def ov(a,b,cl=0): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
# transition target coords found earlier
targets={'P0':(42.7,25.7),'P1':(74.7,25.7),'P2':(106.7,25.7),'P3':(130.7,32.8),'P4':(28.7,107.6),'P5':(64.4,104.6),'P6':(92.2,106.3),'P7':(124.2,106.3)}
fp0=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
def padbox(fp,p):
    bb=p.GetBoundingBox(); return (bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
for port,(tx,ty) in targets.items():
    found=[]
    for rot in (0,90,180,270):
        for ix in range(-10,11):
            for iy in range(-10,11):
                cx=round(tx+ix*0.25,2); cy=round(ty+iy*0.25,2)
                fp=pcbnew.FOOTPRINT(fp0); fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
                p1=next(p for p in fp.Pads() if p.GetNumber()=='1'); p2=next(p for p in fp.Pads() if p.GetNumber()=='2')
                r1=padbox(fp,p1); r2=padbox(fp,p2)
                # rough strict placement clearance against all copper items on F.Cu/B.Cu (all pads/vias/F.Cu tracks)
                ok=True
                for r in (r1,r2):
                    for pd in pads:
                        if ov(r,pd['r'],0.18): ok=False;break
                    if not ok:break
                    for v in vias:
                        if ns['rect_dist'](r,v['x'],v['y'])<0.3+0.15: ok=False;break
                    if not ok:break
                if not ok: continue
                # route/pad vias
                c1=((r1[0]+r1[2])/2,(r1[1]+r1[3])/2); c2=((r2[0]+r2[2])/2,(r2[1]+r2[3])/2)
                res1=ns['find_target_via'](c1,r1,b.FindNet('3V3'),'NEW1','1') if False else None
                found.append((round(math.hypot(cx-tx,cy-ty),2),cx,cy,rot,c1,c2))
                break
            if found: break
        if found: break
    print(port,'first geometric fit',found[:1])
