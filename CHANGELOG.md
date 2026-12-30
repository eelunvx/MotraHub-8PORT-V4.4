# Changelog

All notable changes to MotraHub-8PORT are documented here.

## [v4.4.0] — 2026-12-30 — First GitHub baseline (place22)

### Fixed
- **J2 USB-C orientation**: rotated 180° from `(5.3,58.0) rot90` to `(3.65,58.0) rot270`; the USB-C opening now faces the left board edge/exterior. Verified against the official HRO TYPE-C-31-M-12 3D model.
- **J2 local routing**: re-routed USB_CC1/USB_CC2, USB_VBUS_SENSE, USB_DP/USB_DM, GND and CHASSIS_GND around the new position; avoided the B.Cu 20V_BUS keep-out region (x≈13.5..16.5 mm).
- **USB differential length**: USB_DP = USB_DM = 62.362 mm (0.000 mm skew).
- **Footprint/silkscreen**: removed conflicting J2 connector outline silkscreen, moved the `J2` reference label to `(4.5,51.7)`, and synchronized the local `CTRL-8PORT` footprint library.

### Verified
- KiCad DRC: **0 violations / 0 unconnected**.
- KiCad ERC: **0 violations**.
- Schematic/PCB netlist parity: **898/898 nodes, 261/261 nets, 0 differences**.
- Board statistics: 236 footprints / 1070 pads / 1877 tracks / 642 vias / 4 zones; outline 160×130 mm, 4-layer JLC04161H-3313 stackup (outer 1 oz / inner 0.5 oz).

### Notes
- This is a **prototype-ready engineering package**, not a first-article tested release. Impedance control (USB 90 Ω, RS-422 100 Ω), board-house DFM and first-board measurements remain open items documented in `docs/`.
- Routing-strategy retrospective is included in `docs/V4.4-place22-J2 USB-C方向与USB布线修正报告.md`: the inherited per-net A* router lacks bend/layer/channel planning, which explains the irregular inherited routing. A full-board global re-route is a future cleanup task; this baseline only changes J2 and its local USB area.
- Previous local iteration history (place08–place21) remains in the local Git `master` branch and is not part of the first GitHub baseline.
