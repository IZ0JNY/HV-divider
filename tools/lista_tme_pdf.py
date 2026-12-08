#!/usr/bin/env python3
"""Shopping list PDF (TME codes) for HV divider 2x10 kV + 1x30 kV. Usage: lista_pdf.py out.pdf"""
import sys
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", "/usr/share/fonts/truetype/freefont/FreeSansOblique.ttf"))
pdfmetrics.registerFont(TTFont("DVBI", "/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf"))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVBI")
NAVY = colors.HexColor("#1F2A44"); RED = colors.HexColor("#C0392B"); LIGHT = colors.HexColor("#EEF1F6")
sN = ParagraphStyle("n", fontName="DV", fontSize=8.5, leading=11)
sC = ParagraphStyle("c", parent=sN, fontSize=7.5, leading=9)
sH = ParagraphStyle("h", fontName="DVB", fontSize=8.5, leading=10, textColor=colors.white)
sT = ParagraphStyle("t", fontName="DVB", fontSize=17, leading=21, textColor=NAVY)
sS = ParagraphStyle("s", fontName="DVB", fontSize=11.5, leading=15, textColor=NAVY, spaceBefore=5, spaceAfter=2)
T = "https://www.tme.eu/it/details/"
M = "https://www.mouser.it/c/?q="
def L(u, txt): return f'<link href="{u}" color="blue"><u>{txt}</u></link>'
rows = [
 ("1", "Resistore HV 30 kV (R1): 1 GΩ 5 %, <b>50 kV</b>, 6 W, 130,6 × 8,8 mm (scheda rev3)", "Ohmite <b>MOX-5N-131007JE</b>", "–", "1", "<b>1</b>", "<b>Mouser 588-MOX-5N-131007JE</b><br/>~37 $ · 98 pz a stock (8/12)<br/>" + L(M+"MOX-5N-131007JE", "cerca su Mouser")),
 ("2", "DC-DC 12 V → 9 V 3 A (U2)", "TRACO TSR 3-2490N", "2", "1", "<b>3</b>", "TME <b>TSR3-2490N</b><br/>6,51 € netti · 8 pz a magazzino<br/>" + L(T+"tsr3-2490n/convertitori-dc-dc/traco-power/tsr-3-2490n/", "pagina TME")),
 ("3", "R6 30 kV (G = 3,26): 22,6 kΩ 0,1 % 0805", "Panasonic ERA-6AEB2262V (Mouser 667-ERA-6AEB2262V)", "–", "1", "<b>1</b>", "<b>Mouser, con l'Ohmite</b> <br/>" + L(M+"ERA-6AEB2262V", "cerca su Mouser")),
 ("4", "R7 30 kV (G = 3,26): 10 kΩ 0,1 % 0805", "TE CPF0805B10KE (Mouser 279-CPF0805B10KE)", "–", "1", "<b>1</b>", "<b>Mouser, con l'Ohmite</b><br/>" + L(M+"CPF0805B10KE", "cerca su Mouser")),
 ("5", "R6 10 kV (G = 1): 0 Ω 0805", "Vishay CRCW08050000Z0EA", "2", "–", "<b>2</b>", "TME <b>CRCW08050000Z0EA</b><br/>0,08 € netti · 30.000 pz a magazzino<br/>" + L(T+"crcw08050000z0ea/resistori-smd/vishay/", "pagina TME")),
 ("6", "Scaricatore a gas F1: 90 V, 2 elettrodi, reofori assiali", "Bourns 2027-09-BLF", "2", "1", "<b>3</b>", "TME <b>2027-09-BLF</b><br/>1,14 € netti · <font color='#C0392B'><b>0 a magazzino oggi</b></font><br/>" + L(T+"2027-09-blf/scaricatori-a-gas/bourns/", "pagina TME")),
 ("7", "Morsetti a vite 2 poli, passo 5,08 mm (J2, J3, J6)", "Phoenix Contact 1715721 (MKDS 1,5/2-5,08)", "6", "3", "<b>9</b>", "TME <b>MKDS1.5/2-5.08</b><br/>0,85 € netti · <font color='#C0392B'><b>0 a magazzino oggi</b></font><br/>" + L(T+"mkds1.5_2-5.08/morsettiere-per-pcb/phoenix-contact/", "pagina TME")),
 ("8", "R2 10 kV: 200 kΩ 2 W 5 % assiale, ossido metallico, 16 × 5,5 mm (entra nel footprint R2: passo 29 mm, foro 1,2 mm) (ne hai 1)", "TE <b>ROX2SJ200K</b>, Mouser <b>279-ROX2SJ200K</b> (~0,34 $, 7.339 pz a stock l'8/12)", "2", "–", "<b>1</b>", "Mouser (con l'Ohmite)"),
 ("9", "Torrette nylon M4 F-F 25 mm + viti nylon M4 × 8", "qualsiasi, PA66", "8 + 16", "5 + 10", "<b>13 + 26</b>", "AliExpress (costa meno)"),
 ("10", "Filo HV in silicone (20 kV per le 10 kV, 40 kV per la 30 kV)", "–", "~1 m", "~1 m", "<b>~2 m</b>", "AliExpress"),
 ("11", "Fascette piccole 2,5 mm", "–", "4", "2", "<b>6</b>", "qualsiasi"),
]
hdr = ["#", "Cosa", "Codice costruttore", "10 kV (×2)", "30 kV (×1)", "Totale", "Dove / codice TME"]
data = [[Paragraph(h, sH) for h in hdr]] + [[Paragraph(c, sC) for c in r] for r in rows]
W = [8*mm, 70*mm, 46*mm, 17*mm, 17*mm, 18*mm, 71*mm]
t = Table(data, colWidths=W, repeatRows=1)
st = [("BACKGROUND", (0,0), (-1,0), NAVY), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
      ("ALIGN", (3,1), (5,-1), "CENTER"), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#9AA3B5")),
      ("TOPPADDING", (0,0), (-1,-1), 2), ("BOTTOMPADDING", (0,0), (-1,-1), 2)]
for i in range(1, len(data)):
    if i % 2 == 0: st.append(("BACKGROUND", (0,i), (-1,i), LIGHT))
t.setStyle(TableStyle(st))
def deco(c, d):
    w, h = landscape(A4)
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, h-14*mm, w, 14*mm, fill=1, stroke=0)
    c.setFillColor(RED); c.rect(0, h-15.5*mm, w, 1.5*mm, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("DVB", 10)
    c.drawString(15*mm, h-9*mm, "HV Divider 10 kV / 30 kV · Lista della spesa (TME)")
    c.setFont("DV", 8.5); c.drawRightString(w-15*mm, h-9*mm, "Gruppo DC-Lab · Progetto e PCB: Ivan IZ0JNY")
    c.setFillColor(colors.grey); c.setFont("DV", 7.5)
    c.drawString(15*mm, 8*mm, "Revisioni: 10 kV rev8 · 30 kV rev3 · 08/12/2026")
    c.drawRightString(w-15*mm, 8*mm, f"Pagina {d.page}")
    c.restoreState()
doc = SimpleDocTemplate(sys.argv[1], pagesize=landscape(A4), leftMargin=15*mm, rightMargin=15*mm,
                        topMargin=22*mm, bottomMargin=15*mm, title="Lista spesa TME HV Divider 10 kV / 30 kV", author="Ivan IZ0JNY - DC-Lab")
story = [Paragraph("Lista della spesa con codici TME: partitori HV 10 kV (rev8) e 30 kV (rev3)", sT), Spacer(1, 3),
 Paragraph("Quantità per <b>2 schede da 10 kV + 1 scheda da 30 kV</b>. Gli SMD (U1, D1–D3, C1–C7, F2, R4, R5, R8) li monta JLC e non sono in lista. "
           "Codici, prezzi e giacenze TME letti dalle pagine TME l'08/12/2026 (prezzi netti per 1 pezzo, IVA esclusa): le giacenze cambiano, ricontrolla prima di ordinare. "
           "<b>Ordine Mouser piccolo:</b> MOX-5N-131007JE + ERA-6AEB2262V + CPF0805B10KE + ROX2SJ200K. Se TME non ha ancora GDT e morsetti, aggiungi a Mouser anche 2027-09-BLF ×3 e 1715721 ×9.", sN), Spacer(1, 6), t,
 Paragraph("Già in magazzino (non comprare)", sS),
 Paragraph("• 2× 200 MΩ 5 W 15 kV (R1 delle due 10 kV) &nbsp;&nbsp;• 1× 200 kΩ 2 W (R2 di una 10 kV) &nbsp;&nbsp;• 1× 100 kΩ 2 W (R2 della 30 kV)", sN),
 Paragraph("Note", sS),
 Paragraph("• R6 e R7 sono <b>0805</b>, non 1206.<br/>"
           "• 10 kV: R2 = 200 kΩ, R6 = 0 Ω, R7 non montata → 10 V a 10 kV.<br/>"
           "• 30 kV (R1 1 GΩ + R2 100 kΩ = 10001:1): R6 = 0 Ω e R7 non montata → 3,0 V a 30 kV; R6 = 22,6 kΩ e R7 = 10 kΩ (G = 3,26) → 9,78 V a 30 kV, 10 V = 30,7 kV.<br/>"
           "• Alimentatore 12–13 V, almeno 3 A, flottante (HV− non va a terra).", sN)]
doc.build(story, onFirstPage=deco, onLaterPages=deco)
