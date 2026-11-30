# ASELGATE_4021-R01 — Fab note / Üretim notu

GPS Modul - AselGate APRS iGate · Code `ASELGATE_4021` · Rev `R01` · Variants Full / A / B (same bare PCB) · Date 2026-11-30 · Designed / Checked: TA2DOU - Dogu · TA2DOU - by Dogu
Drawing: `ASELGATE_4021-R01_FAB.pdf` · Gerber: `ASELGATE_4021-R01_Gerber.zip` · Values per G0.5 (`Project-README.md`, PCB-3).

| Field / Alan | Value (EN) | Değer (TR) |
| :--- | :--- | :--- |
| Manufacturer / Üretici | JLCPCB, PCB + PCBA (top side) | JLCPCB, PCB + PCBA (üst yüz) |
| Material / laminate | FR-4, standard Tg (JLC default) | FR-4, standart Tg (JLC varsayılan) |
| Layer count / stack-up | 2 layers: F.Cu / FR-4 core / B.Cu | 2 katman: F.Cu / FR-4 / B.Cu |
| Finished thickness | 1.6 mm | 1,6 mm |
| Outer copper | 1 oz (35 µm) finished, both layers | 1 oz (35 µm), iki yüz |
| Controlled impedance | None | Yok |
| Surface finish | HASL lead-free | Kurşunsuz HASL |
| Solder mask / silkscreen | Green / white, both sides mask; silk top only | Yeşil / beyaz; serigrafi sadece üst |
| Min. track / space / hole | 0.30 mm / 0.20 mm (design rule, DRC clean) / 0.30 mm via drill (0.60 mm pad, 0.15 mm annular ring) | 0,30 / 0,20 / 0,30 mm via deliği (0,60 ped) |
| Via treatment | Tented both sides, **except the 45 × 0.80 mm CHASSIS_GND ring stitching vias: solder mask OPEN (intentional)**. JLC order form: via covering = **"Tented"**; the ring vias stay open through the mask Gerber openings (as designed). | İki yüz kapalı (tented), **45 × 0,80 mm şase halkası dikiş viaları hariç: lehim maskesi AÇIK (bilerek)**. JLC sipariş formu: via kaplama = **"Tented"**; halka viaları maske Gerber açıklıkları ile açık kalır (tasarım gereği). |
| IPC class | IPC-6012 Class 2 (JLC standard) | IPC-6012 Sınıf 2 (JLC standart) |
| Board size / outline | 62.30 × 57.90 mm, rectangle, 4 corners R2 mm; outline = Edge.Cuts layer | 62,30 × 57,90 mm, dikdörtgen, 4 köşe R2 |
| Drill table (PTH) | 0.30 × 104 via (tented) · 0.40 × 7 via (tented) · **0.80 × 45 CHASSIS_GND ring stitching via, mask OPEN (intentional)** · 0.50 × 32, 1.00 × 23, 1.10 × 15, 1.50 × 2 component · 3.20 × 6 (4× M3 mounting + 2× J1 board lock, plated) | 0,30 × 104 ve 0,40 × 7 via (kapalı) · **0,80 × 45 şase halkası viası, maske AÇIK (bilerek)** · komponent delikleri · 3,20 × 6 (M3 + J1 kilit) |
| Holes | PTH only (`-PTH.drl`; `-NPTH.drl` is empty). 4× M3 Ø3.20 mm plated, on CHASSIS_GND | Sadece PTH; 4× M3 Ø3,20 kaplamalı |
| Panelization / V-cut / tab | None (single boards, 5 pcs) | Yok (tekli kart, 5 adet) |
| Special requests | CHASSIS_GND perimeter ring 1.50 mm with 0.80 mm stitching vias: **solder mask OPEN on purpose** (both sides). J1 DA-15 connector overhangs the left board edge (flange 5.25 mm, D-shell tip 11.25 mm): part overhang, not PCB outline. JLC order number: no position requested (decide at order). | Şase halkası 1,50 mm, 0,80 mm vialar: **maske bilerek AÇIK** (iki yüz). J1 sol kenardan taşar (flanş 5,25 / uç 11,25 mm): parça taşması, PCB sınırı değil. JLC sipariş no: konum talebi yok. |

## Assembly (PCBA) / Montaj

- Top side only, 39 parts per board (`_BOM_JLC.csv`, `_PnP.csv`): SMD + THT (J1, J2–J5, F1). Units mm, rotation degrees (KiCad, counter-clockwise, top view), origin = Gerber origin.
  Sadece üst yüz, kart başına 39 parça; birimler mm / derece, orijin = Gerber orijini.
- **Check the JLC rotation offsets on the order preview** (especially U1, U2, D1, D2, D4–D6, C1, J1–J5, F1) before confirming. **Sipariş önizlemesinde JLC dönüş ofsetlerini kontrol edin.**
- Not placed by PCBA (DNP, user-supplied / hand-fitted): M1 ESP32-C3 SuperMini, M2 GY-NEO6MV2, FC1 5×20 fuse. TP1–TP9 are bare test pads, H1–H4 holes, LOGO1 silk only.
  PCBA yerleştirmez: M1, M2, FC1 (elle). TP1–TP9 çıplak ped, H1–H4 delik, LOGO1 sadece serigrafi.

## Gerber set / Dosyalar (`ASELGATE_4021-R01_Gerber.zip`)

`-F_Cu.gtl`, `-B_Cu.gbl`, `-F_Mask.gts`, `-B_Mask.gbs`, `-F_Silkscreen.gto`, `-B_Silkscreen.gbo` (empty), `-F_Paste.gtp`, `-Edge_Cuts.gm1`, `-PTH.drl`, `-NPTH.drl` (Excellon, mm, absolute). KiCad 10.0.8, silkscreen clipped by solder mask.
