import pcbnew, math, collections
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
trks=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
pads=[]; vias=[]
for fp in b.GetFootprints():
    for p in fp.Pads():
        x,y=pcbnew.ToMM(p.GetPosition()); sx,sy=pcbnew.ToMM(p.GetSize())
        pads.append((p.GetNetname(), p.GetLayerSet(), x, y, sx/2, sy/2,
                     p.m_Uuid.AsString(), fp.GetReference()+'.'+str(p.GetNumber()), p))
for v in b.GetTracks():
    if v.GetClass()=='PCB_VIA':
        x,y=pcbnew.ToMM(v.GetPosition()); r=v.GetWidth(pcbnew.F_Cu)/2e6
        vias.append((v.GetNetname(), x, y, r))

def terminal(t, pt):
    x,y=pt
    for net,ls,xc,yc,hw,hh,uid,name,p in pads:
        if net!=t.GetNetname() or not ls.Contains(t.GetLayer()): continue
        if abs(x-xc)<=hw+0.2 and abs(y-yc)<=hh+0.2 and p.HitTest(pcbnew.VECTOR2I(int(round(x*1e6)),int(round(y*1e6)))):
            return 'P:'+name+'#'+uid[:6]
    for net,xc,yc,r in vias:
        if net==t.GetNetname() and math.hypot(x-xc,y-yc)<=r+0.02:
            return 'V:(%.2f,%.2f)'%(xc,yc)
    return None

groups_by_net=collections.defaultdict(list)
for i,t in enumerate(trks): groups_by_net[(t.GetNetname(),t.GetLayer())].append(i)
fan_groups=[]; fan_track_ids=set()
for k,idxs in groups_by_net.items():
    pts=collections.defaultdict(list)
    for i in idxs:
        t=trks[i]
        a=pcbnew.ToMM(t.GetStart()); c=pcbnew.ToMM(t.GetEnd())
        ta=terminal(t,(a[0],a[1])); tc=terminal(t,(c[0],c[1]))
        if not ta: pts[(round(a[0],2),round(a[1],2))].append((i,tc))
        if not tc: pts[(round(c[0],2),round(c[1],2))].append((i,ta))
    for pt,inc in pts.items():
        if len(inc)>=2:
            others=[x[1] for x in inc]
            if all(o and o.startswith('P:') for o in others) and len(set(others))==1:
                ids=sorted(set(x[0] for x in inc))
                fan_groups.append((k[0],k[1],pt,ids,others[0]))
                fan_track_ids.update(ids)
print('detected fan groups:',len(fan_groups),'unique tracks:',len(fan_track_ids))
assert len(fan_groups)==23, len(fan_groups)
assert len(fan_track_ids)==69, len(fan_track_ids)
for net,lay,pt,ids,term in sorted(fan_groups,key=lambda x:(x[4],x[2])):
    print('FAN',term,net,'layer',lay,'tip',pt,'tracks',len(ids))
# remove selected track objects
to_remove=[trks[i] for i in sorted(fan_track_ids)]
for t in to_remove:
    b.Remove(t)
print('removed tracks:',len(to_remove))
# refill all zones (fixed zone order preserved)
filler=pcbnew.ZONE_FILLER(b)
ok=filler.Fill(b.Zones())
print('zone refill:',ok)
b.Save(PCB)
# verify saved board counts
b2=pcbnew.LoadBoard(PCB)
tr2=[t for t in b2.GetTracks() if t.GetClass()=='PCB_TRACK']
vi2=[t for t in b2.GetTracks() if t.GetClass()=='PCB_VIA']
print('saved tracks',len(tr2),'vias',len(vi2),'pads',sum(len(list(fp.Pads())) for fp in b2.GetFootprints()),'zones',len(list(b2.Zones())))
