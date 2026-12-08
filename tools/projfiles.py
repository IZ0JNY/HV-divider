import os, json
DRU = '''(version 1)
# Regole per alta tensione: distanza minima del rame HV (rete di J1 = HV+) da qualunque altro rame e dai fori di fissaggio
(rule "HV clearance"
  (condition "A.NetName == 'Net-(J1-Pin_1)' && B.NetName != 'Net-(J1-Pin_1)'")
  (constraint clearance (min 20mm)))
(rule "HV to mounting holes"
  (condition "A.NetName == 'Net-(J1-Pin_1)' && B.Reference == 'H*'")
  (constraint hole_clearance (min 6mm)))
'''
def write(out, name, dru=None):
    open(os.path.join(out, "fp-lib-table"), "w").write(
        '(fp_lib_table\n  (version 7)\n  (lib (name "HV_Divider")(type "KiCad")(uri "${KIPRJMOD}/../HV_Divider.pretty")(options "")(descr "Footprint HV per il partitore"))\n)\n')
    open(os.path.join(out, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "HV_Divider")(type "KiCad")(uri "${KIPRJMOD}/../HV_Divider.kicad_sym")(options "")(descr "Simboli custom (modulo DC-DC)"))\n)\n')
    pro = {"meta": {"filename": name + ".kicad_pro", "version": 1},
           "board": {"design_settings": {"rules": {"min_clearance": 0.2}}},
           "net_settings": {"classes": [{"name": "Default", "clearance": 0.2, "track_width": 0.3, "via_diameter": 0.8, "via_drill": 0.4}], "meta": {"version": 3}},
           "sheets": [["", ""]]}
    p = os.path.join(out, name + ".kicad_pro")
    if not os.path.exists(p):
        json.dump(pro, open(p, "w"), indent=2)
    open(os.path.join(out, name + ".kicad_dru"), "w").write(dru or DRU)
