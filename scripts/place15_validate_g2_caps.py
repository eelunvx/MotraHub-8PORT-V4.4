import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read(); ns={'b':b}
exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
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
cands={'C112':(42.7,26.45,0),'C113':(74.7,26.45,0),'C114':(106.7,26.45,0),'C115':(131.7,33.05,90),'C116':(27.7,107.6,90),'C117':(64.4,105.35,0),'C118':(91.45,106.3,90),'C119':(123.7,108.05,90)}
for ref,(cx,cy,rot) in cands.items():
    bad=[]
    for which in (1,2):
        r=pad_rect(cx,cy,rot,which)
        for pd in pads:
            if ov(r,pd['r'],0.2): bad.append(('pad',which,pd['ref'],pd['num'],round(ns['rect_dist'](pd['r'],(r[0]+r[2])/2,(r[1]+r[3])/2),2)))
        for v in vias:
            if ns['rect_dist'](r,v['x'],v['y'])<0.5: bad.append(('via',which,v['net'],round(ns['rect_dist'](r,v['x'],v['y']),2)))
        for sg in segs:
            if sg['layer']!='F.Cu': continue
            if ns['seg_rect'](sg['p1'],sg['p2'],r,sg['w']/2+0.2): bad.append(('trk',which,sg['net'],sg['p1'],sg['p2']))
    print(ref,'bad',bad[:4],'n',len(bad))
