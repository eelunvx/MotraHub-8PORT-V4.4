import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
n=b.FindNet('RESET_BTN')
t=pcbnew.PCB_TRACK(b); t.SetStart(V(75.0,54.325)); t.SetEnd(V(75.3,56.5)); t.SetWidth(pcbnew.FromMM(0.2)); t.SetLayer(pcbnew.F_Cu); t.SetNet(n); b.Add(t)
vi=pcbnew.PCB_VIA(b); vi.SetPosition(V(75.3,56.5)); vi.SetWidth(pcbnew.FromMM(0.6)); vi.SetDrill(pcbnew.FromMM(0.3)); vi.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); vi.SetNet(n); b.Add(vi)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb'); print('added reset via')
