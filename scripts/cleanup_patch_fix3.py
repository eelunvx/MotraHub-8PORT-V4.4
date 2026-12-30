import pcbnew, json
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def mm(v): return round(v/1e6,4)
def same(a,b,tol=0.004): return abs(a[0]-b[0])<tol and abs(a[1]-b[1])<tol
J=json.load(open('/work/audit/V44_patch_fix3.json'))['jobs']
remove=[]; remv=[]
for j in J:
    if j['net']=='NRST': continue
    for L,x1,y1,x2,y2,w in j['segs']: remove.append((j['net'],L,(x1,y1),(x2,y2)))
    for x,y in j['vias']: remv.append((j['net'],(x,y)))
ALL=list(b.GetTracks()); n=0
for t in ALL:
    nm=t.GetNetname()
    if isinstance(t,pcbnew.PCB_VIA):
        p=(mm(t.GetPosition().x),mm(t.GetPosition().y))
        for net,q in remv:
            if nm==net and same(p,q): b.Remove(t); n+=1; break
    else:
        L='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        for net,LL,q1,q2 in remove:
            if nm==net and L==LL and ((same(a,q1) and same(c,q2)) or (same(a,q2) and same(c,q1))):
                b.Remove(t); n+=1; break
print('cleanup removed',n)
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
