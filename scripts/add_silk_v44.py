import pcbnew, sys
inp,out=sys.argv[1],sys.argv[2]
b=pcbnew.LoadBoard(inp)
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
texts=[]
def add(txt,x,y,size=0.8,thick=0.15):
    texts.append((txt,x,y,size,thick))
# board-level warnings / title / legend (all >= 0.8 mm board minimum)
add('NON-STANDARD 20V RJ45 / NOT PoE - DO NOT CONNECT TO SWITCH',54.0,44.8,0.8,0.15)
add('MOTRA-8PORT V4.4',93.0,80.0,1.5,0.25)
add('LED: COMM=COMM_READY  ACT=ACTIVITY',33.0,55.0,0.8,0.15)
add('SYNC 3.3V TTL / GND',17.0,36.0,0.8,0.15)
add('EXT IN',150.0,78.0,0.8,0.15)
add('+',153.4,60.0,1.0,0.20)
add('-',153.4,75.0,1.0,0.20)
# key references
for txt,x,y in [('U1',80,72),('U59',116,60),('U21',130,78.5),('F2',146.5,49),('J2',8,58),('J3',152,75),('J4',6,33),('J13',85,47.5),('U10',34,24.5),('U17',124.5,97)]:
    add(txt,x,y,0.8,0.15)
# port numbers: P0-P3 top, P4-P7 bottom
for i,(x,y) in enumerate([(48,7),(80,7),(112,7),(144,7),(48,123),(80,123),(112,123),(144,123)]):
    add('P%d'%i,x,y,1.0,0.18)
# 16 LED labels (short + legend) at min 0.8 mm height
leds={ 'D11':(29.3,18.4,'COMM'),'D12':(25.8,23.1,'ACT'),'D13':(61.3,18.4,'COMM'),'D14':(57.8,23.1,'ACT'),'D15':(93.3,18.4,'COMM'),'D16':(89.8,23.1,'ACT'),'D17':(125.3,18.4,'COMM'),'D18':(121.8,23.1,'ACT'),
 'D19':(34.7,111.6,'COMM'),'D20':(38.2,106.9,'ACT'),'D21':(66.7,111.6,'COMM'),'D22':(70.2,106.9,'ACT'),'D23':(98.7,111.6,'COMM'),'D24':(102.2,106.9,'ACT'),'D25':(130.7,111.6,'COMM'),'D26':(134.2,106.9,'ACT')}
for ref,(x,y,t) in leds.items():
    add(t,x,y,0.8,0.15)
for txt,x,y,size,thick in texts:
    t=pcbnew.PCB_TEXT(b)
    t.SetText(txt)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetPosition(V(x,y))
    t.SetTextSize(V(size,size))
    t.SetTextThickness(pcbnew.FromMM(thick))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    b.Add(t)
print('added texts',len(texts))
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(out)
