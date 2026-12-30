import pcbnew, json
b=pcbnew.LoadBoard('/work/audit/V44_blank.kicad_pcb')
def P(ref,x,y,rot=0):
    fp=b.FindFootprintByReference(ref)
    if fp is None:
        raise SystemExit('missing '+ref)
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    fp.SetOrientationDegrees(rot)
    fp.SetLocked(False)
# ---- board ports: 32 mm pitch, centered 160 mm ----
PORT_X=[32.0,64.0,96.0,128.0]
TOP_Y=8.5; BOT_Y=121.5
for i,x in enumerate(PORT_X):
    P(f'J{5+i}',x,TOP_Y,0)
    P(f'J{9+i}',x,BOT_Y,180)
# mounting holes
for ref,x,y in [('H1',5,5),('H2',155,5),('H3',5,125),('H4',155,125)]:
    P(ref,x,y,0)
# ---- per-port template ----
for i in range(8):
    x=PORT_X[i%4]
    top = i<4
    ch=i+0
    # eFuse: top rot0, bottom rot180 (mirror), all same relative to connector
    u_ref=f'U{10+i}'
    if top:
        P(u_ref,x+2.2,28.5,0)
        P(f'D{3+i}',x+7.35,19.5,0)         # TVS
        P(f'C{20+i}',x+7.8,24.5,0)         # 10uF
        P(f'C{28+i}',x-2.8,22.5,0)         # 100nF 20V bus
        P(f'C{12+i}',x+7.8,31.2,0)         # DVDT
        P(f'R{28+i}',x+7.8,29.3,0)         # ILIM
        P(f'R{36+i}',x-4.5,27.0,0)         # OVP top
        P(f'R{44+i}',x-4.5,29.0,0)         # OVP bottom
        P(f'R{68+i}',x-4.5,31.0,0)         # SHDN pullup
        P(f'U{2+i}',x+2.5,39.5,90)         # transceiver, RS422 up
        P(f'R{20+i}',x+1.0,33.7,0)         # 100R termination
        # LEDs + resistors near connector edge
        lr=52+2*i; ld=11+2*i
        P(f'R{lr}',x-10.0,18.4,0); P(f'D{ld}',x-6.2,18.4,180)
        P(f'R{lr+1}',x-10.0,21.1,0); P(f'D{ld+1}',x-6.2,21.1,180)
    else:
        P(u_ref,x-1.0,101.5,180)
        P(f'D{3+i}',x-7.35,110.5,180)
        P(f'C{20+i}',x-7.8,105.5,180)
        P(f'C{28+i}',x+2.8,107.5,180)
        P(f'C{12+i}',x-7.8,98.8,180)
        P(f'R{28+i}',x-7.8,100.7,180)
        P(f'R{36+i}',x+4.5,103.0,180)
        P(f'R{44+i}',x+4.5,101.0,180)
        P(f'R{68+i}',x+4.5,99.0,180)
        P(f'U{6+i-4}',x+2.5,89.5,270)      # U6..U9, RS422 down
        P(f'R{20+i}',x+1.0,96.3,0)
        lr=52+2*i; ld=11+2*i
        P(f'R{lr}',x+10.0,111.6,180); P(f'D{ld}',x+6.2,111.6,0)
        P(f'R{lr+1}',x+10.0,108.9,180); P(f'D{ld+1}',x+6.2,108.9,0)
# ---- MCU and core ----
P('U1',80,62,0)
P('Y1',67.0,61.75,90)
P('C9',67.0,58.3,0); P('C10',67.0,65.2,0)
P('C11',69.5,68.3,0); P('R12',69.5,70.3,0)
P('R103',69.5,55.2,0)
P('D36',64.5,48.5,0); P('R101',67.9,48.5,0)
# MCU decoupling
for ref,x in [('C36',70.5),('C37',75.0),('C38',79.5),('C39',84.0)]: P(ref,x,50.6,90)
for ref,y in [('C40',58.0),('C41',62.0),('C42',66.0)]: P(ref,91.2,y,90)
for ref,x in [('C43',72.5),('C44',76.5),('C45',80.5)]: P(ref,x,72.4,0)
for ref,x in [('C49',90.0),('C50',94.0)]: P(ref,x,72.5,0)
P('C86',99.0,72.7,0); P('C87',104.0,72.7,0)
# Reset/boot/sync
P('SW1',15,76,0); P('SW2',15,88,0); P('SW3',15,44,0)
P('J13',85,37.5,0)
P('J4',2,34,0); P('R120',8.5,35.8,90); P('D43',8.5,40.5,90)
# USB
P('J2',5.3,58.0,90); P('U22',14.5,58.0,180)
P('R15',13.0,64.0,0); P('R16',13.0,66.0,0)
P('R17',60.0,57.4,180); P('R18',60.0,55.6,180)
P('R96',12.5,48.5,0); P('C71',18.0,48.5,0)
# low-speed / ADC / boot straps
P('R13',88.5,50.8,0); P('R14',71.5,77.0,0)
P('C73',66.0,74.5,0); P('R99',70.0,75.0,0); P('R100',74.0,75.0,0); P('R98',78.0,75.0,0)
P('R115',82.0,75.0,0); P('R116',86.0,75.0,0); P('R102',22.0,44.0,0)
# LED shift registers
P('U30',112.0,40.5,0); P('U31',112.0,89.5,0)
# ---- power entry / protection / buck ----
P('J3',157.5,65.0,90)
P('F2',150.5,49.5,90); P('D2',150.0,40.0,90)
P('C84',144.5,54.0,0); P('C85',144.5,51.5,0)
P('Q3',124.0,75.5,0); P('Q4',135.0,75.5,180); P('U21',131.0,81.5,0)
P('R5',120.0,82.0,0); P('R6',124.0,82.0,0)
P('C3',135.5,83.0,90); P('C4',136.5,86.5,90)
P('R122',137.0,69.0,90); P('C90',135.5,80.0,0)
P('C8',141.5,76.0,90)
P('C5',146.0,87.5,0); P('C68',146.0,101.5,0)
P('U59',116.0,64.0,0); P('L3',126.0,65.5,0)
P('D40',118.0,52.0,0)
P('C83',120.5,59.9,0)
P('C88',120.0,58.0,0)
P('R112',108.0,57.5,0); P('R113',108.0,59.8,0)
P('R111',110.0,66.8,0)
P('R109',108.5,69.5,0); P('R110',108.5,71.5,0)
P('D41',108.8,62.5,0)
P('C81',112.0,70.0,0); P('R114',115.5,70.0,0); P('C82',119.0,70.0,0)
P('C86',99.0,72.7,0)  # already
# ---- verify all placed ----
allrefs={fp.GetReference() for fp in b.GetFootprints()}
placed={fp.GetReference() for fp in b.GetFootprints() if fp.GetPosition()!=pcbnew.VECTOR2I(0,0)}
un=allrefs-placed
print('total',len(allrefs),'placed',len(placed),'unplaced',sorted(un))
if un: raise SystemExit(1)
b.Save('/work/audit/V44_place01.kicad_pcb')
print('saved V44_place01')
