import pcbnew
b=pcbnew.LoadBoard('/work/audit/V44_place06a.kicad_pcb')
def mm(v): return round(v/1e6,4)
tails={
 ('SWCLK',(86.0,52.775),(86.0,53.1)),
 ('SYNC_DIR',(70.775,56.0),(71.1,56.0)),
 ('EXT_ADC',(78.5,70.9),(78.5,71.225)),
 ('U0_TX',(89.0,59.5),(89.225,59.5)),
 ('U1_TX',(84.5,71.0),(84.5,71.225)),
 ('U2_RX',(84.5,52.775),(84.5,53.1)),
 ('U3_RX',(82.5,52.775),(82.5,52.9)),
 ('U3_TX',(84.0,52.775),(84.0,53.0)),
 ('U4_RX',(70.775,63.5),(71.1,63.5)),
}
def same(a,b): return abs(a[0]-b[0])<0.006 and abs(a[1]-b[1])<0.006
n=0
for t in list(b.GetTracks()):
    if isinstance(t,pcbnew.PCB_VIA): continue
    net=t.GetNetname(); a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    for nn,p,q in tails:
        if net==nn and ((same(a,p) and same(c,q)) or (same(a,q) and same(c,p))):
            b.Remove(t); n+=1; print('removed',net,a,c); break
print('removed',n)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/audit/V44_place06b.kicad_pcb')
