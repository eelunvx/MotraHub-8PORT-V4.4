import pcbnew, sys
inp,out=sys.argv[1],sys.argv[2]; nets=set(sys.argv[3:])
b=pcbnew.LoadBoard(inp); ALL=list(b.GetTracks()); rem_t=rem_v=0
for t in ALL:
    if t.GetNetname() in nets:
        if isinstance(t,pcbnew.PCB_VIA): rem_v+=1
        else: rem_t+=1
        b.Remove(t)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save(out)
print('ripup',sorted(nets),'tracks',rem_t,'vias',rem_v)
