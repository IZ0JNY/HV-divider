"""Create JLCPCB fabrication files: Gerbers+drill zip, BOM csv, CPL csv.
usage: /usr/bin/python3 tools/fab.py <project_dir> <name> <build_module>"""
import os, sys, subprocess, csv, zipfile, glob, importlib
d, name, mod = sys.argv[1:4]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
M = importlib.import_module(mod)
out = os.path.join(d, "fab"); g = os.path.join(out, "gerber"); os.makedirs(g, exist_ok=True)
for f in glob.glob(g + "/*"): os.remove(f)
pcb = os.path.join(d, name + ".kicad_pcb")
layers = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"
subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "-l", layers, "--subtract-soldermask", "--no-x2", "--use-drill-file-origin", "-o", g + "/", pcb], check=True, capture_output=True)
subprocess.run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--drill-origin", "plot", "--excellon-oval-format", "route", "-o", g + "/", pcb], check=True, capture_output=True)
z = os.path.join(out, name + "_gerber_JLCPCB.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(g + "/*")):
        if f.endswith((".gbrjob", "drl_map.gbr")): continue
        zf.write(f, os.path.basename(f))
# BOM + CPL for JLCPCB assembly: one pair per variant. SMD parts only are assembled by JLC,
# THT/HV parts (R1, R2, F1, J1-J3, J5) are hand soldered and listed in a separate full BOM.
ROT_FIX = [("SOT-23", 180), ("SOIC-", 270)]   # KiCad -> JLC model orientation
pcbobj = __import__("pcbnew").LoadBoard(pcb)
smd = {}
for fp in pcbobj.GetFootprints():
    if fp.GetAttributes() & __import__("pcbnew").FP_SMD:
        smd[fp.GetReference()] = fp
def parts(over):
    for c in M.COMPS:
        if c.get("pcb") is False or c["ref"].startswith("#") or c.get("nobom"): continue
        val, mpn, lcsc = c["value"], c.get("mpn", ""), c.get("lcsc", "")
        if c["ref"] in over:
            if over[c["ref"]] is None: continue
            o = over[c["ref"]]; val, mpn = o[0], o[1]; lcsc = o[2] if len(o) > 2 else lcsc
        if c.get("dnp"): continue
        yield c["ref"], val, c["fp"].split(":")[1], lcsc, mpn
def group(items):
    rows = {}
    for ref, val, fp, lcsc, mpn in items: rows.setdefault((val, fp, lcsc, mpn), []).append(ref)
    return sorted(rows.items(), key=lambda r: r[1][0])
for f in glob.glob(os.path.join(out, "*.csv")): os.remove(f)
tmp = os.path.join(out, "pos.csv")
subprocess.run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "--use-drill-file-origin", "-o", tmp, pcb], check=True, capture_output=True)
pos = list(csv.DictReader(open(tmp))); os.remove(tmp)
for vname, over in getattr(M, "VARIANTS", {"": {}}).items():
    sfx = "_" + vname if vname else ""
    items = list(parts(over))
    hand = set(getattr(M, "HAND_SMD", ()))
    tht_jlc = {c["ref"] for c in M.COMPS if c.get("jlc_tht")}   # THT parts JLC assembles too (e.g. the DC-DC module)
    asm = [it for it in items if (it[0] in smd and it[0] not in hand) or it[0] in tht_jlc]
    jsfx = "" if hand else sfx   # with hand-fitted variant parts the JLC files are the same for every variant
    with open(os.path.join(out, name + "_JLC_BOM" + jsfx + ".csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (val, fp, lcsc, mpn), refs in group(asm): w.writerow([val, ",".join(refs), fp, lcsc])
    with open(os.path.join(out, name + "_JLC_CPL" + jsfx + ".csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        refs = {it[0] for it in asm}
        for row in pos:
            if row["Ref"] not in refs: continue
            rot = float(row["Rot"])
            for k, d in ROT_FIX:
                if row["Ref"] in smd and smd[row["Ref"]].GetFPID().GetLibItemName().wx_str().startswith(k): rot += d
            rot %= 360
            w.writerow([row["Ref"], "%.3fmm" % float(row["PosX"]), "%.3fmm" % float(row["PosY"]), "Top" if row["Side"] == "top" else "Bottom", "%g" % rot])
    with open(os.path.join(out, name + "_BOM_completa" + sfx + ".csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "MPN", "Qty", "Montaggio"])
        for (val, fp, lcsc, mpn), refs in group(items):
            w.writerow([val, ",".join(refs), fp, lcsc, mpn, len(refs), ("a mano (SMD 0805, guadagno)" if refs[0] in hand else "JLC (SMD)") if refs[0] in smd else ("JLC (THT)" if refs[0] in tht_jlc else "a mano (THT)")])
print(sorted(os.listdir(out)))
