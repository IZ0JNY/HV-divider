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
subprocess.run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", "--drill-origin", "absolute", "--excellon-oval-format", "route", "-o", g + "/", pcb], check=True, capture_output=True)
z = os.path.join(out, name + "_gerber_JLCPCB.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(g + "/*")): zf.write(f, os.path.basename(f))
# BOM (JLCPCB format)
rows = {}
for c in M.COMPS:
    if c.get("pcb") is False or c["ref"].startswith("#") or c.get("nobom"): continue
    key = (c["value"], c["fp"].split(":")[1], c.get("lcsc", ""), c.get("mpn", ""), bool(c.get("dnp")))
    rows.setdefault(key, []).append(c["ref"])
with open(os.path.join(out, name + "_BOM.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "MPN", "Qty", "Note"])
    for (val, fp, lcsc, mpn, dnp), refs in sorted(rows.items(), key=lambda r: r[1][0]):
        w.writerow([val, ",".join(refs), fp, lcsc, mpn, len(refs), "NON MONTARE (alternativa)" if dnp else ""])
# CPL (SMD only)
tmp = os.path.join(out, "pos.csv")
subprocess.run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--smd-only", "--side", "both", "--use-drill-file-origin", "-o", tmp, pcb], check=True, capture_output=True)
with open(tmp) as f, open(os.path.join(out, name + "_CPL.csv"), "w", newline="") as fo:
    r = csv.DictReader(f); w = csv.writer(fo); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for row in r:
        w.writerow([row["Ref"], row["PosX"] + "mm", row["PosY"] + "mm", "Top" if row["Side"] == "top" else "Bottom", row["Rot"]])
os.remove(tmp)
print(os.listdir(out), os.listdir(g))
