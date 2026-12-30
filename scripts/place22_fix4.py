import pcbnew, math, os
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def addtr(nm,x1,y1,x2,y2,L,w):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(b.FindNet(nm)); b.Add(t)
# 1) board text J2 move to clear area above connector
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetText()=='J2' and d.GetLayerName()=='F.Silkscreen':
        d.SetPosition(V(4.5,51.7)); print('moved drawing J2')
# 2) DM meander near x29..32 (replace long 16.2->35 segment)
target=None
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and t.GetNetname()=='USB_DM' and t.GetLayerName()=='F.Cu':
        x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
        if abs(min(x1,x2)-16.2)<0.01 and abs(max(x1,x2)-35.0)<0.01:
            target=t; print('found DM long',x1,y1,x2,y2); break
assert target
b.Remove(target)
y_at=lambda x:56.9+(56.331-56.9)*(x-16.2)/18.8
P1=(29,y_at(29)); P2=(32,y_at(32))
top=55.39621041772949; bot=56.25
pts=[P1,(29.25,bot),(29.25,top),(29.75,top),(29.75,bot),
     (30.35,bot),(30.35,top),(30.85,top),(30.85,bot),
     (31.35,bot),(31.35,top),(31.85,top),(31.85,bot),P2]
# split:16.2->P1, meander, P2->35
chain=[(16.2,56.9)]+pts+[(35.0,56.331)]
for a,c in zip(chain,chain[1:]): addtr('USB_DM',a[0],a[1],c[0],c[1],'F',0.18)
# 3) sync lib footprint
fp=b.FindFootprintByReference('J2')
fp2=fp.Duplicate(); fp2.SetOrientationDegrees(0); fp2.SetPosition(pcbnew.VECTOR2I(0,0))
lib='/work/lib/CTRL-8PORT.pretty'
plug=pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP)
plug.FootprintSave(lib,fp2)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(P)
# lengths
netlen={}
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and t.GetNetname() in ('USB_DP','USB_DM'):
        x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
        netlen[t.GetNetname()]=netlen.get(t.GetNetname(),0)+math.hypot(x2-x1,y2-y1)
print('LEN', {k:round(v,3) for k,v in netlen.items()}, 'diff', round(netlen['USB_DP']-netlen['USB_DM'],3))
