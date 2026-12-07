"""Build the 10 kV divider KiCad project (schematic + PCB).
Run with the system python that has pcbnew:  /usr/bin/python3 tools/build_10kv.py
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import schgen, pcbgen, projfiles

NAME = "HV_Divider_10kV"
OUT = os.path.join(ROOT, NAME)
os.makedirs(OUT, exist_ok=True)

R0805 = "Resistor_SMD:R_0805_2012Metric"; C0805 = "Capacitor_SMD:C_0805_2012Metric"
# ref, sym, value, footprint, nets, sch(x,y,rot), extra
COMPS = [
 dict(ref="J1", sym="Connector_Generic:Conn_01x01", value="HV+ (10 kV max)", fp="HV_Divider:HV_WirePad_D8_Drill1.8_TieHoles", nets={"1": "HV"}, at=(30.48, 60.96), rot=180, wired=('1',)),
 dict(ref="J5", sym="Connector_Generic:Conn_01x01", value="HV- (ritorno alimentatore HV)", fp="HV_Divider:HV_WirePad_D8_Drill1.8_TieHoles", nets={"1": "GND"}, at=(30.48, 93.98), rot=180),
 dict(ref="R1", sym="Device:R", value="200M 5W 15kV", fp="HV_Divider:R_Axial_HV_L51_D9_P63", nets={"1": "HV", "2": "DIV"}, at=(48.26, 60.96), rot=90, wired=('1', '2')),
 dict(ref="R2", sym="Device:R", value="200k 2W", fp="HV_Divider:R_Axial_L18_D8_P29", nets={"1": "DIV", "2": "GND"}, at=(60.96, 73.66), fpos={"Reference": (-8.5, -1.27), "Value": (-11.0, 1.27)}, wired=('1',)),
 dict(ref="F1", sym="Device:GDT_2Pin", value="GDT 90V", fp="HV_Divider:GDT_Axial_D8_L6_P12.7", nets={"1": "DIV", "3": "GND"}, at=(88.9, 73.66), rot=180, fpos={"Reference": (-6.5, -3.0), "Value": (10.0, 8.0)}, wired=('1',), mpn="SL1002A090 (o GDT 90V 2 elettrodi)"),
 dict(ref="R4", sym="Device:R", value="10k", fp=R0805, nets={"1": "DIV", "2": "VPROT"}, at=(95.25, 60.96), rot=90, wired=('1', '2'), mpn="0805 10k 1%", lcsc="C17414"),
 dict(ref="D1", sym="Diode:BAV99", value="BAV199 (clamp)", fp="Package_TO_SOT_SMD:SOT-23", nets={"1": "GND", "2": "+12V", "3": "VPROT"}, at=(109.22, 73.66), rot=180, wired=('3',), mpn="BAV199,215", lcsc="C68971"),
 dict(ref="C1", sym="Device:C", value="10n C0G", fp=C0805, nets={"1": "VPROT", "2": "GND"}, at=(121.92, 73.66), wired=('1',), mpn="CL21C103JBFNNNE (C0G 50V)", lcsc="C27071"),
 dict(ref="U1", nc_unlisted=True, sym="Amplifier_Operational:OPA333xxD", value="OPA197ID", fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", nets={"3": "VPROT", "2": "FB", "6": "BUF", "7": "+12V", "4": "GND"}, at=(139.7, 63.5), ds="https://www.ti.com/lit/ds/symlink/opa197.pdf", wired=('2', '3', '6'), mpn="OPA197IDR", lcsc="C79274"),
 dict(ref="R6", sym="Device:R", value="Rf 0R / 10k", fp=R0805, nets={"1": "FB", "2": "BUF"}, at=(146.05, 78.74), rot=90, wired=("1", "2"), mpn="0805 0R (G=1) / TNPW080510K0BEEA 10k 0.1% (G=2)"),
 dict(ref="R7", sym="Device:R", value="Rg NM / 10k", fp=R0805, nets={"1": "FB", "2": "GND"}, at=(129.54, 85.09), wired=("1",), mpn="non montare (G=1) / TNPW080510K0BEEA 10k 0.1% (G=2)"),
 dict(ref="R5", sym="Device:R", value="100R", fp=R0805, nets={"1": "BUF", "2": "OUT"}, at=(157.48, 63.5), rot=90, wired=('1', '2'), mpn="0805 100R 1%", lcsc="C17408"),
 dict(ref="JP1", sym="Jumper:SolderJumper_2_Open", value="BYPASS (open)", fp="Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", nets={"1": "VPROT", "2": "OUT"}, at=(139.7, 45.72), wired=('1', '2')),
 dict(ref="J2", sym="Connector:Screw_Terminal_01x02", value="OUT to ADC", fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", nets={"1": "OUT", "2": "GND"}, at=(180.34, 66.04), wired=('1',), mpn="MKDS 1,5/2-5,08 (o KF128-5.08-2P)"),
 dict(ref="J3", sym="Connector:Screw_Terminal_01x02", value="12V IN (esterna)", fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", nets={"1": "GND", "2": "+12V_IN"}, at=(45.72, 111.76), rot=180, fpos={"Reference": (-6.5, -3.5), "Value": (-15.5, 5.5)}, mpn="MKDS 1,5/2-5,08 (o KF128-5.08-2P)"),
 dict(ref="D2", sym="Device:D", value="SS14", fp="Diode_SMD:D_SMA", nets={"1": "+12V", "2": "+12V_IN"}, at=(66.04, 109.22), rot=180, fpos={"Reference": (1.5, -3.0), "Value": (-2.0, 3.2)}, mpn="SS14", lcsc="C2480"),
 dict(ref="C2", sym="Device:C", value="100n", fp=C0805, nets={"1": "+12V", "2": "GND"}, at=(83.82, 114.3), mpn="0805 100nF X7R 50V", lcsc="C49678"),
 dict(ref="C3", sym="Device:C", value="10u 25V", fp="Capacitor_SMD:C_1206_3216Metric", nets={"1": "+12V", "2": "GND"}, at=(93.98, 114.3), mpn="1206 10uF 25V X7R", lcsc="C13585"),
 dict(ref="R8", sym="Device:R", value="4k7", fp=R0805, nets={"1": "+12V", "2": "LEDA"}, at=(109.22, 113.03), wired=("1", "2"), mpn="0805 4.7k 1%", lcsc="C17673"),
 dict(ref="D3", sym="Device:LED", value="LED red", fp="LED_SMD:LED_0805_2012Metric", nets={"1": "GND", "2": "LEDA"}, at=(109.22, 120.65), rot=90, wired=("1", "2"), mpn="NCD0805R1 (red 0805)", lcsc="C84256", fpos={"Reference": (9.0, -1.0), "Value": (12.0, 1.5)}),
 dict(ref="#FLG01", sym="power:PWR_FLAG", value="PWR_FLAG", nets={"1": "+12V_IN"}, at=(57.15, 109.22), hide_ref=True, fpos={"Value": (-4.0, -3.5)}, nobom=True, pcb=False),
 dict(ref="#FLG02", sym="power:PWR_FLAG", value="PWR_FLAG", nets={"1": "+12V"}, at=(76.2, 109.22), hide_ref=True, fpos={"Value": (-4.0, -3.5)}, nobom=True, pcb=False),
  dict(ref="#FLG03", sym="power:PWR_FLAG", value="PWR_FLAG", nets={"1": "GND"}, at=(55.88, 121.92), hide_ref=True, nobom=True, pcb=False),
]
for i, at in enumerate([(127, 116.84), (139.7, 116.84), (152.4, 116.84), (165.1, 116.84)], 1):
    COMPS.append(dict(ref="H%d" % i, sym="Mechanical:MountingHole", value="M4/M3", fp="MountingHole:MountingHole_4.3mm_M4", nets={}, at=at, nobom=True))

NOTES = [
 ("PARTITORE HV  -  R1 200M + R2 200k = 1001:1.   G=1: 10 V = 10 kV.   G=2: 10 V = 5 kV", 25.4, 147.32, 1.8),
 ("Corrente a 10 kV: 50 uA.  P(R1) = 0.5 W (10% di 5 W), V(R1) = 67% di 15 kV.  P(R2) = 0.5 mW.", 25.4, 152.4, 1.5),
 ("Protezione: F1 GDT 90 V su DIV, R4 10k serie, D1 BAV199 clamp verso +12V/GND, C1 filtro (tau ~2 ms).", 25.4, 156.21, 1.5),
 ("U1 OPA197 (Ib ~5 pA): G=1 buffer (R6=0R, R7 NM); G=2 (R6=R7=10k 0.1%). R6/R7 saldate a mano.", 25.4, 160.02, 1.5),
 ("Alimentazione: 12 V esterna su J3 (la stessa del modulo ADC), D2 contro inversione di polarita'.", 25.4, 163.83, 1.5),
 ("H1-H4: fori 4.3 mm per torrette isolanti M4/M3.  JP1: by-pass del buffer (U1 non montato).", 25.4, 167.64, 1.5),
 ("J1 = HV+, J5 = HV- (ritorno alimentatore HV, = GND): piazzole a saldare per filo HV + fori fascetta.", 25.4, 171.45, 1.5),
]

# BOM variants for JLCPCB assembly: (value, mpn) overrides, None = do not fit
# R6/R7 (gain) are SMD but hand-soldered by the user per variant: not in the JLC assembly files
HAND_SMD = ("R6", "R7")

def schematic():
    G = 93.98    # GND rail
    V = 50.8     # +12V rail
    W = [
        [(35.56, 60.96), (44.45, 60.96)],                       # J1 (HV+) -> R1
        [(52.07, 60.96), (91.44, 60.96)],                       # DIV bus -> R4
        [(60.96, 60.96), (60.96, 69.85)], [(88.9, 60.96), (88.9, 68.58)],   # R2, F1
        [(99.06, 60.96), (132.08, 60.96)],                      # VPROT bus -> U1 +IN
        [(109.22, 60.96), (109.22, 68.58)], [(121.92, 60.96), (121.92, 69.85)],   # D1, C1
        [(125.73, 60.96), (125.73, 45.72), (135.89, 45.72)],    # VPROT -> JP1
        [(147.32, 63.5), (153.67, 63.5)],                       # U1 out -> R5
        [(149.86, 63.5), (149.86, 78.74)],                      # U1 out -> Rf (R6)
        [(142.24, 78.74), (129.54, 78.74), (129.54, 66.04), (132.08, 66.04)],  # Rf -> -IN
        [(129.54, 78.74), (129.54, 81.28)],                     # -IN -> Rg (R7)
        [(161.29, 63.5), (170.18, 63.5), (170.18, 66.04), (175.26, 66.04)],  # OUT -> J2
        [(143.51, 45.72), (170.18, 45.72), (170.18, 63.5)],     # JP1 -> OUT
        # GND rail and drops
        [(35.56, G), (172.72, G)],
        [(60.96, 77.47), (60.96, G)], [(88.9, 78.74), (88.9, G)], [(116.84, 73.66), (116.84, G)],
        [(121.92, 77.47), (121.92, G)], [(129.54, 88.9), (129.54, G)], [(137.16, 71.12), (137.16, G)],
        [(175.26, 68.58), (172.72, 68.58), (172.72, G)],
        [(40.64, G), (40.64, 121.92), (55.88, 121.92)],        # GND rail -> supply GND (left of J3, no crossings)
        [(50.8, 111.76), (55.88, 111.76), (55.88, 121.92), (93.98, 121.92)],
        [(83.82, 118.11), (83.82, 121.92)], [(93.98, 118.11), (93.98, 121.92)],
        # +12V
        [(50.8, 109.22), (62.23, 109.22)],                      # J3 -> D2 anode
        [(69.85, 109.22), (101.6, 109.22)],                     # D2 cathode -> C2/C3 -> D1
        [(83.82, 109.22), (83.82, 110.49)], [(93.98, 109.22), (93.98, 110.49)],
        [(101.6, 109.22), (101.6, 73.66)], [(101.6, 73.66), (101.6, V)],
        [(101.6, V), (137.16, V), (137.16, 55.88)],
        [(101.6, 109.22), (109.22, 109.22)],                    # +12V -> R8 (power LED)
        [(109.22, 124.46), (109.22, 125.73), (93.98, 125.73), (93.98, 121.92)],   # LED K -> GND
    ]
    J = [(60.96, 60.96), (88.9, 60.96), (109.22, 60.96), (121.92, 60.96), (125.73, 60.96), (149.86, 63.5), (170.18, 63.5),
         (129.54, 78.74), (60.96, G), (88.9, G), (116.84, G), (121.92, G), (129.54, G), (137.16, G), (40.64, G), (55.88, 121.92),
         (83.82, 121.92), (83.82, 109.22), (93.98, 109.22), (57.15, 109.22), (76.2, 109.22), (101.6, 73.66), (101.6, 109.22), (93.98, 121.92)]
    T = list(NOTES) + [("ALTA TENSIONE", 30.48, 40.64, 2.0), ("BASSA TENSIONE (elettronica)", 99.06, 38.1, 1.5), ("Alimentazione 12 V esterna", 40.64, 101.6, 1.5), ("OUTPUT RATIO SET BY R6/R7 (saldate a mano):", 124.46, 99.06, 1.4), ("G=1:  R6 = 0Ω,  R7 non montata   ->  10 V = 10 kV", 124.46, 102.87, 1.3), ("G=2:  R6 = R7 = 10kΩ 0.1%   ->  10 V = 5 kV", 124.46, 106.68, 1.3)]
    schgen.write(os.path.join(OUT, NAME + ".kicad_sch"), NAME, "Partitore HV 10 kV", COMPS, T, paper="A4", rev="6", date="2026-12-07", wires=W, junctions=J, pin_labels=False)

def pcb():
    B = pcbgen.Board(libdir=ROOT)
    # schematic has wires only (no labels): use eeschema's automatic net names on the PCB too
    B.netmap = {"HV": "Net-(J1-Pin_1)", "DIV": "Net-(F1-Pad1)", "VPROT": "Net-(JP1-A)", "BUF": "Net-(R5-Pad1)",
                "FB": "Net-(U1--)", "OUT": "Net-(J2-Pin_1)", "GND": "Net-(D3-K)", "+12V": "Net-(D1-A)",
                "+12V_IN": "Net-(D2-A)", "LEDA": "Net-(D3-A)"}
    W, H = 130.0, 90.0
    yh = 12.0  # HV row
    def put(ref, x, y, rot=0, side="F"):
        c = next(c for c in COMPS if c["ref"] == ref)
        return B.place(ref, c["fp"], c["value"], x, y, rot, c["nets"], side, c.get("dnp"))
    P = B.pad
    # ---------------- HV / divider row (top) ----------------
    put("J1", 12.5, 16); put("J5", 12.5, H - 16)   # mirror of J1 (12.5, 16): 58 mm centre-centre, 50 mm pad-pad (IPC-2221B B2 uncoated, 10 kV)
    put("R1", 20.5, yh)               # pads 20.5 .. 83.5
    put("R2", 89, yh)                 # pads 89 .. 118 (DIV .. GND)
    put("F1", 89, 22)                 # pads 89 .. 101.7 (DIV .. GND)
    B.track("HV", [P("J1", "1"), P("R1", "1")], w=2.5, layer="B")
    # HV- return lug on the front edge, far from HV+, tied to GND along the bottom edge
    j5 = P("J5", "1")
    B.track("GND", [j5, (j5[0], H - 2), (84, H - 2)], w=1.5, layer="B"); B.via("GND", 84, H - 2, 1.0, 0.5)
    d = P("R1", "2"); r21 = P("R2", "1"); f11 = P("F1", "1")
    B.track("DIV", [d, r21], w=1.5, layer="B")
    B.track("DIV", [r21, f11], w=1.0, layer="B")
    # ---------------- control electronics (bottom right, x >= 72) ----------------
    put("R4", 115, 38, 180)           # pad1 (DIV) right, pad2 (VPROT) left
    put("D1", 109, 40.5)
    put("C1", 105, 40.5, 270)
    put("U1", 96, 42, 180)
    put("R6", 93, 47.5, 180)
    put("R7", 99, 47.5)
    put("R5", 88, 44, 270)
    put("JP1", 101, 35, 180)
    put("C2", 90, 37.5, 270)
    put("C3", 94, 36)
    put("J3", 124, 62, 90)            # 12 V in, right edge (opposite HV input), wire entry facing the edge
    put("J2", 124, 77, 90)            # OUT to ADC, right edge
    put("D2", 116, 46.5, 90)
    # mounting holes for insulating standoffs (4.3 mm: M4, or M3 with washer): rectangle at the 4 corners, 121 x 81 mm
    for ref, (x, y) in zip(["H1", "H2", "H3", "H4"], [(4.5, 4.5), (W - 4.5, 4.5), (4.5, H - 4.5), (W - 4.5, H - 4.5)]):
        put(ref, x, y)
        c = pcbgen.pcbnew.PCB_SHAPE(B.b); c.SetShape(pcbgen.pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbgen.pcbnew.F_SilkS)
        c.SetWidth(pcbgen.mm(0.2)); c.SetCenter(B.v(x, y)); c.SetEnd(B.v(x + 4.0, y)); B.b.Add(c)
    # DIV down through the right bridge to R4 (F.Cu); GND of R2/F1 back on B.Cu
    r4a = P("R4", "1"); xb = 121.0
    B.track("DIV", [f11, (f11[0], 26), (xb, 26), (xb, r4a[1]), r4a], w=0.5)
    r22 = P("R2", "2"); f13 = P("F1", "3")
    B.track("GND", [r22, (r22[0], 40)], w=0.8, layer="B")
    B.track("GND", [f13, (f13[0], 25), (r22[0], 25)], w=0.8, layer="B")
    B.via("GND", r22[0], 40, 1.0, 0.5)
    # VPROT bus along y = 38
    r4b = P("R4", "2"); d13 = P("D1", "3"); c11 = P("C1", "1"); u3 = P("U1", "3"); jp1a = P("JP1", "1"); jp1b = P("JP1", "2")
    yb = r4b[1]; xv = 101.5
    B.track("VPROT", [r4b, (d13[0], yb)], w=0.4); B.track("VPROT", [(d13[0], yb), d13], w=0.4)
    B.track("VPROT", [(d13[0], yb), (c11[0], yb)], w=0.4); B.track("VPROT", [(c11[0], yb), c11], w=0.4)
    B.track("VPROT", [(c11[0], yb), (xv, yb)], w=0.4)
    B.track("VPROT", [(xv, yb), (xv, u3[1]), u3], w=0.4)
    B.track("VPROT", [(xv, yb), (xv, jp1a[1]), jp1a], w=0.4)
    # feedback: -IN(2) -> via under U1 -> B.Cu -> node between Rf (R6) and Rg (R7)
    u2 = P("U1", "2"); u6 = P("U1", "6"); r5a = P("R5", "1"); r5b = P("R5", "2")
    ux = 96.0; yf = P("R6", "1")[1]
    B.track("FB", [u2, (ux, u2[1])], w=0.3); B.via("FB", ux, u2[1])
    B.track("FB", [(ux, u2[1]), (ux, yf)], w=0.3, layer="B"); B.via("FB", ux, yf)
    B.track("FB", [P("R6", "1"), (ux, yf), P("R7", "1")], w=0.3)
    # OUT of op-amp (BUF) -> R5 and Rf
    xo = 90.6
    B.track("BUF", [u6, (xo, u6[1]), (xo, P("R6", "2")[1]), P("R6", "2")], w=0.3)
    B.track("BUF", [(xo, u6[1]), (r5a[0], u6[1]), r5a], w=0.3)
    # OUT -> J2 and bypass jumper
    j21 = P("J2", "1")
    B.track("OUT", [r5b, (r5b[0], 52), (85, 52)], w=0.4)
    B.track("OUT", [jp1b, (jp1b[0], 33), (85, 33), (85, 52), (85, j21[1]), j21], w=0.4)
    # +12V: D2 -> bus on B.Cu -> U1 pin 7, C2/C3, D1 pin 2
    u7 = P("U1", "7"); d12 = P("D1", "2"); c21 = P("C2", "1"); c31 = P("C3", "1")
    d2k = P("D2", "1"); d2a = P("D2", "2"); j32 = P("J3", "2")
    vp = (u7[0] - 1.9, u7[1])
    B.track("+12V", [u7, vp]); B.via("+12V", *vp)
    vd = (d12[0] + 1.5, d12[1] + 1.2)
    B.track("+12V", [d12, (d12[0], vd[1]), vd], w=0.4); B.via("+12V", *vd)
    B.via("+12V", c21[0], c21[1] - 1.4)
    B.track("+12V", [c21, (c21[0], c21[1] - 1.4)], w=0.4)
    B.track("+12V", [c31, (c31[0], 33.8), (c21[0], 33.8), (c21[0], c21[1] - 1.4)], w=0.4)
    yv = 54.5
    B.track("+12V", [vp, (vp[0], 50), (vd[0], 50), vd], w=0.5, layer="B")
    B.track("+12V", [(c21[0], c21[1] - 1.4), (c21[0] - 2.2, c21[1] - 1.4), (c21[0] - 2.2, 50), (vp[0], 50)], w=0.5, layer="B")
    B.track("+12V", [(d2k[0] + 2.2, d2k[1]), (d2k[0] + 2.2, 50), (vd[0], 50)], w=0.5, layer="B")
    B.via("+12V", d2k[0] + 2.2, d2k[1])
    B.track("+12V", [d2k, (d2k[0] + 2.2, d2k[1])], w=0.5)
    B.track("+12V_IN", [j32, (j32[0], d2a[1] - 2.0), (d2a[0], d2a[1] - 2.0), d2a], w=0.8)
    c32 = P("C3", "2"); c22 = P("C2", "2")
    B.track("GND", [c32, (97.2, c32[1])], w=0.5); B.via("GND", 97.2, c32[1])
    B.track("GND", [c22, (c22[0], 39.6), (91.8, 39.6)], w=0.5); B.via("GND", 91.8, 39.6)
    # power LED: +12V -> R8 -> D3 -> GND (pour)
    put("R8", 104, 54, 270); put("D3", 104, 58, 90)
    B.via("+12V", 104, 50, 0.8, 0.4)
    B.track("+12V", [(104, 50), P("R8", "1")], w=0.4)
    B.track("LEDA", [P("R8", "2"), P("D3", "2")], w=0.4)
    # GND pours: control zone only
    lv = [(82, 31.5), (W - 0.5, 31.5), (W - 0.5, H - 0.5), (82, H - 0.5)]
    B.zone("GND", "F", lv); B.zone("GND", "B", lv)
    B.edge_rect(0, 0, W, H)
    B.b.GetDesignSettings().SetAuxOrigin(B.v(0, H))
    # isolation slot: HV row + divider tap (top) vs. control electronics (bottom)
    B.slot_h(4, 116, 29.5, 2.0)
    # silkscreen
    B.text("! HIGH-VOLTAGE 10 kV !", 50, 3.5, 2.0, thick=0.35)
    B.text("HV +", 22, 3.5, 1.5, thick=0.3)
    B.text("HV - (RETURN)", 28, H - 6, 1.5, thick=0.3)
    B.text("DIVIDER", 103.5, 3.5, 1.0, thick=0.15)
    B.text("NO COPPER: HV ISOLATION ZONE", 38, 33.8, 1.0, thick=0.18)
    # marker-pen field: this board's fitted values and ratio
    bx0, bx1, by0, by1 = 12, 64, 36, 45.5
    for a, b in [((bx0, by0), (bx1, by0)), ((bx1, by0), (bx1, by1)), ((bx1, by1), (bx0, by1)), ((bx0, by1), (bx0, by0))]:
        B.silk_line(a, b, w=0.25)
    B.text("THIS BOARD:  R6 = _______   R7 = _______   G = _____", 38, 38.5, 1.0, thick=0.18)
    B.text("RATIO  1 : __________     10 V = ______ kV", 38, 42.5, 1.3, thick=0.22)
    B.text("HV DIVIDER  (1001 : 1)", 38, 49, 1.2, thick=0.22)
    B.text("R1: 200MΩ 5W 15kV", 38, 51.8, 1.2, thick=0.22)
    B.text("R2: 200kΩ 2W", 38, 54.6, 1.2, thick=0.22)
    B.text("OUTPUT RATIO SET BY R6/R7", 38, 59, 1.2, thick=0.22)
    B.text("G=1,  R6: 0Ω,  R7: not fitted   (10 V = 10 kV)", 38, 61.8, 1.2, thick=0.22)
    B.text("G=2,  R6: 10kΩ,  R7: 10kΩ   (10 V = 5 kV)", 38, 64.6, 1.2, thick=0.22)
    B.text("R6 ALWAYS FITTED", 94, 53.3, 0.8, thick=0.15)
    B.text("0Ω, G=1", 94, 55.0, 0.8, thick=0.15)
    B.text("10kΩ, G=2", 94, 56.7, 0.8, thick=0.15)
    B.text("PWR", 107.5, 58, 0.9, thick=0.15)
    B.text("J3: 12 V IN", 122.5, 52.3, 1.0, thick=0.18)
    B.text("J2: TO ADC", 122.5, 67.3, 1.0, thick=0.18)
    for lab, ref, pn in (("+12V", "J3", "2"), ("GND", "J3", "1"), ("GND", "J2", "2"), ("OUT", "J2", "1")):
        B.text(lab, 115.3, P(ref, pn)[1], 0.9, thick=0.15)
    for r in ("J2", "J3"): B.fps[r].Reference().SetVisible(False)
    for r in ("H1", "H2", "H3", "H4"): B.fps[r].Reference().SetVisible(False)
    B.fps["F1"].Reference().SetPosition(B.v(95.35, 27.5)); B.fps["J1"].Reference().SetPosition(B.v(19, 21)); B.fps["J5"].Reference().SetPosition(B.v(19, H - 21)); B.fps["C2"].Reference().SetPosition(B.v(87, 37.5))
    B.text("IZ0JNY  HV_Divider_10kV  rev6b", 48, 56, 1.0, layer=pcbgen.pcbnew.B_SilkS, thick=0.15)
    path = os.path.join(OUT, NAME + ".kicad_pcb")
    B.finish(path)
    return path

if __name__ == "__main__":
    schematic()
    p = pcb()
    projfiles.write(OUT, NAME)
    print("done", p)
