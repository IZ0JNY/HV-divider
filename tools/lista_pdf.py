#!/usr/bin/env python3
"""Shopping list PDF (Mouser codes) for HV divider 2x10 kV + 1x30 kV. Usage: lista_pdf.py out.pdf"""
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
sC = ParagraphStyle("c", parent=sN, fontSize=8, leading=10)
sH = ParagraphStyle("h", fontName="DVB", fontSize=8.5, leading=10, textColor=colors.white)
sT = ParagraphStyle("t", fontName="DVB", fontSize=17, leading=21, textColor=NAVY)
sS = ParagraphStyle("s", fontName="DVB", fontSize=11.5, leading=15, textColor=NAVY, spaceBefore=8, spaceAfter=3)
M = "https://www.mouser.it/c/?q="
def L(q, txt="cerca su Mouser"):
    return f'<link href="{M}{q}" color="blue"><u>{txt}</u></link>'
rows = [
 ("1", "Resistore HV 30 kV (R1): 1 GΩ 5 %, <b>50 kV</b>, 6 W, 130,6 × 8,8 mm (scheda rev3)", "Ohmite <b>MOX-5N-131007JE</b><br/>Mouser <b>588-MOX-5N-131007JE</b>", "–", "1", "<b>1</b>", L("MOX-5N-131007JE") + "<br/>~37 $ · 98 pz a stock (8/12)"),
 ("2", "DC-DC 12 V → 9 V 3 A (U2)", "TRACO <b>TSR 3-2490N</b>, Mouser <b>495-TSR3-2490N</b>", "2", "1", "<b>3</b>", L("TSR%203-2490N") + '<br/><link href="https://www.tme.eu/it/details/tsr3-2490n/convertitori-dc-dc/traco-power/tsr-3-2490n/" color="blue"><u>oppure TME</u></link>'),
 ("3", "R6 30 kV (G = 3,32): 23,2 kΩ 0,1 % 0805", "Panasonic <b>ERA-6AEB2322V</b>, Mouser <b>667-ERA-6AEB2322V</b>", "–", "1", "<b>1</b>", L("ERA-6AEB2322V")),
 ("4", "R7 30 kV (G = 3,32): 10 kΩ 0,1 % 0805", "TE <b>CPF0805B10KE</b>, Mouser <b>279-CPF0805B10KE</b>", "–", "1", "<b>1</b>", L("CPF0805B10KE")),
 ("5", "R6 10 kV (G = 1): 0 Ω 0805", "Vishay <b>CRCW08050000Z0EA</b><br/>(o ponticello di stagno)", "2", "–", "<b>2</b>", L("CRCW08050000Z0EA")),
 ("6", "Scaricatore a gas F1: 90 V, 2 elettrodi, assiale", "Bourns <b>2027-09-BLF</b>", "2", "1", "<b>3</b>", L("2027-09-BLF")),
 ("7", "Morsetti a vite 2 poli, passo 5,08 mm (J2, J3, J6)", "Phoenix Contact <b>1715721</b><br/>(MKDS 1,5/2-5,08)", "6", "3", "<b>9</b>", L("1715721")),
 ("8", "R2 10 kV: 200 kΩ 2 W 5 % assiale, ossido metallico, 16 × 5,5 mm (entra nel footprint R2: passo 29 mm, foro 1,2 mm) (ne hai 1)", "TE <b>ROX2SJ200K</b>, Mouser <b>279-ROX2SJ200K</b> (~0,34 $, 7.339 pz a stock l'8/12)", "2", "–", "<b>1</b>", L("ROX2SJ200K")),
 ("9", "Torrette nylon M4 F-F 25 mm + viti nylon M4 × 8", "qualsiasi, PA66", "8 + 16", "5 + 10", "<b>13 + 26</b>", "AliExpress (costa meno)"),
 ("10", "Filo HV in silicone (20 kV per le 10 kV, 40 kV per la 30 kV)", "–", "~1 m", "~1 m", "<b>~2 m</b>", "AliExpress"),
 ("11", "Fascette piccole 2,5 mm", "–", "4", "2", "<b>6</b>", "qualsiasi"),
]
hdr = ["#", "Cosa", "Codice costruttore", "10 kV (×2)", "30 kV (×1)", "Totale", "Dove"]
data = [[Paragraph(h, sH) for h in hdr]] + [[Paragraph(c, sC) for c in r] for r in rows]
W = [8*mm, 78*mm, 52*mm, 20*mm, 20*mm, 20*mm, 40*mm]
t = Table(data, colWidths=W, repeatRows=1)
st = [("BACKGROUND", (0,0), (-1,0), NAVY), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
      ("ALIGN", (3,1), (5,-1), "CENTER"), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#9AA3B5")),
      ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3)]
for i in range(1, len(data)):
    if i % 2 == 0: st.append(("BACKGROUND", (0,i), (-1,i), LIGHT))
t.setStyle(TableStyle(st))
def deco(c, d):
    w, h = landscape(A4)
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, h-14*mm, w, 14*mm, fill=1, stroke=0)
    c.setFillColor(RED); c.rect(0, h-15.5*mm, w, 1.5*mm, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("DVB", 10)
    c.drawString(15*mm, h-9*mm, "HV Divider 10 kV / 30 kV · Lista della spesa")
    c.setFont("DV", 8.5); c.drawRightString(w-15*mm, h-9*mm, "Gruppo DC-Lab · Progetto e PCB: Ivan IZ0JNY")
    c.setFillColor(colors.grey); c.setFont("DV", 7.5)
    c.drawString(15*mm, 8*mm, "Revisioni: 10 kV rev8 · 30 kV rev3 · 08/12/2026")
    c.drawRightString(w-15*mm, 8*mm, f"Pagina {d.page}")
    c.restoreState()
doc = SimpleDocTemplate(sys.argv[1], pagesize=landscape(A4), leftMargin=15*mm, rightMargin=15*mm,
                        topMargin=22*mm, bottomMargin=15*mm, title="Lista spesa HV Divider 10 kV / 30 kV", author="Ivan IZ0JNY - DC-Lab")
story = [Paragraph("Lista della spesa: partitori HV 10 kV (rev8) e 30 kV (rev3)", sT), Spacer(1, 3),
 Paragraph("Quantità per <b>2 schede da 10 kV + 1 scheda da 30 kV</b>. Gli SMD (U1, D1–D3, C1–C7, F2, R4, R5, R8) li monta JLC e non sono in lista. "
           "Il file <b>Mouser_BOM_HV_Divider.csv</b> si carica nel <b>BOM Tool di Mouser</b> (mouser.it → BOM Tool → carica file): legge codice Mouser e quantità (colonne «Mouser Part Number» e «Quantity»). In alternativa Mouser_BOM_HV_Divider.xlsx, oppure incolla Mouser_ordine_rapido.txt in «Ordine rapido». "
           "Il numero Mouser di solito è prefisso + codice (es. 588-MOX-5N-131007JE). Prezzi e disponibilità vanno controllati sul sito.", sN), Spacer(1, 6), t,
 Paragraph("Già in magazzino (non comprare)", sS),
 Paragraph("• 2× 200 MΩ 5 W 15 kV (R1 delle due 10 kV) &nbsp;&nbsp;• 1× 200 kΩ 2 W (R2 di una 10 kV) &nbsp;&nbsp;• 1× 100 kΩ 2 W (R2 della 30 kV)", sN),
 Paragraph("Note", sS),
 Paragraph("• R6 e R7 sono <b>0805</b>, non 1206.<br/>"
           "• 10 kV: R2 = 200 kΩ, R6 = 0 Ω, R7 non montata → 10 V a 10 kV.<br/>"
           "• 30 kV (R1 1 GΩ + R2 100 kΩ = 10001:1): R6 = 0 Ω e R7 non montata → 3,0 V a 30 kV; R6 = 23,2 kΩ e R7 = 10 kΩ (G = 3,32) → 10,0 V a 30 kV.<br/>"
           "• Alimentatore 12–13 V, almeno 3 A, flottante (HV− non va a terra).", sN)]
doc.build(story, onFirstPage=deco, onLaterPages=deco)
