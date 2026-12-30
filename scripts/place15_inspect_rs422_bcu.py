import pcbnew, collections, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
lens=collections.defaultdict(float); segs=collections.defaultdict(list)
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA' or t.GetLayer()!=pcbnew.B_Cu: continue
    nm=t.GetNetname(); s=t.GetStart(); e=t.GetEnd(); a=(s.x/1e6,s.y/1e6); c=(e.x/1e6,e.y/1e6)
    l=math.hypot(c[0]-a[0],c[1]-a[1]); lens[nm]+=l; segs[nm].append((l,a,c,t.GetWidth()/1e6))
for nm in sorted(lens):
    if any(k in nm.upper() for k in ['RS','422','A','B','TX','RX','DIF','P','N']) and lens[nm]>2:
        pass
print('top B.Cu nets by length touching x<40 or x>120 near ports:')
for nm,tot in sorted(lens.items(), key=lambda x:-x[1]):
    if any(any(v<32 or v>128 for v in p) for l,a,c,w in segs[nm] for p in (a,c)):
        print(f'{nm:29s} len={tot:6.1f} segs={len(segs[nm])} widths={sorted(set(round(w,2) for *_,w in segs[nm]))} xs={round(min(min(a[0],c[0]) for _,a,c,_ in segs[nm]),1)}-{round(max(max(a[0],c[0]) for _,a,c,_ in segs[nm]),1)}')
