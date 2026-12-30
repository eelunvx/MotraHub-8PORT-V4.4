#!/usr/bin/env python3
"""place11: clear starved-thermal DRC by solid-connecting affected GND pads."""
import pcbnew

PCB = '/work/MotraHub-8PORT-V4.4.kicad_pcb'
b = pcbnew.LoadBoard(PCB)

targets = [
    ('J5', '8'), ('J6', '8'), ('J7', '8'), ('J8', '8'),
    ('J9', '8'), ('J10', '8'), ('J11', '8'), ('J12', '8'),
    ('U12', '8'), ('U12', '17'), ('U8', '6'),
    ('R6', '2'), ('R111', '2'), ('D26', '1'),
    ('C13', '2'), ('C18', '2'), ('C41', '2'), ('C42', '2'),
]
done = []
missing = []
for ref, num in targets:
    fp = b.FindFootprintByReference(ref)
    if fp is None:
        missing.append((ref, num, 'footprint'))
        continue
    pad = fp.FindPadByNumber(num)
    if pad is None:
        missing.append((ref, num, 'pad'))
        continue
    if pad.GetNetname() != 'GND':
        missing.append((ref, num, 'net=' + pad.GetNetname()))
        continue
    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    done.append((ref, num, pad.GetPosition().x / 1e6, pad.GetPosition().y / 1e6))

print('solid-connected GND pads:', len(done))
for x in done:
    print('  ', x)
if missing:
    print('MISSING:', missing)

filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
print('saved')