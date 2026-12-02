# ASELGATE_4021-R02 — Fab note / Üretim notu

GPS Modul - AselGate APRS iGate · Code `ASELGATE_4021` · Rev `R02` · Variant **Full-module** (default KiCad variant, release target) · Date 2026-12-03 · Designed / Checked: TA2DOU - Dogu · TA2DOU - by Dogu
Drawing: `ASELGATE_4021-R02_FAB.pdf` · Gerber: `ASELGATE_4021-R02_Gerber.zip` · Values per G0.5 (`Project-README.md`, "Approved PCB inputs — G0.5").

| Field / Alan | Value (EN) | Değer (TR) |
| :--- | :--- | :--- |
| Manufacturer / Üretici | JLCPCB, PCB + PCBA (top side) | JLCPCB, PCB + PCBA (üst yüz) |
| Material / laminate | FR-4, standard Tg (JLC default) | FR-4, standart Tg (JLC varsayılan) |
| Layer count / stack-up | 2 layers: F.Cu / FR-4 core / B.Cu | 2 katman: F.Cu / FR-4 / B.Cu |
| Finished thickness | 1.6 mm | 1,6 mm |
| Outer copper | 1 oz (35 µm) finished, both layers | 1 oz (35 µm), iki yüz |
| Controlled impedance | None ordered. The GNSS RF line (J7 → U6) is a calculated 50 Ω GCPW without JLC impedance control; U6 / J7 are not fitted in Full-module | Sipariş edilmez; RF hattı hesaplanmış GCPW, Full-module'de U6 / J7 takılmaz |
| Surface finish | HASL lead-free | Kurşunsuz HASL |
| Solder mask / silkscreen | Green / white, mask both sides; silk top only | Yeşil / beyaz; serigrafi sadece üst |
| Min. track / space / hole | 0.15 mm (2 short neck segments) / 0.30 mm signal; 0.20 mm space (design rule, DRC clean); 0.30 mm via drill (0.60 mm pad, 0.15 mm annular ring) | 0,15 mm (2 kısa boyun) / 0,30 mm sinyal; 0,20 mm aralık; 0,30 mm via deliği (0,60 ped) |
| Via treatment | Tented both sides, **except the 61 × 0.80 mm CHASSIS_GND ring stitching vias inside the open-mask ring (intentional)**. JLC order form: via covering = **"Tented"**; the ring vias stay open through the mask Gerber opening of the ring (as designed). | İki yüz kapalı (tented), **61 × 0,80 mm şase halkası viası hariç (açık maske halka içinde, bilerek)**. JLC formu: **"Tented"**. |
| IPC class | IPC-6012 Class 2 (JLC standard) | IPC-6012 Sınıf 2 (JLC standart) |
| Board size / outline | **84.75 × 75.50 mm**, rectangle, 4 corners R2 mm; outline = Edge.Cuts layer | **84,75 × 75,50 mm**, dikdörtgen, 4 köşe R2 |
| Drill table (PTH) | 0.30 × 283 via (tented) · 0.40 × 9 via (tented) · **0.80 × 61 CHASSIS_GND ring stitching via, mask OPEN (intentional)** · 0.50 × 32, 0.60 × 4 (J6 USB-C shell tabs, part DNP), 1.00 × 27, 1.10 × 15, 1.50 × 2 component · 3.20 × 6 (4× M3 mounting + 2× J1 board lock, plated) | 0,30 × 283 ve 0,40 × 9 via (kapalı) · **0,80 × 61 şase halkası viası, maske AÇIK (bilerek)** · komponent delikleri · 3,20 × 6 (M3 + J1 kilit) |
| Drill table (NPTH) | 2.20 × 4 (OLED M2 standoff holes) · 0.65 × 2 (J6 USB-C locating pegs, part DNP) | 2,20 × 4 (OLED M2 burç delikleri) · 0,65 × 2 (J6 pimleri) |
| Holes | `-PTH.drl` + `-NPTH.drl` (Excellon, mm). 4× M3 Ø3.20 mm plated, on CHASSIS_GND | PTH + NPTH; 4× M3 Ø3,20 kaplamalı |
| Silkscreen revision | Board code `ASELGATE-4021-R02` + date, `TA2DOU - by Dogu`, DOU logo (top) | Kart kodu `ASELGATE-4021-R02` |
| Panelization / V-cut / tab | None (single boards, 5 pcs) | Yok (tekli kart, 5 adet) |
| Special requests | CHASSIS_GND perimeter ring 1.50 mm with 0.80 mm stitching vias: **solder mask OPEN on purpose** (both sides). J1 DA-15 connector overhangs the left board edge (flange 5.25 mm, D-shell tip 11.25 mm): part overhang, not PCB outline. JLC order number: no position requested (decide at order). | Şase halkası 1,50 mm: **maske bilerek AÇIK** (iki yüz). J1 sol kenardan taşar (flanş 5,25 / uç 11,25 mm): parça taşması. JLC sipariş no: konum talebi yok. |

## Assembly (PCBA) / Montaj — variant Full-module

- Top side only, **44 parts / 22 BOM lines** per board (`_BOM_JLC.csv`, `_PnP.csv`): SMD + THT (J1, J2–J5, J8, F1). Units mm, rotation degrees (KiCad, counter-clockwise, top view), origin = Gerber origin.
  Sadece üst yüz, kart başına 44 parça; birimler mm / derece, orijin = Gerber orijini.
- **Check the JLC rotation offsets on the order preview** (especially U1, U2, D1, D2, D4–D6, C1, J1–J5, J8, F1) before confirming. **Sipariş önizlemesinde JLC dönüş ofsetlerini kontrol edin.**
- Not fitted in Full-module (DNP, no paste, not in BOM_JLC / PnP): C18–C27, D7, D8, J6, J7, L2, R9–R22, SW1, SW2, U3–U6 (assembled-ESP32 / GPS options of the other KiCad variants). `F.Paste` in the zip is the Full-module stencil: DNP pads have no paste openings.
  Full-module'de takılmaz (DNP, pasta yok): yukarıdaki parçalar. Zip'teki `F.Paste` Full-module stencilidir.
- Not placed by PCBA (USER-SUPPLIED / hand-fitted, DNP): M1 ESP32-C3 SuperMini (J2/J3), M2 GY-NEO6MV2 (J4), M4 0.96" OLED (J8, 4× M2 standoffs), FC1 5×20 fuse (F1). M3 antenna / W1 pigtail belong to the U6 options only. TP1–TP12 are bare test pads, H1–H4 holes, LOGO1 silk only.
  PCBA yerleştirmez: M1, M2, M4, FC1 (elle). TP1–TP12 çıplak ped, H1–H4 delik, LOGO1 sadece serigrafi.

## Gerber set / Dosyalar (`ASELGATE_4021-R02_Gerber.zip`)

`-F_Cu.gtl`, `-B_Cu.gbl`, `-F_Mask.gts`, `-B_Mask.gbs`, `-F_Silkscreen.gto`, `-B_Silkscreen.gbo` (empty), `-F_Paste.gtp` (Full-module), `-Edge_Cuts.gm1`, `-PTH.drl`, `-NPTH.drl` (Excellon, mm, absolute). KiCad 10.0.8, silkscreen clipped by solder mask.
