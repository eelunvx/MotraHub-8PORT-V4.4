import pcbnew, math, statistics, json
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def segs(net, layer):
    out=[]
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA' or t.GetLayer()!=layer or t.GetNetname()!=net: continue
        s=t.GetStart(); e=t.GetEnd(); out.append(((s.x/1e6,s.y/1e6),(e.x/1e6,e.y/1e6),t.GetWidth()/1e6))
    return out
def pt_seg(p,a,c):
    px,py=p; x1,y1=a; x2,y2=c; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
# approximate parallel pair spacing: sample midpoints of segments and distance to opposite-net segments on B.Cu; collect local spacing where segments roughly parallel
vals=[]
for port in range(8):
    for kind in ('TX','RX'):
        p=segs(f'P{port}_{kind}_P',pcbnew.B_Cu); n=segs(f'P{port}_{kind}_N',pcbnew.B_Cu)
        if not p or not n: continue
        # for each p segment, find min distance to n segments at its midpoint (only if midpoint projects within n seg)
        for a,c,w in p:
            mx,my=(a[0]+c[0])/2,(a[1]+c[1])/2
            best=None
            for a2,c2,w2 in n:
                dx=c[0]-a[0]; dy=c[1]-a[1]; L=math.hypot(dx,dy)
                if L<0.3: continue
                # require directions roughly parallel
                dx2=c2[0]-a2[0]; dy2=c2[1]-a2[1]; L2=math.hypot(dx2,dy2)
                if L2<0.3: continue
                cosang=abs(dx*dx2+dy*dy2)/(L*L2)
                if cosang<0.85: continue
                d=pt_seg((mx,my),a2,c2)
                if best is None or d<best: best=d
            if best is not None and 0.15<best<1.5:
                vals.append(best-0.15)
# Deduplicate narrow near-parallel
vals=sorted(vals)
if vals:
    print('n',len(vals),'gap_mm min/median/max',round(vals[0],2),round(statistics.median(vals),2),round(vals[-1],2))
# microstrip coupled 2D empirical estimate; calibrate to place13 model scale 0.968
def z0_se(w,h,t,er):
    # Hammerstad-Jensen with thickness correction: effective width
    u=w/h
    ee=(er+1)/2+(er-1)/2/math.sqrt(1+12/u)
    if u<=1:
        z=60/math.sqrt(ee)*math.log(8/u+u/4)
    else:
        z=120*math.pi/(math.sqrt(ee)*(u+1.393+0.667*math.log(u+1.444)))
    # thickness correction (simple effective width increase t/pi * ln(1+4e/(t/h*coth...))): approximate w_eff=w + t/pi*(1+ln(2*h/t))
    we=w + t/math.pi*(1+math.log(2*h/t))
    u=we/h
    ee=(er+1)/2+(er-1)/2/math.sqrt(1+12/u)
    z=(60/math.sqrt(ee)*math.log(8/u+u/4)) if u<=1 else (120*math.pi/(math.sqrt(ee)*(u+1.393+0.667*math.log(u+1.444))))
    return z
def zdiff(w,s,h=0.0994,t=0.035,er=4.1):
    z0=z0_se(w,h,t,er)
    f=1-0.48*math.exp(-0.96*s/h)
    return 2*z0*f*0.968   # calibrate to place13 reference 0.132/0.203->100 ohm nominal model
for w in (0.13,0.15):
    for s in (0.27,0.30,0.53):
        print('w',w,'s',s,'Zdiff_nom',round(zdiff(w,s),1))
# use actual median/range
if vals:
    med=statistics.median(vals); lo=vals[max(0,int(len(vals)*0.1))]; hi=vals[min(len(vals)-1,int(len(vals)*0.9))]
    print('actual gaps p10/median/p90',round(lo,2),round(med,2),round(hi,2),'Zdiff',round(zdiff(0.15,med),1),'range',round(zdiff(0.15,hi),1),round(zdiff(0.15,lo),1))
