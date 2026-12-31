import pcbnew, sys
from PIL import Image, ImageDraw, ImageFont
src=sys.argv[1]; out=sys.argv[2]
b=pcbnew.LoadBoard(src)
bb=b.GetBoardEdgesBoundingBox()
ox,oy=bb.GetX()/1e6,bb.GetY()/1e6
W,H=bb.GetWidth()/1e6,bb.GetHeight()/1e6
S=int(sys.argv[3]) if len(sys.argv)>3 else 12
M=24
img=Image.new('RGB',(int(W*S)+2*M,int(H*S)+2*M+34),(13,27,23))
d=ImageDraw.Draw(img)
def P(x,y): return (M+(x-ox)*S, M+34+(y-oy)*S)
# board bg
d.rectangle([P(ox,oy),P(ox+W,oy+H)],fill=(22,67,55),outline=(200,200,160),width=2)
# layers tracks
def draw_track(tr,col):
    st,en=tr.GetStart(),tr.GetEnd()
    w=max(1,int(round(tr.GetWidth()/1e6*S)))
    d.line([P(st.x/1e6,st.y/1e6),P(en.x/1e6,en.y/1e6)],fill=col,width=w)
    r=w/2
    for q in (st,en):
        x,y=P(q.x/1e6,q.y/1e6); d.ellipse([x-r,y-r,x+r,y+r],fill=col)
# B.Cu first
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetLayer()==pcbnew.B_Cu: draw_track(tr,(45,166,216))
# F.Cu
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetLayer()==pcbnew.F_Cu: draw_track(tr,(221,72,58))
# pads
for fp in b.GetFootprints():
    for p in fp.Pads():
        pos=p.GetPosition(); x,y=P(pos.x/1e6,pos.y/1e6)
        sx,sy=p.GetSize().x/1e6*S,p.GetSize().y/1e6*S
        # use pad shape rough rotated bbox
        ang=fp.GetOrientationDegrees()
        d.rounded_rectangle([x-sx/2,y-sy/2,x+sx/2,y+sy/2],radius=min(4,max(1,sx*sy/2)),fill=(214,214,196),outline=(90,90,80))
# vias
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_VIA':
        p=tr.GetStart(); x,y=P(p.x/1e6,p.y/1e6); r=max(2,tr.GetWidth(pcbnew.F_Cu)/2e6*S)
        d.ellipse([x-r,y-r,x+r,y+r],fill=(215,180,40),outline=(80,70,20))
        r2=max(1,tr.GetDrill()/2e6*S); d.ellipse([x-r2,y-r2,x+r2,y+r2],fill=(20,35,30))
# silk texts
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',10)
except: font=ImageFont.load_default()
for dr in b.GetDrawings():
    if dr.GetClass()=='PCB_TEXT' and dr.GetLayer()==pcbnew.F_SilkS:
        p=dr.GetPosition(); x,y=P(p.x/1e6,p.y/1e6)
        d.text((x,y),dr.GetText(),fill=(240,215,90),font=font,anchor='mm')
# title
try: tf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except: tf=font
d.text((M,6),'MotraHub-8PORT V4.4 / V4.5 place26 | DRC 0/0, parity 0 | OVP 215k + 20V_BUS detour + silk',fill=(230,230,220),font=tf)
img.save(out)
