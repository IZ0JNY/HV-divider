"""Minimal KiCad 7 schematic writer: symbols + net labels on every pin."""
import uuid, math
from sexplib import get_symbol

def U(): return str(uuid.uuid4())

def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'

def pin_xy(at, rot, p):
    px, py = p; r = math.radians(rot)
    x = at[0] + px*math.cos(r) - py*math.sin(r)
    y = at[1] - px*math.sin(r) - py*math.cos(r)
    return round(x, 2), round(y, 2)

def write(path, project, title, comps, texts=(), paper="A3", rev="1", date="", wires=(), junctions=(), net_labels=(), pin_labels=True):
    root = U()
    libs = {}
    out = []
    for c in comps:
        lib, name = c["sym"].split(":")
        s, pins = get_symbol(lib, name)
        libs[c["sym"]] = s
        c["_pins"] = pins
    out.append('(kicad_sch (version 20230121) (generator eeschema)\n  (uuid %s)\n  (paper "%s")\n' % (root, paper))
    out.append('  (title_block (title %s) (date %s) (rev %s) (company "IZ0JNY"))\n' % (q(title), q(date), q(rev)))
    out.append('  (lib_symbols\n' + "\n".join(libs.values()) + '\n  )\n')
    labels = []
    for c in comps:
        at = c["at"]; rot = c.get("rot", 0)
        props = [("Reference", c["ref"]), ("Value", c["value"]), ("Footprint", c.get("fp", "")), ("Datasheet", c.get("ds", "~"))]
        for k, v in c.get("fields", {}).items(): props.append((k, v))
        dnp = "yes" if c.get("dnp") else "no"
        o = '  (symbol (lib_id %s) (at %g %g %d) (unit 1) (in_bom %s) (on_board %s) (dnp %s) (uuid %s)\n' % (
            q(c["sym"]), at[0], at[1], rot, "no" if c.get("nobom") else "yes", "yes", dnp, U())
        for n, (k, v) in enumerate(props):
            hide = " hide" if k not in ("Reference", "Value") or (k == "Reference" and c.get("hide_ref")) else ""
            dy = {0: -2.54, 1: 2.54}.get(n, 0)
            ox = 3.0 if rot in (0, 180) else 0
            oy = dy if rot in (0, 180) else dy
            if rot in (90, 270):
                px, py, just = at[0], at[1] + {0: -2.8, 1: 3.0}.get(n, 0), ""
            else:
                px, py, just = at[0] + c.get("tx", 2.54), at[1] + dy, " (justify left)"
            ang = 90 if rot in (90, 270) else 0
            if k in c.get("fpos", {}):
                px, py = at[0] + c["fpos"][k][0], at[1] + c["fpos"][k][1]; just = " (justify left)"
            o += '    (property %s %s (at %g %g %d) (effects (font (size 1.27 1.27))%s%s))\n' % (
                q(k), q(v), px, py, ang, just, hide)
        for pn in c["_pins"]:
            o += '    (pin %s (uuid %s))\n' % (q(pn), U())
        o += '    (instances (project %s (path "/%s" (reference %s) (unit 1))))\n  )\n' % (q(project), root, q(c["ref"]))
        out.append(o)
        for pn, net in c.get("nets", {}).items():
            if net is None or pn in c.get("wired", ()) or not pin_labels: continue
            x, y = pin_xy(at, rot, c["_pins"][pn])
            labels.append((net, x, y))
        for pn in c["_pins"]:
            if pn not in c.get("nets", {}) and c.get("nc_unlisted"):
                x, y = pin_xy(at, rot, c["_pins"][pn])
                out.append('  (no_connect (at %g %g) (uuid %s))\n' % (x, y, U()))
    labels += list(net_labels)
    for net, x, y in labels:
        out.append('  (label %s (at %g %g 0) (fields_autoplaced) (effects (font (size 1.0 1.0)) (justify left bottom)) (uuid %s))\n' % (q(net), x, y, U()))
    segs = [(a, b) for w in wires for a, b in zip(w, w[1:])]
    pts = set(junctions) | {p for sg in segs for p in sg}
    def split(a, b):
        inner = [p for p in pts if p not in (a, b) and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                 and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
                 and abs((b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])) < 1e-6]
        inner.sort(key=lambda p: (p[0]-a[0])**2 + (p[1]-a[1])**2)
        chain = [a] + inner + [b]
        return list(zip(chain, chain[1:]))
    for a0, b0 in segs:
      for a, b in split(a0, b0):
            out.append('  (wire (pts (xy %g %g) (xy %g %g)) (stroke (width 0) (type default)) (uuid %s))\n' % (a[0], a[1], b[0], b[1], U()))
    for x, y in junctions:
        out.append('  (junction (at %g %g) (diameter 0) (color 0 0 0 0) (uuid %s))\n' % (x, y, U()))
    for t, x, y, sz in texts:
        out.append('  (text %s (at %g %g 0) (effects (font (size %g %g)) (justify left top)) (uuid %s))\n' % (q(t), x, y, sz, sz, U()))
    out.append('  (sheet_instances (path "/" (page "1")))\n)\n')
    open(path, "w").write("".join(out))
