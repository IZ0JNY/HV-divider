"""Generate the custom HV footprints into HV_Divider.pretty (KiCad 7 API)."""
import pcbnew, os, sys
from pcbnew import FromMM as mm, VECTOR2I as V

def vv(x, y): return V(mm(x), mm(y))

def shape(fp, kind, layer, a, b, w=0.12):
    s = pcbnew.FP_SHAPE(fp, kind)
    s.SetLayer(layer); s.SetWidth(mm(w))
    s.SetStart0(vv(*a)); s.SetEnd0(vv(*b))
    fp.Add(s); return s

def texts(fp, ref_y, val_y):
    fp.Reference().SetPos0(vv(0, ref_y)); fp.Reference().SetLayer(pcbnew.F_SilkS)
    fp.Value().SetPos0(vv(0, val_y)); fp.Value().SetLayer(pcbnew.F_Fab)

def tht(fp, num, x, y, size, drill, shape_=pcbnew.PAD_SHAPE_CIRCLE):
    p = pcbnew.PAD(fp)
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetLayerSet(p.PTHMask())
    p.SetShape(shape_); p.SetSize(vv(size, size)); p.SetDrillSize(vv(drill, drill))
    p.SetNumber(num); p.SetPos0(vv(x, y)); p.SetPosition(vv(x, y))
    fp.Add(p); return p

def slot(fp, x, y, length, width):
    p = pcbnew.PAD(fp)
    p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetLayerSet(p.UnplatedHoleMask())
    p.SetShape(pcbnew.PAD_SHAPE_OVAL); p.SetSize(vv(length, width))
    p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG); p.SetDrillSize(vv(length, width))
    p.SetNumber(""); p.SetPos0(vv(x, y)); p.SetPosition(vv(x, y))
    fp.Add(p)

def axial(name, L, D, P, pad=3.5, drill=1.3, with_slot=False, descr=""):
    fp = pcbnew.FOOTPRINT(None)
    fp.SetFPID(pcbnew.LIB_ID("HV_Divider", name))
    fp.SetDescription(descr or "Axial HV resistor, body L=%gmm D=%gmm, pitch %gmm" % (L, D, P))
    fp.SetKeywords("resistor axial high voltage")
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    x0 = (P - L) / 2.0
    tht(fp, "1", 0, 0, pad, drill); tht(fp, "2", P, 0, pad, drill)
    if with_slot:
        sl = min(P - pad - 6.0, L - 2.5)
        slot(fp, P / 2.0, 0, sl, 2.0)
    # body outline on silk + fab
    for layer, w in ((pcbnew.F_SilkS, 0.15), (pcbnew.F_Fab, 0.1)):
        shape(fp, pcbnew.SHAPE_T_RECT, layer, (x0, -D/2), (x0 + L, D/2), w)
        if layer == pcbnew.F_SilkS:
            shape(fp, pcbnew.SHAPE_T_SEGMENT, layer, (pad/2 + 0.4, 0), (x0, 0), w)
            shape(fp, pcbnew.SHAPE_T_SEGMENT, layer, (x0 + L, 0), (P - pad/2 - 0.4, 0), w)
    shape(fp, pcbnew.SHAPE_T_RECT, pcbnew.F_CrtYd, (-pad/2 - 0.5, -D/2 - 0.5), (P + pad/2 + 0.5, D/2 + 0.5), 0.05)
    texts(fp, -D/2 - 1.5, 0)
    fp.Reference().SetPos0(vv(P/2, -D/2 - 1.5)); fp.Value().SetPos0(vv(P/2, 0))
    return fp

def gdt(name="GDT_Axial_D8_L6_P12.7"):
    fp = pcbnew.FOOTPRINT(None)
    fp.SetFPID(pcbnew.LIB_ID("HV_Divider", name))
    fp.SetDescription("2-electrode axial gas discharge tube, body D8 x L6 mm (e.g. Littelfuse SL1002A090), pins 1/3")
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    P = 12.7
    tht(fp, "1", 0, 0, 2.2, 1.1); tht(fp, "3", P, 0, 2.2, 1.1)
    for layer, w in ((pcbnew.F_SilkS, 0.15), (pcbnew.F_Fab, 0.1)):
        shape(fp, pcbnew.SHAPE_T_RECT, layer, (P/2 - 3, -4), (P/2 + 3, 4), w)
    shape(fp, pcbnew.SHAPE_T_RECT, pcbnew.F_CrtYd, (-1.6, -4.5), (P + 1.6, 4.5), 0.05)
    fp.Reference().SetPos0(vv(P/2, -5.5)); fp.Reference().SetLayer(pcbnew.F_SilkS)
    fp.Value().SetPos0(vv(P/2, 5.5)); fp.Value().SetLayer(pcbnew.F_Fab)
    return fp

def lug(name="HV_Lug_M3_D10"):
    fp = pcbnew.FOOTPRINT(None)
    fp.SetFPID(pcbnew.LIB_ID("HV_Divider", name))
    fp.SetDescription("HV input terminal: plated M3 hole, 10 mm round pad (large radius limits corona). Use a ring lug + round-head screw.")
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    tht(fp, "1", 0, 0, 10.0, 3.2)
    s = pcbnew.FP_SHAPE(fp, pcbnew.SHAPE_T_CIRCLE); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(mm(0.05))
    s.SetStart0(vv(0, 0)); s.SetEnd0(vv(5.5, 0)); fp.Add(s)
    fp.Reference().SetPos0(vv(0, -7)); fp.Reference().SetLayer(pcbnew.F_SilkS)
    fp.Value().SetPos0(vv(0, 7)); fp.Value().SetLayer(pcbnew.F_Fab)
    return fp

def wire_pad(name="HV_WirePad_D8_Drill1.8_TieHoles"):
    """Solder pad for an HV wire (no metal screw): plated hole 1.8 mm, 8 mm round pad,
    two 2.6 mm unplated holes on the board-edge side for a cable-tie strain relief."""
    fp = pcbnew.FOOTPRINT(None)
    fp.SetFPID(pcbnew.LIB_ID("HV_Divider", name))
    fp.SetDescription("HV wire solder pad: PTH 1.8 mm in 8 mm round pad, cable-tie holes 2.6 mm at x=-7, y=+/-3.5")
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    tht(fp, "1", 0, 0, 8.0, 1.8)
    for y in (-3.5, 3.5):
        p = pcbnew.PAD(fp)
        p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetLayerSet(p.UnplatedHoleMask())
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetSize(vv(2.6, 2.6)); p.SetDrillSize(vv(2.6, 2.6))
        p.SetNumber(""); p.SetPos0(vv(-7, y)); p.SetPosition(vv(-7, y)); fp.Add(p)
    s = pcbnew.FP_SHAPE(fp, pcbnew.SHAPE_T_RECT); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(mm(0.05))
    s.SetStart0(vv(-9, -5)); s.SetEnd0(vv(4.5, 5)); fp.Add(s)
    fp.Reference().SetPos0(vv(0, -6)); fp.Reference().SetLayer(pcbnew.F_SilkS)
    fp.Value().SetPos0(vv(0, 6)); fp.Value().SetLayer(pcbnew.F_Fab)
    return fp

def dcdc_2x1(name="DCDC_URB_LD-30WR3_2x1_THT"):
    """Isolated DC-DC 2"x1" (Mornsun URB_LD-30WR3 pinout, also HI-LINK/YLPTEC clones), horizontal, top view.
    Datasheet layout: rows 45.72 mm apart; input row GND/Vin/Ctrl (pitch 5.08 / 10.16, offset 2.54),
    output row +Vo/0V/Trim (pitch 10.16). Hole 1.5 mm. Origin = body centre. Input on the left."""
    fp = pcbnew.FOOTPRINT(None)
    fp.SetFPID(pcbnew.LIB_ID("HV_Divider", name))
    fp.SetDescription(dcdc_2x1.__doc__.replace("\n", " "))
    fp.SetKeywords("DC-DC isolated 2x1 URB2409LD-30WR3")
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    pads = {"1": (-22.86, 2.54), "2": (-22.86, 7.62), "3": (-22.86, -7.62),
            "6": (22.86, 10.16), "5": (22.86, 0.0), "4": (22.86, -10.16)}
    for n, (x, y) in pads.items():
        p = tht(fp, n, x, y, 2.6, 1.5, pcbnew.PAD_SHAPE_RECT if n == "1" else pcbnew.PAD_SHAPE_CIRCLE)
    for layer, w in ((pcbnew.F_SilkS, 0.15), (pcbnew.F_Fab, 0.1)):
        shape(fp, pcbnew.SHAPE_T_RECT, layer, (-25.5, -12.8), (25.5, 12.8), w)
    shape(fp, pcbnew.SHAPE_T_SEGMENT, pcbnew.F_SilkS, (0, -12.8), (0, 12.8), 0.12)   # isolation barrier mark
    shape(fp, pcbnew.SHAPE_T_RECT, pcbnew.F_CrtYd, (-25.9, -13.2), (25.9, 13.2), 0.05)
    fp.Reference().SetPos0(vv(-12, 0)); fp.Reference().SetLayer(pcbnew.F_SilkS)
    fp.Value().SetPos0(vv(0, 0)); fp.Value().SetLayer(pcbnew.F_Fab)
    return fp

def tsr3n(name="Converter_DCDC_TRACO_TSR-3N_THT"):
    """TRACO TSR 3N (SIP-3, 14 x 7.6 x 10.2 mm), non-isolated 3 A regulator, top view.
    Datasheet (TSR 3N, Dec 2024): pins 1 +Vin, 2 GND, 3 +Vout, pitch 2.54 mm, square 0.64 mm pins,
    pin row 1.44 mm from the front face, centred on the 14 mm width. Hole 1.0 mm. Origin = pin 2."""
    fp = pcbnew.FOOTPRINT(None)
    fp.SetFPID(pcbnew.LIB_ID("HV_Divider", name))
    fp.SetDescription(tsr3n.__doc__.replace("\n", " "))
    fp.SetKeywords("DC-DC TRACO TSR-3N SIP-3")
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    for n, x in (("1", -2.54), ("2", 0.0), ("3", 2.54)):
        tht(fp, n, x, 0, 1.8, 1.0, pcbnew.PAD_SHAPE_RECT if n == "1" else pcbnew.PAD_SHAPE_CIRCLE)
    for layer, w in ((pcbnew.F_SilkS, 0.15), (pcbnew.F_Fab, 0.1)):
        shape(fp, pcbnew.SHAPE_T_RECT, layer, (-7.0, -1.44), (7.0, 6.16), w)
    shape(fp, pcbnew.SHAPE_T_RECT, pcbnew.F_CrtYd, (-7.4, -1.85), (7.4, 6.55), 0.05)
    fp.Reference().SetPos0(vv(0, 3.6)); fp.Reference().SetLayer(pcbnew.F_SilkS)
    fp.Value().SetPos0(vv(0, 5.0)); fp.Value().SetLayer(pcbnew.F_Fab)
    return fp

FOOTPRINTS = [
    lambda: axial("R_Axial_HV_L51_D9_P58", 51, 9, 58, with_slot=True, descr="HV glass-glaze resistor 5 W (HVR80A style), L51 D9, pitch 58 mm, slot under body"),
    lambda: axial("R_Axial_HV_L51_D9_P63", 51, 9, 63, with_slot=True, descr="HV glass-glaze resistor 5 W (HVR80A style), L51 D9, pitch 63 mm (extra room for lead bending), slot under body"),
    lambda: axial("R_Axial_L18_D8_P29", 18, 8, 29, pad=3.0, drill=1.2, descr="Glass-glaze resistor 2 W, L18 D8, pitch 29 mm (extra room for lead bending)"),
    lambda: axial("R_Axial_L18_D8_P24", 18, 8, 24, pad=3.0, drill=1.2, descr="Glass-glaze resistor 2 W, L18 D8, pitch 24 mm"),
    lambda: axial("R_Axial_L24_D9_P30", 24, 9, 30, pad=3.0, drill=1.2, descr="Glass-glaze resistor 3 W, L24 D9, pitch 30 mm"),
    lambda: axial("R_Axial_L100_D9_P110", 100, 9, 110, pad=3.5, drill=1.3, descr="Glass-glaze resistor 10 W, L100 D9, pitch 110 mm"),
    lambda: axial("R_Axial_HV_L100_D9_P110", 100, 9, 110, pad=4.0, drill=1.3, with_slot=True, descr="HV glass-glaze resistor 10 W, L100 D9, pitch 110 mm, slot under body"),
    lambda: axial("R_Axial_HV_L100_D9_P120", 100, 9, 120, pad=4.0, drill=1.3, with_slot=True, descr="HV resistor 10 W (RI80 style), L100 D9, pitch 120 mm (room for lead bending), slot under body"),
    lambda: axial("R_Axial_HV_L106_D9_P120", 106, 9, 120, pad=4.0, drill=1.3, with_slot=True, descr="HV resistor 1G 40 kV (Ohmite MOX-4, 105 x 8.8 mm), pitch 120 mm, slot under body"),
    lambda: axial("R_Axial_HV_L131_D9_P145", 131, 9, 145, pad=4.0, drill=1.3, with_slot=True, descr="HV resistor 1G 50 kV (Ohmite MOX-5, 130.6 x 8.8 mm), pitch 145 mm, slot under body"),
    gdt, lug, wire_pad, dcdc_2x1, tsr3n,
]

if __name__ == "__main__":
    lib = sys.argv[1]
    if not os.path.isdir(lib): pcbnew.FootprintLibCreate(lib)
    for f in FOOTPRINTS:
        fp = f()
        fp.SetReference("REF**"); fp.SetValue(fp.GetFPID().GetLibItemName().wx_str())
        pcbnew.FootprintSave(lib, fp)
    print(pcbnew.FootprintEnumerate(lib))
