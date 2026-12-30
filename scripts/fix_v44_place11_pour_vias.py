#!/usr/bin/env python3
"""place11: add high-current stitching vias and outer GND pours."""
import pcbnew
import math

PCB = '/work/MotraHub-8PORT-V4.4.kicad_pcb'
b = pcbnew.LoadBoard(PCB)

def mm(v):
    return pcbnew.FromMM(v)

def get_net(name):
    n = b.FindNet(name)
    if n is None:
        raise RuntimeError('net not found: ' + name)
    return n

# ---- add stitching vias at the three 4 A layer transitions ----
additions = {
    'EXT_VBUS_FUSED': [
        # F2 output: F/B overlap along x=152.3 and y=48.1
        (152.30, 46.90),
        (152.30, 47.50),
        (151.75, 48.10),
        # Q3 input: F/B overlap near 118.6..119.4, y=78.8..80.3
        (118.60, 79.55),
        (119.40, 78.90),
        (119.40, 79.50),
    ],
    '20V_BUS': [
        # Q4 output: F 2.0 mm / B 2.0 mm overlap near 140..142, y=79.6
        (140.70, 79.60),
        (140.70, 80.30),
        (141.40, 79.00),
        (141.40, 80.20),
    ],
}

existing = []
for tr in b.GetTracks():
    if tr.GetClass() == 'PCB_VIA':
        existing.append((tr.GetNetname(), tr.GetPosition().x / 1e6, tr.GetPosition().y / 1e6))

added = []
for netname, pts in additions.items():
    net = get_net(netname)
    for x, y in pts:
        # duplicate guard
        if any(n == netname and math.hypot(px - x, py - y) < 0.5 for n, px, py in existing):
            print('SKIP duplicate/near', netname, x, y)
            continue
        via = pcbnew.PCB_VIA(b)
        via.SetViaType(pcbnew.VIATYPE_THROUGH)
        via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        via.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        via.SetWidth(mm(0.6))
        via.SetDrill(mm(0.3))
        via.SetNet(net)
        b.Add(via)
        existing.append((netname, x, y))
        added.append((netname, x, y))

print('added vias:', len(added))
for a in added:
    print('  via', a)

# ---- add outer-layer GND pours (same board outline as inner zones) ----
gnd = get_net('GND')
existing_zones = [(z.GetNetname(), z.GetLayer()) for z in b.Zones()]
print('existing zones:', existing_zones)

def add_gnd_zone(layer, layer_id):
    if any(n == 'GND' and l == layer_id for n, l in existing_zones):
        print('zone exists on', layer)
        return None
    z = pcbnew.ZONE(b)
    z.SetLayer(layer_id)
    z.SetNet(gnd)
    z.SetLocalClearance(mm(0.5))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.5))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline()
    idx = o.NewOutline()
    for x, y in [(0.5, 0.5), (159.5, 0.5), (159.5, 129.5), (0.5, 129.5)]:
        o.Append(pcbnew.VECTOR2I(mm(x), mm(y)), idx)
    b.Add(z)
    print('added zone', layer, 'GND')
    return z

add_gnd_zone('F.Cu', pcbnew.F_Cu)
add_gnd_zone('B.Cu', pcbnew.B_Cu)

# ---- fill all zones ----
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
print('zones after fill:', len(b.Zones()))
for z in b.Zones():
    print('  zone', z.GetLayer(), b.GetLayerName(z.GetLayer()), z.GetNetname(), 'area', round(z.GetFilledArea() / 1e12, 2), 'mm2')

pcbnew.SaveBoard(PCB, b)
print('saved', PCB)