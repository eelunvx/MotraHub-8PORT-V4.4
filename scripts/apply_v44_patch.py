import pcbnew, json, sys
inp=sys.argv[1]; patch=sys.argv[2]; out=sys.argv[3]
b=pcbnew.LoadBoard(inp)
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
J=json.load(open(patch))['jobs']
nt=0; nv=0
for j in J:
    n=b.FindNet(j['net']); assert n is not None,j['net']
    for L,x1,y1,x2,y2,w in j['segs']:
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(n); b.Add(t); nt+=1
    for x,y in j['vias']:
        vi=pcbnew.PCB_VIA(b); vi.SetPosition(V(x,y)); vi.SetWidth(pcbnew.FromMM(0.6)); vi.SetDrill(pcbnew.FromMM(0.3)); vi.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); vi.SetNet(n); b.Add(vi); nv+=1
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(out); print('saved',out,'tracks+',nt,'vias+',nv)
