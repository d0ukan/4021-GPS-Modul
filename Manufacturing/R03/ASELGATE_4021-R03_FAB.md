# ASELGATE_4021-R03 — Fab note / Üretim notu

GPS Modul - AselGate APRS iGate · Code `ASELGATE_4021` · Rev `R03` · Variant **Full-assembled** (default KiCad variant, release target, REQ-19/20) · Date 2026-12-14 · Designed / Checked: TA2DOU - Dogu · yATÖLYE
Drawing: `ASELGATE_4021-R03_FAB.pdf` · Gerber: `ASELGATE_4021-R03_Gerber.zip` · Values per G0.5 (`Project-README.md`, "Approved PCB inputs — G0.5", R03 unchanged inputs).

| Field / Alan | Value (EN) | Değer (TR) |
| :--- | :--- | :--- |
| Manufacturer / Üretici | JLCPCB, PCB + PCBA (top side) | JLCPCB, PCB + PCBA (üst yüz) |
| Material / laminate | FR-4, standard Tg (JLC default) | FR-4, standart Tg (JLC varsayılan) |
| Layer count / stack-up | 2 layers: F.Cu 35 µm / FR-4 core 1.51 mm / B.Cu 35 µm, mask 10 µm both sides (Gerber job file stack-up) | 2 katman: F.Cu / FR-4 1,51 mm / B.Cu |
| Finished thickness | 1.6 mm | 1,6 mm |
| Outer copper | 1 oz (35 µm) finished, both layers | 1 oz (35 µm), iki yüz |
| Controlled impedance | None ordered. The GNSS RF line (J7 → U6, fitted in R03) is a calculated 50 Ω GCPW on the JLC standard 2-layer stack-up, without JLC impedance control | Sipariş edilmez; RF hattı (J7 → U6) hesaplanmış 50 Ω GCPW |
| Surface finish | HASL lead-free | Kurşunsuz HASL |
| Solder mask / silkscreen | Green / white, mask both sides; silk top only (bottom legend file empty) | Yeşil / beyaz; serigrafi sadece üst |
| Min. track / space / hole | 0.15 mm (1 short CC1 neck at J6) / 0.30 mm signal; 0.20 mm space (design rule, DRC clean); 0.30 mm via drill (0.60 mm pad, 0.15 mm annular ring) | 0,15 mm (J6 CC1 kısa boyun) / 0,30 mm sinyal; 0,20 mm aralık; 0,30 mm via deliği (0,60 ped) |
| Via treatment | Tented both sides, **except the CHASSIS_GND vias inside the open-mask ring: 51 × 0.80 mm stitching + 1 × 0.30 mm at the top edge (intentional)**, and **1 × 0.30 mm GND via-in-pad in the U3 EPAD** (open in the pad opening, no via filling ordered). JLC order form: via covering = **"Tented"**. | İki yüz kapalı (tented); **halka içindeki şase vialar (51 × 0,80 + 1 × 0,30 mm, bilerek açık)** ve **U3 termal pedindeki 1 × 0,30 mm via** hariç. JLC formu: **"Tented"**. |
| IPC class | IPC-6012 Class 2 (JLC standard) | IPC-6012 Sınıf 2 (JLC standart) |
| Board size / outline | **84.75 × 57.10 mm**, rectangle, 4 corners R2 mm; outline = Edge.Cuts layer | **84,75 × 57,10 mm**, dikdörtgen, 4 köşe R2 |
| Drill table (PTH) | 0.30 × 205 via (tented, except 1 in the ring and 1 in the U3 EPAD) · 0.40 × 7 via (tented) · **0.80 × 51 CHASSIS_GND ring stitching via, mask OPEN (intentional)** · 0.50 × 32, 1.00 × 23, 1.10 × 15 component · 0.60 × 4 plated oval slots (J6 USB-C shell tabs) · 3.20 × 6 (4× M3 mounting + 2× J1 board lock, plated) | 0,30 × 205 ve 0,40 × 7 via · **0,80 × 51 şase halkası viası, maske AÇIK (bilerek)** · komponent delikleri · 0,60 × 4 J6 oval slot · 3,20 × 6 (M3 + J1 kilit) |
| Drill table (NPTH) | 0.65 × 2 (J6 USB-C locating pegs) | 0,65 × 2 (J6 pimleri) |
| Holes | `-PTH.drl` + `-NPTH.drl` (Excellon, mm, absolute, oval slots as G85). 4× M3 Ø3.20 mm plated, on CHASSIS_GND | PTH + NPTH; 4× M3 Ø3,20 kaplamalı |
| Silkscreen revision | Board code `ASELGATE-4021-R03` + date 2026-12-14, `yATÖLYE`, `TA2DOU - by Dogu`, DOU logo (top) | Kart kodu `ASELGATE-4021-R03`, `yATÖLYE` |
| Panelization / V-cut / tab | None (single boards, 5 pcs) | Yok (tekli kart, 5 adet) |
| Special requests | CHASSIS_GND perimeter ring 1.50 mm, continuous (also under J6, HW-093), with 0.80 mm stitching vias: **solder mask OPEN on purpose** (both sides). J1 DA-15 connector overhangs the left board edge (flange 5.25 mm, D-shell tip 11.25 mm): part overhang, not PCB outline. JLC order number: no position requested (decide at order). | Şase halkası 1,50 mm, kesintisiz: **maske bilerek AÇIK** (iki yüz). J1 sol kenardan taşar (flanş 5,25 / uç 11,25 mm): parça taşması. JLC sipariş no: konum talebi yok. |

## Assembly (PCBA) / Montaj — variant Full-assembled

- Top side only, **80 parts / 36 BOM lines** per board (`_BOM_JLC.csv`, `_PnP.csv`): SMD incl. U3 ESP32-C3-MINI-1-H4X, J6 USB-C, U6 ATGM336H-5N, J7 u.FL, F1 PTC; THT J1 DA-15, J2/J3/J4 sockets (REQ-20) and J5 header. Units mm, rotation degrees (KiCad, counter-clockwise, top view), origin = Gerber origin.
  Sadece üst yüz, kart başına 80 parça / 36 satır; birimler mm / derece, orijin = Gerber orijini.
- PnP position: SMD Mid X/Y = footprint origin (part centre). **THT J1–J5 Mid X/Y = centre of the pad pattern** (KiCad origin of these footprints is pin 1, HW067-01): J1 (104.25, −128.95), J2 (152.37, −111.64), J3 (137.13, −111.64), J4 (121.66, −105.55), J5 (144.29, −153.60).
  THT J1–J5 konumu = ped deseninin merkezi (pin 1 değil).
- **Check JLC position and rotation offsets on the order preview** (especially U1–U6, D1, D2, D4–D8, C1, J1–J7, SW1/SW2, F1) before confirming; pin 1 / polarity per `_ASSY.pdf`. **Sipariş önizlemesinde JLC konum / dönüş ofsetlerini kontrol edin.**
- F1 = 1206 SMD resettable PTC, Jinrui JK-nSMD050-30 (LCSC C720075; alternate BHFUSE BSMD1206-050-30V, C883126), placed by PCBA with standard lead-free reflow (REQ-23). It replaces the R02 5×20 holder + hand-inserted FC1; no hand-fitted fuse.
  F1 = 1206 SMD PTC, PCBA dizer (reflow); R02 sigorta yuvası / FC1 yok.
- Not fitted (DNP, no paste, not in BOM_JLC / PnP): **C25, C26, R20, R21**. `F.Paste` in the zip is the Full-assembled stencil: these 8 pads have no paste openings.
  Takılmaz (DNP, pasta yok): C25, C26, R20, R21.
- Not placed by PCBA (USER-SUPPLIED, BOM-only, DNP): M3 Taoglas AA.162.301111 active GNSS antenna and W1 Taoglas CAB.011 u.FL–SMA(F) pigtail (to J7, fitted in the enclosure); optional M1 ESP32-C3 SuperMini (J2/J3, only after removing R25–R31) and M2 GY-NEO6MV2 (J4, only after removing FB1, R32, R33), REQ-21. TP1–TP3, TP10, TP11 are bare test pads, H1–H4 holes, LOGO1 silk only.
  PCBA yerleştirmez: M3, W1 (sadece BOM); opsiyonel M1 / M2 elle (izolasyon parçaları söküldükten sonra).

## Gerber set / Dosyalar (`ASELGATE_4021-R03_Gerber.zip`)

`-F_Cu.gtl`, `-B_Cu.gbl`, `-F_Mask.gts`, `-B_Mask.gbs`, `-F_Silkscreen.gto`, `-B_Silkscreen.gbo` (empty), `-F_Paste.gtp` (Full-assembled), `-Edge_Cuts.gm1`, `-PTH.drl`, `-NPTH.drl` (Excellon, mm, absolute). KiCad 10.0.8, Gerber X2, 4.6 mm, silkscreen clipped by solder mask.
