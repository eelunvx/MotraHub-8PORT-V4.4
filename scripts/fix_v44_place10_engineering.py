import re, uuid, pathlib
root=pathlib.Path('.')
# 1) schematic title blocks -> V4.4
for f in list(root.glob('*.kicad_sch')):
    s=f.read_text()
    s=s.replace('(title "MotraHub-8PORT V4.2")','(title "MotraHub-8PORT V4.4")')
    s=s.replace('(date "2026-12-27")','(date "2026-12-28")')
    s=s.replace('(rev "V4.2")','(rev "V4.4")')
    s=s.replace('(comment 1 "AsterTrack bbeba91-compatible; independent V4.2 schematic")',
                '(comment 1 "AsterTrack-compatible; independent MotraHub-8PORT V4.4 schematic; UART[0..7] source-verified")')
    f.write_text(s)
# 2) PCB fixes
p=root/'MotraHub-8PORT-V4.4.kicad_pcb'
s=p.read_text()
# 2a H1-H4 board_only
assert s.count('(attr exclude_from_pos_files exclude_from_bom)')==4
s=s.replace('(attr exclude_from_pos_files exclude_from_bom)','(attr board_only exclude_from_pos_files exclude_from_bom)')
# 2b add NC nets 258-260 to net table
nets=[('258','unconnected-(U1-PB5{slash}FUSB_INT-Pad91)'),('259','unconnected-(U1-PB8{slash}I2C1_SCL-Pad95)'),('260','unconnected-(U1-PB9{slash}I2C1_SDA-Pad96)')]
assert '\t(net 257 "PD_ADC")' in s
for code,name in nets:
    assert f'(net {code} "' not in s
addlines=''.join(f'\t(net {c} "{n}")\n' for c,n in nets)
s=s.replace('\t(net 257 "PD_ADC")\n','\t(net 257 "PD_ADC")\n'+addlines,1)
# 2c assign U1 pads 91/95/96
for code,name,pad in [('258','unconnected-(U1-PB5{slash}FUSB_INT-Pad91)','91'),('259','unconnected-(U1-PB8{slash}I2C1_SCL-Pad95)','95'),('260','unconnected-(U1-PB9{slash}I2C1_SDA-Pad96)','96')]:
    # locate within U1 footprint block only
    ref_i=s.find('(property "Reference" "U1"')
    start=s.rfind('(footprint ',0,ref_i)
    nxt=s.find('\n\t(footprint ',start+10)
    blk=s[start:nxt if nxt!=-1 else len(s)]
    pat=re.compile(r'(\t\t\(pad "'+pad+r'" smd roundrect\n[\s\S]*?\n\t\t)\)')
    m=pat.search(blk)
    assert m, pad
    assert '(net ' not in m.group(1), pad
    new=m.group(1)+f'\n\t\t\t(net {code} "{name}")\n\t\t)'
    blk2=blk[:m.start()]+new+blk[m.end():]
    s=s[:start]+blk2+s[start+len(blk):]
# 2d widen Q4 20V_BUS bottleneck segments from 0.8 -> 1.3mm
def widen(m):
    body=m.group(0)
    if '(net 104)' in body and '(width 0.8)' in body:
        mm=re.search(r'\(start ([\d.]+) ([\d.]+)\)\n\t\t\(end ([\d.]+) ([\d.]+)\)',body)
        if mm:
            x1,y1,x2,y2=map(float,mm.groups())
            if 137.0<=min(x1,x2) and max(x1,x2)<=139.2 and 74.0<=min(y1,y2) and max(y1,y2)<=78.2:
                return body.replace('(width 0.8)','(width 1.3)')
    return body
s=re.sub(r'\t\(segment\n[\s\S]*?\n\t\)\n',widen,s)
# count changed segments in net104 region
changed=0
for m in re.finditer(r'\t\(segment\n[\s\S]*?\n\t\)\n',s):
    b=m.group(0)
    if '(net 104)' in b and '(width 1.3)' in b: changed+=1
print('widened_segments',changed)
# 2e add 4 GND thermal vias around U59 EP + connecting tracks
newblocks=[]
def via(x,y,net=2):
    u=str(uuid.uuid4())
    return f'''\t(via
\t\t(at {x} {y})
\t\t(size 0.6)
\t\t(drill 0.3)
\t\t(layers "F.Cu" "B.Cu")
\t\t(net {net})
\t\t(uuid "{u}")
\t)
'''
def seg(x1,y1,x2,y2,w=0.4,net=2,layer='F.Cu'):
    u=str(uuid.uuid4())
    return f'''\t(segment
\t\t(start {x1} {y1})
\t\t(end {x2} {y2})
\t\t(width {w})
\t\t(layer "{layer}")
\t\t(net {net})
\t\t(uuid "{u}")
\t)
'''
pts=[(115.3,61.95),(116.7,61.95),(115.3,66.05),(116.7,66.05)]
# ensure no duplicate existing via at these points
for x,y in pts:
    assert f'(at {x} {y})' not in s
for x,y in pts:
    newblocks.append(via(x,y))
for x in (115.3,116.7):
    newblocks.append(seg(x,61.95,x,62.9,0.4))
    newblocks.append(seg(x,66.05,x,65.1,0.4))
ins=''.join(newblocks)
zone_i=s.find('\n\t(zone\n')
if zone_i==-1: raise SystemExit('no zone anchor')
s=s[:zone_i+1]+ins+s[zone_i+1:]
p.write_text(s)
print('done; bytes',len(s))
