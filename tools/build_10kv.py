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
 dict(ref="J1", sym="Connector_Generic:Conn_01x01", value="HV_IN 10kV max (da alimentatore)", fp="HV_Divider:HV_Lug_M3_D10", nets={"1": "HV"}, at=(30.48, 60.96), rot=180, wired=('1',)),
 dict(ref="J5", sym="Connector_Generic:Conn_01x01", value="HV_OUT (verso carico)", fp="HV_Divider:HV_Lug_M3_D10", nets={"1": "HV"}, at=(30.48, 50.8), rot=180, wired=("1",)),
 dict(ref="R1", sym="Device:R", value="200M 5W 15kV", fp="HV_Divider:R_Axial_HV_L51_D9_P58", nets={"1": "HV", "2": "DIV"}, at=(48.26, 60.96), rot=90, wired=('1', '2')),
 dict(ref="R2", sym="Device:R", value="200k 2W (100k per div. n.2)", fp="HV_Divider:R_Axial_L18_D8_P24", nets={"1": "DIV", "2": "GND"}, at=(60.96, 73.66), fields={"Note": "200k (div. n.1) o 100k (div. n.2), 2 W"}, wired=('1',)),
 dict(ref="F1", sym="Device:GDT_2Pin", value="GDT 90V (SL1002A090)", fp="HV_Divider:GDT_Axial_D8_L6_P12.7", nets={"1": "DIV", "3": "GND"}, at=(88.9, 73.66), rot=180, wired=('1',), mpn="SL1002A090 (o GDT 90V 2 elettrodi)"),
 dict(ref="R4", sym="Device:R", value="10k", fp=R0805, nets={"1": "DIV", "2": "VPROT"}, at=(95.25, 60.96), rot=90, wired=('1', '2'), mpn="0805 10k 1%"),
 dict(ref="D1", sym="Diode:BAV99", value="BAV199 (clamp)", fp="Package_TO_SOT_SMD:SOT-23", nets={"1": "GND", "2": "+12V", "3": "VPROT"}, at=(109.22, 73.66), rot=180, wired=('3',), mpn="BAV199,215"),
 dict(ref="C1", sym="Device:C", value="10n C0G", fp=C0805, nets={"1": "VPROT", "2": "GND"}, at=(119.38, 73.66), wired=('1',), mpn="CL21C103JBANNNC (C0G)"),
 dict(ref="U1", nc_unlisted=True, sym="Amplifier_Operational:OPA333xxD", value="OPA197ID", fp="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", nets={"3": "VPROT", "2": "BUF", "6": "BUF", "7": "+12V", "4": "GND"}, at=(139.7, 63.5), ds="https://www.ti.com/lit/ds/symlink/opa197.pdf", wired=('2', '3', '6'), mpn="OPA197IDR"),
 dict(ref="R5", sym="Device:R", value="100R", fp=R0805, nets={"1": "BUF", "2": "OUT"}, at=(157.48, 63.5), rot=90, wired=('1', '2'), mpn="0805 100R 1%"),
 dict(ref="JP1", sym="Jumper:SolderJumper_2_Open", value="BYPASS (open)", fp="Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", nets={"1": "VPROT", "2": "OUT"}, at=(139.7, 45.72), wired=('1', '2')),
 dict(ref="J2", sym="Connector:Screw_Terminal_01x02", value="OUT to ADC", fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", nets={"1": "OUT", "2": "GND"}, at=(180.34, 66.04), wired=('1',), mpn="MKDS 1,5/2-5,08 (o KF128-5.08-2P)"),
 dict(ref="J3", sym="Connector:Screw_Terminal_01x02", value="12V IN (esterna)", fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", nets={"1": "GND", "2": "+12V_IN"}, at=(45.72, 111.76), mpn="MKDS 1,5/2-5,08 (o KF128-5.08-2P)"),
 dict(ref="D2", sym="Device:D", value="SS14 (protezione inversione)", fp="Diode_SMD:D_SMA", nets={"1": "+12V", "2": "+12V_IN"}, at=(66.04, 111.76), mpn="SS14", lcsc="C2480"),
 dict(ref="C2", sym="Device:C", value="100n", fp=C0805, nets={"1": "+12V", "2": "GND"}, at=(83.82, 114.3), mpn="0805 100nF X7R 50V"),
 dict(ref="C3", sym="Device:C", value="10u 25V", fp="Capacitor_SMD:C_1206_3216Metric", nets={"1": "+12V", "2": "GND"}, at=(93.98, 114.3), mpn="1206 10uF 25V X7R"),
 dict(ref="J4", sym="Connector_Generic:Conn_01x01", value="GND / HV return", fp="MountingHole:MountingHole_3.2mm_M3_Pad", nets={"1": "GND"}, at=(45.72, 132.08)),
 dict(ref="#FLG01", sym="power:PWR_FLAG", value="PWR_FLAG", nets={"1": "+12V_IN"}, at=(73.66, 104.14), nobom=True, pcb=False),
  dict(ref="#FLG03", sym="power:PWR_FLAG", value="PWR_FLAG", nets={"1": "GND"}, at=(106.68, 104.14), nobom=True, pcb=False),
]
for i, at in enumerate([(127, 111.76), (139.7, 111.76), (152.4, 111.76), (165.1, 111.76)], 1):
    COMPS.append(dict(ref="H%d" % i, sym="Mechanical:MountingHole", value="M3 NYLON", fp="MountingHole:MountingHole_3.2mm_M3", nets={}, at=at, nobom=True))

NOTES = [
 ("PARTITORE HV 10 kV  -  rapporto (R1+R2)/R2 = 1001 : 1  ->  10 kV = 9.99 V (1 V = 1 kV)", 25.4, 147.32, 2.0),
 ("Corrente a 10 kV: 50 uA.  P(R1) = 0.5 W (10% di 5 W), V(R1) = 67% di 15 kV.  P(R2) = 0.5 mW.", 25.4, 152.4, 1.5),
 ("Protezione: F1 GDT 90 V su DIV, R4 10k serie, D1 BAV199 clamp verso +12V/GND, C1 filtro (tau ~2 ms).", 25.4, 156.21, 1.5),
 ("U1 OPA197 buffer rail-to-rail, Ib ~5 pA: carico ADC DFR1184 (~1 MOhm) non altera il rapporto.", 25.4, 160.02, 1.5),
 ("Alimentazione: 12 V esterna su J3 (la stessa del modulo ADC), D2 contro inversione di polarita'.", 25.4, 163.83, 1.5),
 ("JP1: by-pass del buffer (U1 non montato).  J4: collegare al ritorno (GND) dell'alimentatore HV.", 25.4, 167.64, 1.5),
]

def schematic():
    W = [
        [(35.56, 60.96), (44.45, 60.96)],                       # J1 -> R1
        [(35.56, 50.8), (40.64, 50.8), (40.64, 60.96)],          # J5 (HV out) on the HV line
        [(52.07, 60.96), (91.44, 60.96)],                       # DIV bus
        [(60.96, 60.96), (60.96, 69.85)], [(88.9, 60.96), (88.9, 68.58)],
        [(99.06, 60.96), (132.08, 60.96)],                      # VPROT bus -> U1 +IN
        [(109.22, 60.96), (109.22, 68.58)], [(119.38, 60.96), (119.38, 69.85)],
        [(125.73, 60.96), (125.73, 45.72), (135.89, 45.72)],    # VPROT -> JP1
        [(147.32, 63.5), (153.67, 63.5)],                       # U1 out -> R5
        [(149.86, 63.5), (149.86, 76.2), (129.54, 76.2), (129.54, 66.04), (132.08, 66.04)],  # feedback
        [(161.29, 63.5), (170.18, 63.5), (170.18, 66.04), (175.26, 66.04)],  # OUT -> J2
        [(143.51, 45.72), (170.18, 45.72), (170.18, 63.5)],     # JP1 -> OUT
    ]
    J = [(40.64, 60.96), (60.96, 60.96), (88.9, 60.96), (109.22, 60.96), (119.38, 60.96), (125.73, 60.96), (149.86, 63.5), (170.18, 63.5)]
    T = list(NOTES) + [("ALTA TENSIONE", 30.48, 40.64, 2.0), ("BASSA TENSIONE (elettronica)", 99.06, 38.1, 1.5), ("Alimentazione 12 V esterna", 40.64, 99.06, 1.5)]
    schgen.write(os.path.join(OUT, NAME + ".kicad_sch"), NAME, "Partitore HV 10 kV", COMPS, T, paper="A4", date="2026-12-07", wires=W, junctions=J,
                 net_labels=[("HV", 38.1, 60.96), ("DIV", 78.74, 60.96), ("VPROT", 101.6, 60.96), ("BUF", 149.86, 71.12), ("OUT", 165.1, 63.5)])

def pcb():
    B = pcbgen.Board(libdir=ROOT)
    W, H = 214.0, 46.0
    yh = 15.0  # HV row
    def put(ref, x, y, rot=0, side="F"):
        c = next(c for c in COMPS if c["ref"] == ref)
        return B.place(ref, c["fp"], c["value"], x, y, rot, c["nets"], side, c.get("dnp"))
    put("J1", 10, 8)
    put("J5", 10, 22)
    put("R1", 25, yh)                 # pads 25 .. 83
    put("R2", 90, yh)                 # pads 90 .. 114
    put("F1", 88, 27)                 # pads 88 .. 100.7
    put("R4", 150, 6)
    put("D1", 157, 10)
    put("C1", 162, 13, 270)
    put("U1", 177, 18)
    put("R5", 187, 21)
    put("JP1", 177, 8)
    put("C2", 185, 13)
    put("C3", 185, 9.5)
    put("J2", 195, 6)
    put("J3", 140, 36)
    put("D2", 152, 36, 180)
    put("J4", 208, 30)
    for ref, (x, y) in zip(["H1", "H2", "H3", "H4"], [(40, 41), (70, 41), (210, 4), (210, 41)]):
        put(ref, x, y)
    P = B.pad
    # HV input
    B.track("HV", [P("J1", "1"), P("J5", "1")], w=2.5, layer="B")
    B.track("HV", [P("J1", "1"), P("R1", "1")], w=2.5, layer="B")
    B.track("HV", [P("J5", "1"), P("R1", "1")], w=2.5, layer="B")
    # DIV node
    d = P("R1", "2")
    B.track("DIV", [d, P("R2", "1")], w=1.5, layer="B")
    B.track("DIV", [d, (d[0], 27)], w=1.0, layer="B")
    B.track("DIV", [(d[0], 27), P("F1", "1")], w=1.0, layer="B")
    r2 = P("R2", "1"); r4 = P("R4", "1")
    B.track("DIV", [r2, (r2[0], 6), r4], w=0.5, layer="F")
    # protection: VPROT bus along y = 6
    r4b = P("R4", "2"); d13 = P("D1", "3"); c1 = P("C1", "1"); u3 = P("U1", "3"); jp1a = P("JP1", "1"); jp1b = P("JP1", "2")
    yb = r4b[1]
    B.track("VPROT", [r4b, (d13[0], yb)], w=0.4); B.track("VPROT", [(d13[0], yb), d13], w=0.4)
    B.track("VPROT", [(d13[0], yb), (c1[0], yb)], w=0.4); B.track("VPROT", [(c1[0], yb), c1], w=0.4)
    B.track("VPROT", [(c1[0], yb), (170, yb)], w=0.4)
    B.track("VPROT", [(170, yb), (170, u3[1]), u3], w=0.4)
    B.track("VPROT", [(170, yb), (170, jp1a[1]), jp1a], w=0.4)
    # buffer: feedback OUT(6) -> -IN(2) on B.Cu through two vias
    u2 = P("U1", "2"); u6 = P("U1", "6"); r5a = P("R5", "1"); r5b = P("R5", "2")
    v1 = (u6[0] + 1.9, u6[1]); v2 = (u2[0] - 1.9, u2[1])
    B.track("BUF", [u6, v1, (v1[0], r5a[1]), r5a], w=0.3)
    B.via("BUF", *v1); B.via("BUF", *v2)
    B.track("BUF", [v1, (v1[0], 26), (v2[0], 26), v2], w=0.3, layer="B")
    B.track("BUF", [v2, u2], w=0.3)
    # output
    j2a = P("J2", "1"); xo = 192.0
    B.track("OUT", [r5b, (xo, r5b[1]), (xo, jp1b[1])], w=0.4)
    B.track("OUT", [(xo, jp1b[1]), (xo, j2a[1]), j2a], w=0.4)
    B.track("OUT", [jp1b, (xo, jp1b[1])], w=0.4)
    # +12V: U2 -> bus on B.Cu (y = 29) -> op-amp, decoupling, clamp diode
    u7 = P("U1", "7"); c2 = P("C2", "1"); c3 = P("C3", "1"); d12 = P("D1", "2"); 
    xs = 183.0
    B.track("+12V", [u7, (xs, u7[1]), (xs, 15.0)], w=0.5)
    B.track("+12V", [(xs, 15.0), (xs, c2[1]), c2], w=0.5)
    B.track("+12V", [(xs, c2[1]), (xs, c3[1]), c3], w=0.5)
    B.via("+12V", xs, 15.0, 1.0, 0.5)
    xd = d12[0] + 1.6
    B.track("+12V", [d12, (xd, d12[1])], w=0.4); B.via("+12V", xd, d12[1])
    B.track("+12V", [(xd, d12[1]), (xd, 29), (165, 29)], w=0.6, layer="B")
    B.track("+12V", [(165, 29), (xs, 29), (xs, 15.0)], w=0.6, layer="B")
    d2k = P("D2", "1"); d2a = P("D2", "2"); j32 = P("J3", "2")
    B.track("+12V_IN", [j32, d2a], w=0.8)
    B.track("+12V", [d2k, (165, d2k[1])], w=0.8); B.via("+12V", 165, d2k[1], 1.0, 0.5)
    B.track("+12V", [(165, d2k[1]), (165, 29)], w=0.6, layer="B")
    # GND pours (low-voltage electronics zone only, x >= 130)
    lv = [(130, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (130, H - 0.5)]
    B.zone("GND", "F", lv); B.zone("GND", "B", lv)
    B.edge_rect(0, 0, W, H)
    B.b.GetDesignSettings().SetAuxOrigin(B.v(0, H))
    # isolation slot between the HV row (J1, R1) and the lower part of the board
    B.slot_h(5, 76, 29.5, 2.0)
    # isolation slot between the divider tap (R1/R2/F1) and the control electronics
    B.slot_v(126, 9, 36, 2.0)
    B.text("DIVISORE", 104, 34, 1.2, thick=0.2)
    B.text("CONTROLLO", 150, 42, 1.2, thick=0.2)
    # ground return of the low arm and GDT, through the bottom bridge
    r22 = P("R2", "2"); f13 = P("F1", "3")
    B.track("GND", [f13, (f13[0], 42), (r22[0], 42)], w=0.8, layer="B")
    B.track("GND", [r22, (r22[0], 42), (136, 42)], w=0.8, layer="B")
    B.via("GND", 136, 42, 1.0, 0.5)
    # silkscreen
    B.text("! ALTA TENSIONE 10 kV !", 54, 4, 2.5, thick=0.4)
    B.text("HV IN", 21, 3, 1.5, thick=0.3)
    B.text("HV OUT", 21, 26.5, 1.5, thick=0.3)
    B.text("HV DIVIDER 10 kV  1001:1", 48, 35, 1.8, thick=0.3)
    B.text("GND / HV RETURN", 204, 37, 1.0, thick=0.15)
    B.text("OUT  GND", 197.5, 12.5, 1.0, thick=0.15)
    j22 = P("J2", "2"); B.track("GND", [j22, (j22[0], 14)], w=0.8, layer="B"); B.via("GND", j22[0], 14, 1.0, 0.5)
    c22 = P("C2", "2"); c32 = P("C3", "2"); B.via("GND", 188.8, 11.25, 0.8, 0.4)
    B.track("GND", [c22, (188.8, c22[1]), (188.8, 11.25)], w=0.5); B.track("GND", [c32, (188.8, c32[1]), (188.8, 11.25)], w=0.5)
    for r in ("H1","H2","H3","H4"): B.fps[r].Reference().SetVisible(False)
    B.fps["J2"].Reference().SetPosition(B.v(190, 3))
    B.text("GND   +12V", 142.5, 29, 1.0, thick=0.15)
    B.text("IZ0JNY  HV_Divider_10kV  rev2", 182, 42, 1.0, layer=pcbgen.pcbnew.B_SilkS, thick=0.15)
    path = os.path.join(OUT, NAME + ".kicad_pcb")
    B.finish(path)
    return path

if __name__ == "__main__":
    schematic()
    p = pcb()
    projfiles.write(OUT, NAME)
    print("done", p)
