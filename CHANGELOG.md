# Changelog

All notable changes to MotraHub-8PORT are documented here.

## [v4.4.0-cleanup.3] — 2026-12-31 — U1 local fanout via lattice cleanup stage 2 (place25, branch cleanup/v4.4-u1-fanout-s2)

### Changed
- Stage-2 local cleanup of U1 bottom/right/top/interior signal fanout: **11** additional ordinary signal vias moved onto the **0.5 mm lattice** (original layer/width, local 45°/H/V re-entry).
- U1 surrounding ordinary signal via alignment: **16/50 → 27/50** (place23 baseline 1/50); **23** vias remain off-lattice because adjacent pads/tracks/decoupling vias block the nearest free lattice point or a legal 45° entrance.
- Tracks 2452 → 2465; vias unchanged at 643; non-45° segments unchanged at 313.

### Preserved
- GND/3V3 and decoupling loops, OSC, USB, all RS-422 protected pairs, 20V_BUS and STATUS_LED untouched; USB_DP/USB_DM remain 62.362 mm (0.000 mm skew); all protected/key net lengths equal place24 exactly.
- Board outline 160×130 mm, JLC04161H-3313 4-layer stackup, 236 footprints / 1070 pads unchanged.

### Verified
- KiCad DRC: **0 violations / 0 unconnected**; ERC: **0 violations**; netlist parity **898/898 nodes, 261/261 nets, 0 differences**.
- PCB SHA-256 `95d358fcb830de6cfb44b5e9600b2505defc609a70f07953be84ec90992e57c2`; re-exported Gerbers/drill to `manufacturing/V44_place25/`; release package `output/MotraHub-8PORT-V4.4_place25_release.zip`.

## [v4.4.0-cleanup.2] — 2026-12-31 — U1 local fanout via lattice cleanup (place24, branch cleanup/v4.4-u1-fanout)

### Changed
- Stage-1 local cleanup of U1 (LQFP-100) left/lower-left signal fanout: **16** ordinary signal vias moved onto a consistent **0.5 mm lattice** (matching 0.5 mm pin pitch), each with local 45°/horizontal/vertical re-entry on the original layer and width.
- Region ordinary signal via alignment improved from **0/30 to 16/30**; 11 vias remain in place because nearby pads/tracks/decoupling vias block the nearest lattice target or a legal 45° entrance.
- No via type/diameter change (still 643 vias total, 0.6/0.3 mm); tracks 2427 → 2452; non-45° segments unchanged at 313 (new segments are all 45°/H/V).

### Preserved
- GND/3V3 and decoupling loops, OSC, USB, all RS-422 protected pairs, 20V_BUS and STATUS_LED untouched; USB_DP/USB_DM remain 62.362 mm (0.000 mm skew); all protected/key net lengths equal place23 exactly.
- Board outline 160×130 mm, JLC04161H-3313 4-layer stackup, 236 footprints / 1070 pads unchanged.

### Verified
- KiCad DRC: **0 violations / 0 unconnected**; ERC: **0 violations**; netlist parity **898/898 nodes, 261/261 nets, 0 differences**.
- PCB SHA-256 `af1af988662ccca603f550d072599e892be391969d17c2faa6e7d1377ef28514`; re-exported Gerbers/drill to `manufacturing/V44_place24/`; release package `output/MotraHub-8PORT-V4.4_place24_release.zip`.

## [v4.4.0-cleanup.1] — 2026-12-30 — Routing 45-degree cleanup (place23, branch cleanup/v4.4-routing)

### Changed
- Regularized **423** non-45° signal track segments to 45°/horizontal/vertical on a copy of the place22 baseline; total non-45° segments dropped from **758 to 335** (remaining is mostly intentionally protected nets plus 13 locally constrained segments).
- Local fixes needed to keep DRC clean: rerouted `STATUS_LED` around C9/C109/U1 pads; set U2.6 GND pad to solid zone connection; added one GND stitching via at `(65.1,64.1)` to reconnect the Y1.4 GND pour island cut by the new track splits.

### Preserved
- No schematic/footprint/net changes; USB_DP/USB_DM remain 62.362 mm (0.000 mm skew); protected power/RS-422/GND/3V3 net lengths match place22.
- 4-layer JLC04161H-3313 stackup, 160×130 mm outline, 236 footprints / 1070 pads unchanged.

### Verified
- KiCad DRC: **0 violations / 0 unconnected**; ERC: **0 violations**; netlist parity **898/898 nodes, 261/261 nets, 0 differences**.
- Board statistics: 2427 tracks / 643 vias / 4 zones; PCB SHA-256 `4eaffa9807505d14802abe131e2dbe3432f97675c8a786700c475acaa4865cef`.
- Re-exported Gerbers and drill files to `manufacturing/V44_place23/`; release package `output/MotraHub-8PORT-V4.4_place23_release.zip`.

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
