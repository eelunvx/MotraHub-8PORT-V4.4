import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
pads=[];vias=[];segs=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if not (pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu)): continue
        bb=pad.GetBoundingBox(); pads.append((fp.GetReference(),pad.GetNumber(),pad.GetNetname(),(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6))
    else:
        s=t.GetStart();e=t.GetEnd();segs.append((t.GetNetname(),t.GetLayerName(),(s.x/1e6,s.y/1e6),(e.x/1e6,e.y/1e6),t.GetWidth()/1e6))
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def check_via(x,y,net,own,ownpad):
    print('VIA',x,y,net)
    for ref,num,pnet,r in pads:
        if (ref,num)==ownpad: continue
        if rect_dist(r,x,y)<0.5: print(' pad clash',ref,num,pnet,tuple(round(v,2) for v in r),round(rect_dist(r,x,y),3))
    for vnet,vx,vy in vias:
        if vnet==net: continue
        if math.hypot(vx-x,vy-y)<0.8: print(' via clash',vnet,round(vx,2),round(vy,2),round(math.hypot(vx-x,vy-y),2))
    for snet,layer,p1,p2,w in segs:
        if snet==net: continue
        if pt_seg((x,y),p1,p2)<0.3+w/2+0.2: print(' trk clash',snet,layer,p1,p2,round(pt_seg((x,y),p1,p2),3))
check_via(70.09,57.81,'GND',('C108','1'),('C108','1'))
check_via(70.19,57.8,'GND',('C108','1'),('C108','1'))
check_via(70.23,60.49,'3V3',('C109','2'),('C109','2'))
check_via(70.21,60.5,'3V3',('C109','2'),('C109','2'))
check_via(75.0,70.92,'3V3',('C110','2'),('C110','2'))
# path for C110 3V3 to existing via 75.0,70.92
print('--- existing 3V3 via path blockers C110 pad(75.8,71.35)->(75.0,70.92)')
p1=(75.8,71.35); p2=(75.0,70.92)
for ref,num,pnet,r in pads:
    if (ref,num) in [('C110','2')]: continue
    if pnet=='3V3': continue
    # crude bbox line sample
    for i in range(21):
        t=i/20; x=p1[0]+(p2[0]-p1[0])*t; y=p1[1]+(p2[1]-p1[1])*t
        if r[0]-0.3<=x<=r[2]+0.3 and r[1]-0.3<=y<=r[3]+0.3: print(' pad',ref,num,pnet);break
for snet,layer,a,c,w in segs:
    if snet=='3V3' or layer!='F.Cu': continue
    if pt_seg(p2,a,c)<0.3 or pt_seg(p1,a,c)<0.3: print(' trk',snet,a,c)
