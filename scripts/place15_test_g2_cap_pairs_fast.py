import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read()
pre=src.split("# 1) reroute")[0] + src[src.index('def find_target_via'):src.index('summary=[]')]
ns={'b':b}; exec(pre.replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
n3=b.FindNet('3V3'); ng=b.FindNet('GND')
pairs={'P0':(43.27,26.27,42.14,26.68),'P1':(75.27,26.27,74.14,26.68),'P2':(107.27,26.27,106.14,26.68),'P3':(131.40,32.80,131.56,33.69),'P4':(27.80,107.60,27.59,108.78),'P5':(64.97,105.17,63.77,105.17),'P6':(91.63,106.87,91.42,105.69),'P7':(123.63,106.87,123.42,108.05)}
for p,(x3,y3,xg,yg) in pairs.items(): ns['add_via'](x3,y3,n3); ns['add_via'](xg,yg,ng)
pads,vias,segs=ns['get_items']()
def ov(a,b,cl=0): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
def pad_rect(cx,cy,rot,which):
    # pad centers at +-0.48 along x (rot0); pad half 0.28 x 0.31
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
for port,(x3,y3,xg,yg) in pairs.items():
    mx=(x3+xg)/2; my=(y3+yg)/2; found=[]
    for rot in (0,90,180,270):
        for ix in range(-10,11):
            for iy in range(-10,11):
                cx=round(mx+ix*0.2,2); cy=round(my+iy*0.2,2)
                r1=pad_rect(cx,cy,rot,1); r2=pad_rect(cx,cy,rot,2)
                ok=True
                for r in (r1,r2):
                    for pd in pads:
                        if ov(r,pd['r'],0.16): ok=False;break
                    if ok:
                        for v in vias:
                            if ns['rect_dist'](r,v['x'],v['y'])<0.3+0.16: ok=False;break
                    if ok:
                        for sg in segs:
                            if sg['layer']!='F.Cu': continue
                            hit=False
                            if max(sg['p1'][0],sg['p2'][0])+sg['w']/2+0.16<r[0] or min(sg['p1'][0],sg['p2'][0])-sg['w']/2-0.16>r[2] or max(sg['p1'][1],sg['p2'][1])+sg['w']/2+0.16<r[1] or min(sg['p1'][1],sg['p2'][1])-sg['w']/2-0.16>r[3]: continue
                            for i in range(11):
                                t=i/10; x=sg['p1'][0]+(sg['p2'][0]-sg['p1'][0])*t; y=sg['p1'][1]+(sg['p2'][1]-sg['p1'][1])*t
                                if r[0]-sg['w']/2-0.16<=x<=r[2]+sg['w']/2+0.16 and r[1]-sg['w']/2-0.16<=y<=r[3]+sg['w']/2+0.16: hit=True;break
                            if hit: ok=False;break
                    if not ok:break
                if not ok: continue
                c1=(cx+(-0.48 if rot in (0,90) else 0.48), cy) if rot==0 else None
                # actual pad centers by transform
                def ctr(which):
                    sx=-0.48 if which==1 else 0.48
                    if rot==0: return (cx+sx,cy)
                    if rot==90: return (cx,cy+sx)
                    if rot==180: return (cx-sx,cy)
                    return (cx,cy-sx)
                c1=ctr(1); c2=ctr(2)
                pa=ns['try_path'](c1,(x3,y3),n3,[('G2','1')])
                if not pa: continue
                pb=ns['try_path'](c2,(xg,yg),ng,[('G2','2')])
                if not pb: continue
                found.append((round(math.hypot(cx-mx,cy-my),2),cx,cy,rot,c1,c2,pa,pb))
                break
            if found: break
        if found: break
    print(port,'RESULT',found[:1],flush=True)
