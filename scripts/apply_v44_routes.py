import pcbnew, json, sys
inp=sys.argv[1]; routes=sys.argv[2]; out=sys.argv[3]
b=pcbnew.LoadBoard(inp)
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
R=json.load(open(routes))
for t in R['tracks']:
    n=b.FindNet(t['net'])
    if n is None: print('missing net',t['net']); continue
    tr=pcbnew.PCB_TRACK(b); tr.SetStart(V(t['x1'],t['y1'])); tr.SetEnd(V(t['x2'],t['y2'])); tr.SetWidth(pcbnew.FromMM(t['w'])); tr.SetLayer(pcbnew.F_Cu if t['layer']=='F' else pcbnew.B_Cu); tr.SetNet(n); b.Add(tr)
for v in R['vias']:
    n=b.FindNet(v['net'])
    vi=pcbnew.PCB_VIA(b); vi.SetPosition(V(v['x'],v['y'])); vi.SetWidth(pcbnew.FromMM(0.6)); vi.SetDrill(pcbnew.FromMM(0.3)); vi.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); vi.SetNet(n); b.Add(vi)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(out); print('saved',out,'tracks',len(R['tracks']),'vias',len(R['vias']))
