"""Helpers to build a KiCad 7 board with pcbnew."""
import pcbnew, os
from pcbnew import FromMM as mm, VECTOR2I as V

STD = "/usr/share/kicad/footprints"

class Board:
    def __init__(self, ox=50.0, oy=50.0, libdir=None):
        self.b = pcbnew.BOARD()
        self.ox, self.oy = ox, oy
        self.libdir = libdir
        self.nets = {}
        self.fps = {}
        self.netmap = {}
    def v(self, x, y): return V(mm(x + self.ox), mm(y + self.oy))
    def net(self, name):
        name = self.netmap.get(name, name if name.startswith("/") else "/" + name)   # match eeschema net names
        if name not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.b, name); self.b.Add(n); self.nets[name] = n
        return self.nets[name]
    def place(self, ref, fpid, value, x, y, rot=0, nets=None, side="F", dnp=False):
        lib, name = fpid.split(":")
        path = os.path.join(self.libdir, "HV_Divider.pretty") if lib == "HV_Divider" else os.path.join(STD, lib + ".pretty")
        fp = pcbnew.FootprintLoad(path, name)
        if fp is None: raise RuntimeError(fpid)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref); fp.SetValue(value)
        self.b.Add(fp)
        fp.SetPosition(self.v(x, y))
        if side == "B": fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(rot)
        if dnp:
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM)
        for p in fp.Pads():
            n = (nets or {}).get(p.GetNumber())
            if n: p.SetNet(self.net(n))
        self.fps[ref] = fp
        return fp
    def pad(self, ref, num):
        for p in self.fps[ref].Pads():
            if p.GetNumber() == num:
                q = p.GetPosition(); return (pcbnew.ToMM(q.x) - self.ox, pcbnew.ToMM(q.y) - self.oy)
        raise KeyError((ref, num))
    def track(self, net, pts, w=0.5, layer="F"):
        L = pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(self.b); t.SetStart(self.v(*a)); t.SetEnd(self.v(*b))
            t.SetWidth(mm(w)); t.SetLayer(L); t.SetNet(self.net(net)); self.b.Add(t)
    def via(self, net, x, y, d=0.8, drill=0.4):
        t = pcbnew.PCB_VIA(self.b); t.SetPosition(self.v(x, y)); t.SetWidth(mm(d)); t.SetDrill(mm(drill))
        t.SetNet(self.net(net)); self.b.Add(t)
    def edge_rect(self, x0, y0, x1, y1, r=4.0):
        def seg(a, b):
            s = pcbnew.PCB_SHAPE(self.b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
            s.SetWidth(mm(0.1)); s.SetStart(self.v(*a)); s.SetEnd(self.v(*b)); self.b.Add(s)
        def arc(c, start, ang):
            s = pcbnew.PCB_SHAPE(self.b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
            s.SetWidth(mm(0.1)); s.SetCenter(self.v(*c)); s.SetStart(self.v(*start))
            s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); self.b.Add(s)
        seg((x0 + r, y0), (x1 - r, y0)); seg((x1, y0 + r), (x1, y1 - r))
        seg((x1 - r, y1), (x0 + r, y1)); seg((x0, y1 - r), (x0, y0 + r))
        arc((x1 - r, y0 + r), (x1 - r, y0), 90); arc((x1 - r, y1 - r), (x1, y1 - r), 90)
        arc((x0 + r, y1 - r), (x0 + r, y1), 90); arc((x0 + r, y0 + r), (x0, y0 + r), 90)
    def slot_h(self, x0, x1, y, w=2.0):
        """Routed isolation slot (Edge.Cuts outline), horizontal, rounded ends."""
        r = w / 2.0
        def seg(a, b):
            t = pcbnew.PCB_SHAPE(self.b); t.SetShape(pcbnew.SHAPE_T_SEGMENT); t.SetLayer(pcbnew.Edge_Cuts)
            t.SetWidth(mm(0.1)); t.SetStart(self.v(*a)); t.SetEnd(self.v(*b)); self.b.Add(t)
        def arc(c, st):
            t = pcbnew.PCB_SHAPE(self.b); t.SetShape(pcbnew.SHAPE_T_ARC); t.SetLayer(pcbnew.Edge_Cuts)
            t.SetWidth(mm(0.1)); t.SetCenter(self.v(*c)); t.SetStart(self.v(*st))
            t.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T)); self.b.Add(t)
        seg((x0, y - r), (x1, y - r)); seg((x1, y + r), (x0, y + r))
        arc((x1, y), (x1, y - r)); arc((x0, y), (x0, y + r))
    def slot_v(self, x, y0, y1, w=2.0):
        r = w / 2.0
        def seg(a, b):
            t = pcbnew.PCB_SHAPE(self.b); t.SetShape(pcbnew.SHAPE_T_SEGMENT); t.SetLayer(pcbnew.Edge_Cuts)
            t.SetWidth(mm(0.1)); t.SetStart(self.v(*a)); t.SetEnd(self.v(*b)); self.b.Add(t)
        def arc(c, st):
            t = pcbnew.PCB_SHAPE(self.b); t.SetShape(pcbnew.SHAPE_T_ARC); t.SetLayer(pcbnew.Edge_Cuts)
            t.SetWidth(mm(0.1)); t.SetCenter(self.v(*c)); t.SetStart(self.v(*st))
            t.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(180, pcbnew.DEGREES_T)); self.b.Add(t)
        seg((x + r, y0), (x + r, y1)); seg((x - r, y1), (x - r, y0))
        arc((x, y1), (x + r, y1)); arc((x, y0), (x - r, y0))
    def text(self, s, x, y, size=1.5, layer=pcbnew.F_SilkS, thick=0.25, rot=0):
        t = pcbnew.PCB_TEXT(self.b); t.SetText(s); t.SetPosition(self.v(x, y)); t.SetLayer(layer)
        t.SetTextSize(V(mm(size), mm(size))); t.SetTextThickness(mm(thick)); t.SetTextAngleDegrees(rot)
        if layer in (pcbnew.B_SilkS, pcbnew.B_Cu): t.SetMirrored(True)
        self.b.Add(t)
    def silk_line(self, a, b, w=0.3, layer=pcbnew.F_SilkS):
        s = pcbnew.PCB_SHAPE(self.b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
        s.SetWidth(mm(w)); s.SetStart(self.v(*a)); s.SetEnd(self.v(*b)); self.b.Add(s)
    def silk_poly(self, pts, layer=pcbnew.F_SilkS, w=0.1, fill=True):
        s = pcbnew.PCB_SHAPE(self.b); s.SetShape(pcbnew.SHAPE_T_POLY); s.SetLayer(layer); s.SetWidth(mm(w))
        s.SetFilled(fill)
        s.SetPolyPoints([self.v(x, y) for x, y in pts]); self.b.Add(s)
    def hv_warning(self, cx, cy, side=8.0):
        """ISO 7010 W012-style warning: triangle outline with a lightning bolt, centred at (cx, cy)."""
        import math
        h = side * math.sqrt(3) / 2
        A = (cx, cy - 2 * h / 3); Bp = (cx - side / 2, cy + h / 3); C = (cx + side / 2, cy + h / 3)
        for a, b in ((A, Bp), (Bp, C), (C, A)): self.silk_line(a, b, w=0.45)
        k = side / 8.0
        bolt = [(0.55, -2.6), (-0.9, 0.2), (0.05, 0.2), (-0.6, 2.2), (1.0, -0.6), (0.05, -0.6), (0.85, -2.6)]
        self.silk_poly([(cx + x * k, cy + 0.35 * k + y * k * 0.85) for x, y in bolt])
    def arrow(self, tail, head, w=0.5, hl=2.2, hw=1.6):
        import math
        dx, dy = head[0] - tail[0], head[1] - tail[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        base = (head[0] - ux * hl, head[1] - uy * hl)
        self.silk_line(tail, base, w=w)
        self.silk_poly([head, (base[0] - uy * hw, base[1] + ux * hw), (base[0] + uy * hw, base[1] - ux * hw)])
    def zone(self, net, layer, poly, clearance=0.5, keepout=False):
        z = pcbnew.ZONE(self.b)
        z.SetLayer(pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu)
        o = z.Outline(); o.NewOutline()
        for x, y in poly: o.Append(mm(x + self.ox), mm(y + self.oy))
        if keepout:
            z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(False)
            z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
            z.SetLayerSet(pcbnew.LSET.AllCuMask(2))
        else:
            z.SetNet(self.net(net)); z.SetLocalClearance(mm(clearance)); z.SetMinThickness(mm(0.3))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            z.SetThermalReliefGap(mm(0.5)); z.SetThermalReliefSpokeWidth(mm(0.5))
        self.b.Add(z); return z
    def finish(self, path, min_clear=0.25):
        ds = self.b.GetDesignSettings()
        ds.m_MinClearance = mm(0.2)
        ds.SetCopperLayerCount(2)
        self.b.Save(path)
        b2 = pcbnew.LoadBoard(path)
        b2.BuildConnectivity()
        filler = pcbnew.ZONE_FILLER(b2); filler.Fill(b2.Zones())
        b2.Save(path)
        self.b = b2
