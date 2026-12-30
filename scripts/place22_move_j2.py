import pcbnew, math
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
fp=b.FindFootprintByReference('J2'); assert fp
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(3.65),pcbnew.FromMM(58.0)))
fp.SetOrientationDegrees(270.0)
print('J2 moved:',mm(fp.GetPosition().x),mm(fp.GetPosition().y),fp.GetOrientationDegrees())
def near(a,b,t=0.03): return abs(a-b)<=t
rip_nets={'USB_CC1':12.17,'USB_CC2':12.17,'USB_VBUS_SENSE':13.30,'USB_DP':12.20,'USB_DM':12.20}
to_remove=[]; removed=[]
tracks=list(b.GetTracks())
for t in tracks:
    n=t.GetNetname(); name=t.GetClass(); reason=None; coords=None
    if n in rip_nets:
        if name=='PCB_VIA':
            x,y=mm(t.GetPosition().x),mm(t.GetPosition().y); coords=(x,y)
            if x < rip_nets[n] and 50<y<68: reason='local'
        elif name=='PCB_TRACK':
            x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)); coords=(x1,y1,x2,y2)
            if min(x1,x2) < rip_nets[n] and 50<min(y1,y2) and max(y1,y2)<68: reason='local'
    elif n=='GND':
        if name=='PCB_VIA':
            x,y=mm(t.GetPosition().x),mm(t.GetPosition().y); coords=(x,y)
            if near(x,3.5) and (near(y,51.5) or near(y,64.5)): reason='old_j2_gnd'
        elif name=='PCB_TRACK':
            x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)); coords=(x1,y1,x2,y2)
            if max(x1,x2)<=3.8 and 50<min(y1,y2) and max(y1,y2)<66: reason='old_j2_gnd'
    elif n=='CHASSIS_GND' and name=='PCB_TRACK' and t.GetLayerName()=='B.Cu':
        x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)); coords=(x1,y1,x2,y2)
        if max(y1,y2)>48.6: reason='old_j2_shell'
    if reason:
        to_remove.append(t); removed.append((name,n,reason,coords))
print('to_remove',len(removed))
for t in to_remove: b.Remove(t)
for r in removed: print(' ',r)
for p in fp.Pads():
    print('PAD',p.GetNumber(),round(mm(p.GetPosition().x),3),round(mm(p.GetPosition().y),3),p.GetNetname())
b.Save(P)
