# -*- coding: utf-8 -*-
"""Professional project report (Italian) for HV_Divider_30kV rev3g, DC-Lab style.
usage: python3 tools/report_pro.py <images_dir> <out.pdf>
images_dir must contain: sch_full.png, blkA..D.png, pcb.png and optionally jlc_*.png (order snapshots)."""
import sys, os, csv, glob
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether, NextPageTemplate, CondPageBreak, Flowable)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.graphics import renderPDF

IMG, OUT = sys.argv[1], sys.argv[2]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVI", "/usr/share/fonts/truetype/freefont/FreeSansOblique.ttf"))
pdfmetrics.registerFont(TTFont("DVBI", "/usr/share/fonts/truetype/freefont/FreeSansBoldOblique.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVBI")

NAVY = colors.HexColor("#1f3a5f"); RED = colors.HexColor("#c8102e"); ROW = colors.HexColor("#eef2f7")
GRID = colors.HexColor("#b8c2cf"); GREY = colors.HexColor("#555555"); ORANGE = colors.HexColor("#e8a33d")
CREAM = colors.HexColor("#fff6e5"); BLUEBG = colors.HexColor("#eaf1fb"); BLUE = colors.HexColor("#2f6db5")
GREEN = colors.HexColor("#1a7f37")

TITLE = "HV DIVIDER 10 kV · rev. 8"
SUB = "Partitore HV con buffer 0–10 V e uscita 9 V 3 A"
FOOT = "Progetto e PCB Ivan IZ0JNY · Gruppo DC-Lab · Documento rev. 1.0 · 07/12/2026"

body = ParagraphStyle("body", fontName="DV", fontSize=9, leading=12.6, alignment=TA_JUSTIFY, spaceAfter=5)
bodyL = ParagraphStyle("bodyL", parent=body, alignment=TA_LEFT)
bul = ParagraphStyle("bul", parent=body, leftIndent=11, bulletIndent=2, spaceAfter=2.5)
h1 = ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, textColor=NAVY, spaceBefore=6, spaceAfter=7, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName="DVB", fontSize=11, leading=14, textColor=NAVY, spaceBefore=8, spaceAfter=5, keepWithNext=1)
cap = ParagraphStyle("cap", fontName="DVI", fontSize=7.6, leading=10, textColor=GREY, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8)
tc = ParagraphStyle("tc", fontName="DV", fontSize=7.7, leading=9.6)
th = ParagraphStyle("th", fontName="DVB", fontSize=7.7, leading=9.6, textColor=colors.white)
small = ParagraphStyle("small", fontName="DV", fontSize=7.5, leading=9.5, textColor=GREY)

class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            txt = f.getPlainText()
            lvl = 0 if f.style.name == "h1" else 1
            key = "h%d" % id(f)
            self.canv.bookmarkPage(key); self.canv.addOutlineEntry(txt, key, lvl, closed=True)
            self.notify("TOCEntry", (lvl, txt, self.page, key))

def on_page(c, d):
    W, H = A4
    c.saveState()
    c.setFont("DVB", 7.5); c.setFillColor(NAVY); c.drawString(18 * mm, H - 11 * mm, TITLE)
    c.setFont("DV", 7.5); c.setFillColor(GREY); c.drawRightString(W - 18 * mm, H - 11 * mm, SUB)
    c.setStrokeColor(NAVY); c.setLineWidth(0.6); c.line(18 * mm, H - 13 * mm, W - 18 * mm, H - 13 * mm)
    c.line(18 * mm, 13 * mm, W - 18 * mm, 13 * mm)
    c.setFont("DV", 7); c.setFillColor(GREY); c.drawString(18 * mm, 9 * mm, FOOT)
    c.drawRightString(W - 18 * mm, 9 * mm, "Pag. %d" % d.page)
    c.restoreState()

def on_cover(c, d):
    W, H = A4
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, H - 95 * mm, W, 95 * mm, stroke=0, fill=1)
    c.setFillColor(RED); c.rect(0, H - 98 * mm, W, 3 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("DV", 9.5); c.drawString(20 * mm, H - 27 * mm, "DOCUMENTAZIONE TECNICA · DC-LAB")
    c.setFont("DVB", 21); c.drawString(20 * mm, H - 44 * mm, "Partitore resistivo per alta tensione")
    c.drawString(20 * mm, H - 54 * mm, "10 kV con buffer 0–10 V e uscita 9 V 3 A")
    c.setFont("DV", 10.5); c.drawString(20 * mm, H - 66 * mm, "Scheda HV_Divider_10kV — revisione 8 (KiCad 7, produzione JLCPCB)")
    c.setFont("DV", 8.8); c.drawString(20 * mm, H - 77 * mm, "Descrizione, scelte progettuali, isolamento, montaggio, collaudo, taratura, manuale d'uso e distinta materiali")
    c.restoreState()

def T(rows, widths, head=True, zebra=True, font=None):
    data = []
    for i, r in enumerate(rows):
        st = th if (head and i == 0) else tc
        data.append([c if isinstance(c, Flowable) else Paragraph(str(c), st) for c in r])
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if head else 0)
    s = [("GRID", (0, 0), (-1, -1), 0.4, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
         ("LEFTPADDING", (0, 0), (-1, -1), 3.5), ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
         ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6)]
    if head: s.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    if zebra:
        for i in range(1 if head else 0, len(rows)):
            if (i % 2 == 0) == head: s.append(("BACKGROUND", (0, i), (-1, i), ROW))
    t.setStyle(TableStyle(s)); return t

def box(title, text, kind="warn"):
    bg, br = (CREAM, ORANGE) if kind == "warn" else (BLUEBG, BLUE)
    p = [Paragraph("<b>%s</b>" % title, ParagraphStyle("bt", parent=bodyL, spaceAfter=1.5))]
    for t_ in (text if isinstance(text, list) else [text]):
        p.append(Paragraph(t_, ParagraphStyle("bx", parent=body, spaceAfter=2)))
    t = Table([[p]], colWidths=[174 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 0.9, br),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return KeepTogether([Spacer(1, 3), t, Spacer(1, 6)])

def P(t): return Paragraph(t, body)
def B(items): return [Paragraph(i, bul, bulletText="•") for i in items]
def img(name, width_mm, caption=None, maxh_mm=None):
    path = os.path.join(IMG, name)
    from PIL import Image as PI
    w, h = PI.open(path).size
    W = width_mm * mm; Hh = W * h / w
    if maxh_mm and Hh > maxh_mm * mm: Hh = maxh_mm * mm; W = Hh * w / h
    out = [Image(path, W, Hh)]
    if caption: out.append(Paragraph(caption, cap))
    return KeepTogether(out)

def placeholder(title, note, h_mm=70):
    d = Drawing(174 * mm, h_mm * mm)
    d.add(Rect(0, 0, 174 * mm, h_mm * mm, strokeColor=GRID, fillColor=colors.HexColor("#f6f8fb"), strokeWidth=1, strokeDashArray=[4, 3]))
    d.add(String(87 * mm, h_mm * mm / 2 + 4, title, fontName="DVB", fontSize=10, fillColor=NAVY, textAnchor="middle"))
    d.add(String(87 * mm, h_mm * mm / 2 - 10, note, fontName="DVI", fontSize=8, fillColor=GREY, textAnchor="middle"))
    return d


# =====================================================================================================
# 30 kV content
# =====================================================================================================
import math
TITLE = "HV DIVIDER 30 kV · rev. 3g"
SUB = "Partitore HV 10001 : 1 con buffer 0–10 V e uscita 9 V 3 A"
FOOT = "Progetto e PCB Ivan IZ0JNY · Gruppo DC-Lab · Documento rev. 1.0 · 08/12/2026"

def on_cover(c, d):
    W, H = A4
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, H - 95 * mm, W, 95 * mm, stroke=0, fill=1)
    c.setFillColor(RED); c.rect(0, H - 98 * mm, W, 3 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("DV", 9.5); c.drawString(20 * mm, H - 27 * mm, "DOCUMENTAZIONE TECNICA · DC-LAB")
    c.setFont("DVB", 21); c.drawString(20 * mm, H - 44 * mm, "Partitore resistivo per alta tensione")
    c.drawString(20 * mm, H - 54 * mm, "30 kV con buffer 0–10 V e uscita 9 V 3 A")
    c.setFont("DV", 10.5); c.drawString(20 * mm, H - 66 * mm, "Scheda HV_Divider_30kV — revisione 3g (KiCad 7, produzione JLCPCB)")
    c.setFont("DV", 8.8); c.drawString(20 * mm, H - 77 * mm, "Calcoli di alta tensione, scelta dei componenti, isolamento, interfaccia nanoHam 1.1, montaggio, collaudo e acquisti")
    c.restoreState()

def it(x, nd=2):
    """Italian number format."""
    s = ("%." + str(nd) + "f") % x
    a, _, b = s.partition(".")
    neg = a.startswith("-"); a = a.lstrip("-")
    g = ""
    while len(a) > 3: g = "." + a[-3:] + g; a = a[:-3]
    s = ("-" if neg else "") + a + g + ("," + b if b else "")
    return s

# ---------------- design numbers (all report figures come from here) ----------------
VHV = 30e3; R1 = 1e9; R2 = 100e3; R4 = 10e3; C1 = 10e-9
R1_V = 50e3; R1_P = 6.0; R1_L = 130.6; R1_TOL = 5
RATIO = (R1 + R2) / R2
I = VHV / (R1 + R2)
VDIV = VHV / RATIO
P1 = I ** 2 * R1; P2 = I ** 2 * R2; V1 = I * R1
R6 = 23.2e3; R7 = 10e3; G = 1 + R6 / R7
VOUT = VDIV * G
K = RATIO / G                       # volt HV per volt di uscita
VFS = 10.0 * K                      # HV che dà 10 V
VSAT = 11.0; VMAX = VSAT * K
TAU = (R2 * R1 / (R1 + R2) + R4) * C1; FC = 1 / (2 * math.pi * TAU)
LSB = 0.3125e-3; ADC_ERR = 2e-3
IPC_B2 = lambda v: 2.5 + 0.005 * (v - 500)      # mm, IPC-2221B tab. 6-1, B2, > 500 V
IPC_A5 = lambda v: 0.8 + 0.00305 * (v - 500)
D_REQ = IPC_B2(VHV)
# distanze misurate sul file .kicad_pcb rev3g (bordo rame - bordo rame), script di controllo in tools/
D_R1 = 141.8; D_ZONE = 148.2; D_12V = 150.1; D_J5 = 154.5; D_J2 = 156.5; D_H1 = 10.6; D_TH = 96.7
V_EQ = lambda d: (d - 2.5) / 0.005 + 500

S = []
# ------------------------------------------------------------------ cover
S.append(NextPageTemplate("normal")); S.append(Spacer(1, 88 * mm))
cred = Table([[Paragraph("<b>Progetto, schema e PCB</b><br/>Ivan <b>IZ0JNY</b>", bodyL),
               Paragraph("<b>Gruppo</b><br/>DC-Lab", bodyL),
               Paragraph("<b>Produzione</b><br/>JLCPCB (PCB + montaggio SMD)", bodyL)]], colWidths=[62 * mm, 50 * mm, 62 * mm])
cred.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.0, NAVY), ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
                          ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f4f6f9")), ("TOPPADDING", (0, 0), (-1, -1), 5),
                          ("LEFTPADDING", (0, 0), (-1, -1), 7)]))
S += [cred, Spacer(1, 4 * mm)]
S.append(T([["Documento", "Dati"],
            ["Progetto di riferimento", "KiCad 7 «HV_Divider_30kV», rev. 3g — repository IZ0JNY/HV-divider, branch claude/project-thread-9350za"],
            ["Revisione del documento", "1.0 — 08/12/2026"],
            ["Stato del progetto", "Schema e PCB verificati: DRC senza errori, netlist dello schema identica al PCB. File d'ordine JLCPCB rev. 3g; componenti a mano ordinati da Mouser. <b>Valori calcolati, non ancora provati al banco.</b>"],
            ["Sistema", "Lettura isolata dell'alimentatore da 30 kV tramite nanoHam 1.1 (ADC DFRobot DFR1184), fibra ottica e GigaDisplay"],
            ["Lingua", "Italiano"]], [45, 129]))
S.append(Spacer(1, 4 * mm))
def kpi(v, l): return [Paragraph("<b>%s</b>" % v, ParagraphStyle("k", fontName="DVB", fontSize=10.5, leading=13, textColor=NAVY)), Paragraph(l, small)]
k = Table([[kpi("30 kV", "ingresso max HV+"), kpi("10001 : 1", "partitore R1/R2"), kpi("10 V", "a 30 kV, G = 3,32"),
            kpi("30 µA", "corrente a 30 kV"), kpi("0,9 W", "su R1 (15 % di 6 W)")]], colWidths=[34.8 * mm] * 5)
k.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.0, NAVY), ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
                       ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
S += [k, Spacer(1, 3 * mm)]
_cov = "cover_3d.png" if os.path.exists(os.path.join(IMG, "cover_3d.png")) else "pcb.png"
from PIL import Image as _PI
_w, _h = _PI.open(os.path.join(IMG, _cov)).size
_W = 92 * mm; _ci = Image(os.path.join(IMG, _cov), _W, _W * _h / _w)
_ct = Table([[_ci]], colWidths=[174 * mm]); _ct.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
S += [_ct, Paragraph("La scheda HV_Divider_30kV rev. 3g (222 × 130 mm)", cap)]
S.append(P("<b>In sintesi.</b> Questa scheda misura la tensione di un alimentatore da 30 kV con un partitore a due soli resistori: un unico "
           "resistore HV <b>Ohmite MOX-5N da 1 GΩ, 50 kV, 6 W</b> e un 100 kΩ 2 W (rapporto 10001 : 1). Il buffer OPA197 con guadagno 3,32 "
           "porta 30 kV a 10 V, il fondo scala dell'ADC DFRobot DFR1184 montato sulla <b>nanoHam 1.1</b>. La nanoHam è alimentata dall'uscita "
           "9 V della scheda stessa e manda le misure in <b>fibra ottica</b> al GigaDisplay: l'alta tensione si legge e si controlla da una "
           "postazione diversa, galvanicamente isolata."))
S.append(NextPageTemplate("normal")); S.append(PageBreak())
# ------------------------------------------------------------------ TOC
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle("t0", fontName="DV", fontSize=9.5, leading=15, leftIndent=4),
                   ParagraphStyle("t1", fontName="DV", fontSize=8.3, leading=12, leftIndent=18, textColor=GREY)]
toc.dotsMinLevel = 0
S += [Paragraph("Indice", ParagraphStyle("ix", parent=h1, spaceAfter=10)), toc, PageBreak()]

# ------------------------------------------------------------------ 1 specs
S.append(Paragraph("1 · Specifiche tecniche", h1))
S.append(P("La scheda si collega ai morsetti di uscita di un alimentatore da 30 kV (HV+ e ritorno HV−) e fornisce una tensione 0–10 V "
           "proporzionale, riferita al ritorno HV, all'ADC DFR1184 della nanoHam 1.1. È interamente analogica: nessun firmware a bordo. "
           "La parte di controllo (buffer, protezioni, alimentazione 12 V e convertitore 9 V) è la stessa, componente per componente, della "
           "scheda da 10 kV rev. 8: cambiano il ramo HV del partitore, il guadagno, le dimensioni della scheda e le distanze di isolamento."))
S.append(T([["Parametro", "Valore", "Note"],
            ["Ingresso HV", "0…30 kV DC tra J1 (HV+) e J5 (HV−)", "Piazzole a saldare Ø 8 mm con foro 1,8 mm e fori per fascetta. HV− = massa GND della scheda."],
            ["Partitore", "R1 1 GΩ 6 W 50 kV + R2 100 kΩ 2 W", "Rapporto (R1+R2)/R2 = 10001 : 1. 30 kV → %s V sul nodo DIV." % it(VDIV, 3)],
            ["Corrente nel partitore", "%s µA a 30 kV" % it(I * 1e6, 1), "Carico trascurabile per l'alimentatore (0,9 W)."],
            ["Potenza su R1 / R2", "%s W / %s mW" % (it(P1, 2), it(P2 * 1e3, 2)), "R1 al 15 % della potenza e al 60 % della tensione nominale."],
            ["Uscita (J2)", "0–10 V, riferita a GND", "G = 3,32: 10 V = %s kV. G = 1: 3,0 V = 30 kV. Serie 100 Ω (R5)." % it(VFS / 1e3, 2)],
            ["Scelta della scala", "R6 / R7 0805 saldate a mano", "G = 3,32: R6 = 23,2 kΩ, R7 = 10 kΩ (0,1 %). G = 1: R6 = 0 Ω, R7 non montata."],
            ["Saturazione uscita", "≈ 11 V", "Con G = 3,32 si legge fino a circa %s kV." % it(VMAX / 1e3, 1)],
            ["Banda passante", "≈ %s Hz (τ ≈ %s ms)" % (it(FC, 0), it(TAU * 1e3, 1)), "Filtro (R2 + R4) · C1 = 110 kΩ · 10 nF."],
            ["Precisione prima della taratura", "± 6–10 %", "Dominata dalle tolleranze di R1 (5 %) e R2. Si annulla con la taratura (cap. 11)."],
            ["Risoluzione con DFR1184", "≈ %s V di HV per LSB" % it(LSB * K, 2), "0,3125 mV × %s (fattore complessivo V<sub>HV</sub>/V<sub>OUT</sub>)." % it(K, 0)],
            ["Alimentazione (J3)", "12 V DC (12–13 V), Mean Well dedicato", "Flottante, separato da quello del GigaDisplay. Fusibile F2 4 A, D2 contro l'inversione."],
            ["Uscita 9 V (J6)", "9 V ±2 %, 3 A max", "TRACO TSR 3-2490N, non isolato (0 V = GND). Alimenta la nanoHam 1.1."],
            ["Isolamento HV", "≥ 150 mm verso tutta l'elettronica", "IPC-2221B tab. 6-1, colonna B2 (scheda non verniciata), dettagli al cap. 6."],
            ["Circuito stampato", "222 × 130 mm, 2 strati, FR-4 1,6 mm, 1 oz", "5 fori Ø 4,3 mm per torrette isolanti; fessura di 204 mm sotto la fila HV e fessura di 128,5 mm sotto R1."],
            ["Tecnologia", "SMD (JLC) + THT a mano", "JLC monta solo gli SMD (PCBA Economic). A mano: R1, R2, U2, GDT, R6/R7, morsetti."]], [37, 52, 85]))
S.append(Paragraph("1.1 · Protezioni implementate", h2))
S.append(T([["Protezione", "Soglia / condizione", "Come agisce", "Componenti"],
            ["Sovratensione sul nodo DIV", "≈ 90 V", "Se R1 cede o scarica in superficie, il GDT innesca e chiude il nodo DIV verso GND. La corrente la limita l'alimentatore HV.", "F1"],
            ["Ingresso dell'operazionale", "> 12,3 V o < −0,3 V", "R4 limita la corrente; i diodi BAV199 (perdita di pA) scaricano verso +12 V e GND.", "R4, D1"],
            ["Disturbi e transitori veloci", "—", "C1 C0G filtra il nodo protetto (τ ≈ 1,1 ms).", "C1"],
            ["Corto sull'uscita J2", "uscita a GND", "R5 100 Ω limita la corrente; l'OPA197 è protetto internamente.", "R5, U1"],
            ["Inversione di polarità 12 V", "+ e − scambiati", "D2 SS54 in serie non conduce: la scheda resta spenta.", "D2"],
            ["Sovracorrente / corto 12 V", "> 4 A (ritardato)", "Il fusibile F2 si apre.", "F2"],
            ["Corto o sovraccarico su J6", "> 3 A", "U2 limita la corrente e riparte da solo quando il corto è rimosso.", "U2"]],
           [34, 28, 90, 22]))
S.append(box("Attenzione", ["Tutti i valori di questo documento sono <b>calcolati</b> dallo schema, dai datasheet e dal file del PCB. La scheda non è ancora stata provata.",
                            "<b>Alta tensione: pericolo di morte.</b> A 30 kV l'arco salta diversi centimetri in aria. Lavorare sempre ad alimentatore spento e scaricato, e collegare HV− a J5 prima di dare tensione."]))

# ------------------------------------------------------------------ 2 system / nanoHam
def system_diagram():
    W, H = 174 * mm, 78 * mm
    d = Drawing(W, H)
    def bx(x, y, w, h, t1, t2, col=NAVY, fill=colors.HexColor("#e9eef5"), t3=None):
        d.add(Rect(x * mm, y * mm, w * mm, h * mm, rx=2 * mm, ry=2 * mm, strokeColor=col, fillColor=fill, strokeWidth=1.1))
        d.add(String((x + w / 2) * mm, (y + h / 2 + 2.2) * mm, t1, fontName="DVB", fontSize=7.4, fillColor=col, textAnchor="middle"))
        d.add(String((x + w / 2) * mm, (y + h / 2 - 2.0) * mm, t2, fontName="DV", fontSize=6.0, fillColor=GREY, textAnchor="middle"))
        if t3: d.add(String((x + w / 2) * mm, (y + h / 2 - 5.6) * mm, t3, fontName="DV", fontSize=6.0, fillColor=GREY, textAnchor="middle"))
    def ar(x0, y0, x1, y1, col=colors.black, lab=None, lx=0, ly=1.2, dash=None):
        d.add(Line(x0 * mm, y0 * mm, x1 * mm, y1 * mm, strokeColor=col, strokeWidth=1.0, strokeDashArray=dash))
        a = math.atan2(y1 - y0, x1 - x0); L = 2.0; Wd = 1.0
        p = [x1, y1, x1 - L * math.cos(a) + Wd * math.sin(a), y1 - L * math.sin(a) - Wd * math.cos(a),
             x1 - L * math.cos(a) - Wd * math.sin(a), y1 - L * math.sin(a) + Wd * math.cos(a)]
        d.add(Polygon([v * mm for v in p], fillColor=col, strokeColor=col))
        if lab: d.add(String(((x0 + x1) / 2 + lx) * mm, ((y0 + y1) / 2 + ly) * mm, lab, fontName="DV", fontSize=5.8, fillColor=col, textAnchor="middle"))
    # isolated HV side area
    d.add(Rect(0, 0, 112 * mm, 76 * mm, strokeColor=RED, fillColor=None, strokeWidth=0.7, strokeDashArray=[3, 2]))
    d.add(String(2 * mm, 72 * mm, "POSTAZIONE HV (riferita a HV−, flottante)", fontName="DVB", fontSize=6.4, fillColor=RED))
    d.add(Rect(124 * mm, 0, 50 * mm, 76 * mm, strokeColor=BLUE, fillColor=None, strokeWidth=0.7, strokeDashArray=[3, 2]))
    d.add(String(126 * mm, 72 * mm, "POSTAZIONE OPERATORE", fontName="DVB", fontSize=6.4, fillColor=BLUE))
    bx(3, 50, 32, 16, "Alimentatore HV", "0…30 kV", RED, colors.HexColor("#fdecee"))
    bx(46, 50, 40, 16, "HV_Divider_30kV", "10001 : 1, G = 3,32", NAVY, t3="0–10 V su J2, 9 V su J6")
    ar(35, 61, 46, 61, RED, "HV+"); ar(46, 55, 35, 55, colors.black, "HV−", 0, -2.8)
    bx(3, 22, 32, 16, "Mean Well 12 V", "dedicato, flottante", NAVY, colors.HexColor("#f2f2f2"))
    ar(35, 30, 56, 50, colors.black, "12 V → J3", -6, 1)
    bx(46, 4, 62, 20, "nanoHam 1.1", "Arduino Nano ESP32", BLUE, colors.HexColor("#eaf1fb"), "DFR1184 (I²C) + TEL0153 fibra")
    ar(76, 50, 76, 24, colors.black, "J2: 0–10 V", 8, 4)
    ar(66, 50, 66, 24, GREEN, "J6: 9 V", -6, -4)
    bx(128, 30, 42, 16, "GigaDisplay", "Arduino GIGA R1 + Display", BLUE, colors.HexColor("#eaf1fb"))
    bx(128, 6, 42, 16, "Alimentatore", "proprio (diverso dal Mean Well HV)", NAVY, colors.HexColor("#f2f2f2"))
    ar(149, 22, 149, 30, colors.black)
    ar(108, 14, 128, 38, ORANGE)
    d.add(String(118 * mm, 8 * mm, "fibra ottica OS2", fontName="DV", fontSize=5.8, fillColor=ORANGE, textAnchor="middle"))
    d.add(String(118 * mm, 47 * mm, "isolamento", fontName="DVI", fontSize=6, fillColor=ORANGE, textAnchor="middle"))
    d.add(String(118 * mm, 44 * mm, "galvanico", fontName="DVI", fontSize=6, fillColor=ORANGE, textAnchor="middle"))
    return d

S.append(PageBreak())
S.append(Paragraph("2 · Il sistema: lettura isolata con nanoHam 1.1 e GigaDisplay", h1))
S.append(P("La scheda non lavora da sola: è il primo anello di una catena che permette di <b>leggere e controllare l'alta tensione da una "
           "postazione diversa, separata dalla fibra ottica</b>. La stessa catena vale per le schede da 10 kV e per quella da 30 kV."))
S.append(system_diagram())
S.append(Paragraph("Figura 2.1 — La catena di misura. In rosso la postazione HV, flottante e riferita al ritorno HV−; in blu la postazione dell'operatore.", cap))
S += B(["<b>HV_Divider_30kV</b> riduce 0–30 kV a 0–10 V (uscita J2) e, dalla sua 12 V, genera i 9 V (J6) per la nanoHam.",
        "<b>nanoHam 1.1</b> [12] è la scheda di monitoraggio di IZ0JNY (Arduino Nano ESP32, alimentazione 9 V). Monta l'ADC <b>DFRobot DFR1184</b> [3] "
        "(ADS1115, due ingressi 0–10 V, risoluzione 0,3125 mV, errore ± 2 mV, collegato in I²C a indirizzo 0x48 o 0x49) e lo alimenta a 3,3 V. "
        "Alimenta anche il modulo fibra DFRobot TEL0153. L'uscita J2 della scheda va a un ingresso AIN del DFR1184; GND di J2 alla massa del segnale.",
        "<b>Fibra ottica</b> (TEL0153, monomodale OS2 9/125, seriale 115200 baud): porta le letture al <b>GigaDisplay</b> (Arduino GIGA R1 con GIGA Display Shield) "
        "o a un PC con nanoHam Console. La fibra non conduce: l'operatore non è mai collegato al potenziale del ritorno HV.",
        "<b>Alimentazioni separate</b>: il lato HV (scheda + nanoHam) è alimentato da un <b>Mean Well 12 V dedicato</b>, diverso da quello del GigaDisplay. "
        "Non c'è nessun conduttore in comune tra le due postazioni: l'isolamento galvanico è completo."])
S.append(Paragraph("2.1 · Conti della catena di misura", h2))
S.append(T([["Grandezza", "Formula", "Valore (G = 3,32)"],
            ["Fattore complessivo k", "k = (R1 + R2) / R2 / G = 10001 / 3,32", "%s V di HV per 1 V in uscita" % it(K, 1)],
            ["HV a fondo scala", "10 V · k", "%s kV" % it(VFS / 1e3, 2)],
            ["Uscita a 30 kV", "30 kV / k", "%s V" % it(VOUT, 3)],
            ["Risoluzione in HV", "0,3125 mV · k", "≈ %s V (≈ %s ppm del fondo scala)" % (it(LSB * K, 2), it(LSB * K / VFS * 1e6, 0))],
            ["Errore dell'ADC in HV", "± 2 mV · k", "≈ ± %s V" % it(ADC_ERR * K, 0)],
            ["Massimo leggibile", "≈ 11 V · k (saturazione del buffer)", "≈ %s kV" % it(VMAX / 1e3, 1)]], [42, 70, 62]))
S.append(P("Nel firmware della nanoHam (o del GigaDisplay) la tensione si ricava con V<sub>HV</sub> = k · V<sub>ADC</sub>, dove k è quello <b>misurato</b> "
           "in taratura (cap. 11), non quello teorico: così si annullano le tolleranze di R1, R2, R6 e R7. Le due uscite della nanoHam (relè optoisolati) "
           "possono essere usate per allarmi o per intervenire sull'alimentatore in base alla tensione letta."))
S.append(box("Massa comune sul lato HV", ["La nanoHam prende i 9 V da J6, il cui 0 V è GND della scheda, cioè il ritorno HV−. Anche il DFR1184 è quindi riferito a HV−: "
                                          "la misura è single-ended, senza anelli di massa. Tutto ciò che sta sul lato HV (scheda, nanoHam, Mean Well) va trattato come "
                                          "potenzialmente sotto tensione in caso di guasto e non va collegato a terra né alla postazione operatore se non tramite la fibra."], "note"))

# ------------------------------------------------------------------ 3 schematic
S.append(PageBreak())
S.append(Paragraph("3 · Schema elettrico", h1))
S.append(P("Lo schema è disegnato in KiCad 7 con tutte le connessioni come fili (nessuna etichetta di rete). A sinistra la parte HV (J1, R1, R2, J5), "
           "al centro la protezione e il buffer, in basso l'alimentazione 12 V, a destra il convertitore 9 V."))
S.append(img("sch_full.png", 174, "Figura 3.1 — Schema elettrico completo HV_Divider_30kV rev. 3 (foglio unico A4)."))

# ------------------------------------------------------------------ 4 HV calculations
S.append(PageBreak())
S.append(Paragraph("4 · Calcoli di alta tensione", h1))
S.append(P("Tutti i conti sono fatti alla tensione massima di progetto, <b>V<sub>HV</sub> = 30 kV</b>. Le formule sono quelle del partitore resistivo; i "
           "valori sono arrotondati alla cifra significativa utile."))
S.append(Paragraph("4.1 · Rapporto di partizione", h2))
S.append(T([["Grandezza", "Formula", "Calcolo", "Risultato"],
            ["Rapporto", "n = (R1 + R2) / R2", "(1 GΩ + 100 kΩ) / 100 kΩ", "<b>10001 : 1</b>"],
            ["Tensione sul nodo DIV", "V<sub>DIV</sub> = V<sub>HV</sub> / n", "30 000 V / 10001", "%s V" % it(VDIV, 4)],
            ["Corrente nel partitore", "I = V<sub>HV</sub> / (R1 + R2)", "30 000 V / 1,0001 GΩ", "%s µA" % it(I * 1e6, 2)],
            ["Tensione su R1", "V<sub>R1</sub> = I · R1", "29,997 µA · 1 GΩ", "%s V" % it(V1, 0)],
            ["Impedenza vista dal nodo", "R1 ∥ R2", "1 GΩ ∥ 100 kΩ", "≈ 99,99 kΩ"]], [38, 44, 52, 40]))
S.append(P("La scelta di R2 = 100 kΩ (dal magazzino, stesso footprint della 10 kV) mette il nodo DIV a 3 V a fondo scala: abbastanza alto "
           "rispetto all'offset dell'OPA197 (decine di µV) e abbastanza basso da restare lontano dai 12 V del clamp. Il nodo ha un'impedenza di "
           "100 kΩ: la corrente di polarizzazione dell'OPA197 (≈ 5 pA) produce 0,5 µV di errore, e la perdita del BAV199 (pA) è altrettanto trascurabile."))
S.append(Paragraph("4.2 · Potenza, tensione e derating di R1", h2))
S.append(T([["Grandezza", "Formula", "Valore a 30 kV", "Nominale MOX-5N", "Utilizzo"],
            ["Potenza", "P = I² · R1 = V² / R1", "%s W" % it(P1, 3), "6 W (a 70 °C)", "<b>%s %%</b>" % it(P1 / R1_P * 100, 0)],
            ["Tensione", "V<sub>R1</sub>", "%s kV" % it(V1 / 1e3, 2), "50 kV", "<b>%s %%</b>" % it(V1 / R1_V * 100, 0)],
            ["Gradiente sul corpo", "V<sub>R1</sub> / L", "%s kV/mm" % it(V1 / 1e3 / R1_L, 2), "50 kV / 130,6 mm = 0,38 kV/mm", "%s %%" % it(V1 / R1_V * 100, 0)],
            ["Potenza su R2", "I² · R2", "%s mW" % it(P2 * 1e3, 3), "2 W", "≈ 0"],
            ["R2 in caso di guasto (90 V)", "90² / 100 kΩ", "81 mW", "2 W", "4 %"]], [34, 36, 30, 46, 28]))
S += B(["<b>Potenza:</b> 0,9 W su un corpo da 6 W significa un riscaldamento modesto. Meno calore vuol dire meno deriva termica del valore di R1 "
        "e quindi del rapporto: il partitore lavora quasi a temperatura ambiente.",
        "<b>Tensione:</b> nei resistori HV il limite vero è la tensione, non la potenza. La regola prudente è non superare circa i due terzi della "
        "tensione nominale in servizio continuo; a 30 kV R1 è al 60 %. Anche alla massima tensione leggibile (≈ 33 kV) resta al 66 %.",
        "<b>Coefficiente di tensione:</b> i resistori a film spesso cambiano leggermente valore con la tensione applicata (VCR, dato di datasheet). "
        "Con R1 al 60 % l'effetto è piccolo, e la taratura su più punti (cap. 11.4) lo rende visibile e correggibile.",
        "<b>Correnti superficiali:</b> una scheda sporca o umida mette in parallelo a R1 una resistenza di dispersione. Già 1 TΩ in parallelo a 1 GΩ "
        "abbassa il rapporto dello 0,1 %: per questo sotto R1 c'è una fessura e la scheda va lavata dal flussante e tenuta pulita."])
S.append(Paragraph("4.3 · Guadagno del buffer e scala dell'uscita", h2))
S.append(P("L'OPA197 è montato non invertente: G = 1 + R6 / R7. Per avere 10 V a 30 kV servirebbe G = 10 / %s = %s. Con valori E96 0,1 %% la "
           "coppia più vicina è <b>R6 = 23,2 kΩ e R7 = 10 kΩ</b>, cioè G = 3,32 (−0,4 %%): 30 kV danno %s V e 10 V corrispondono a %s kV." %
           (it(VDIV, 4), it(10 / VDIV, 3), it(VOUT, 2), it(VFS / 1e3, 2))))
S.append(T([["Guadagno", "R6 (Rf)", "R7 (Rg)", "Uscita a 30 kV", "Fondo scala 10 V", "Massimo leggibile"],
            ["G = 3,32 (consigliato)", "23,2 kΩ 0,1 % Panasonic ERA-6AEB2322V", "10 kΩ 0,1 % TE CPF0805B10KE", "%s V" % it(VOUT, 2), "%s kV" % it(VFS / 1e3, 2), "≈ %s kV" % it(VMAX / 1e3, 1)],
            ["G = 1", "0 Ω", "non montata", "%s V" % it(VDIV, 2), "—", "≈ 110 kV (limite R1: 30 kV)"]], [28, 40, 34, 22, 24, 26]))
# Vout vs HV plot
from reportlab.graphics.charts.lineplots import LinePlot
def vplot():
    d = Drawing(174 * mm, 62 * mm)
    lp = LinePlot(); lp.x = 16 * mm; lp.y = 10 * mm; lp.width = 150 * mm; lp.height = 46 * mm
    xs = [i * 0.5 for i in range(0, 71)]
    def sat(v): return min(v, VSAT)
    lp.data = [[(x, sat(x * 1e3 / RATIO * G)) for x in xs], [(x, sat(x * 1e3 / RATIO)) for x in xs]]
    lp.lines[0].strokeColor = NAVY; lp.lines[0].strokeWidth = 1.6
    lp.lines[1].strokeColor = ORANGE; lp.lines[1].strokeWidth = 1.2
    lp.xValueAxis.valueMin = 0; lp.xValueAxis.valueMax = 35; lp.xValueAxis.valueSteps = [0, 5, 10, 15, 20, 25, 30, 35]
    lp.yValueAxis.valueMin = 0; lp.yValueAxis.valueMax = 12; lp.yValueAxis.valueSteps = [0, 2, 4, 6, 8, 10, 12]
    for ax in (lp.xValueAxis, lp.yValueAxis):
        ax.labels.fontName = "DV"; ax.labels.fontSize = 6.5; ax.strokeColor = GREY
    lp.yValueAxis.visibleGrid = 1; lp.yValueAxis.gridStrokeColor = colors.HexColor("#dde3ea"); lp.yValueAxis.gridStrokeWidth = 0.4
    d.add(lp)
    d.add(String(91 * mm, 1.5 * mm, "V HV [kV]", fontName="DV", fontSize=7, fillColor=GREY, textAnchor="middle"))
    d.add(String(3 * mm, 57 * mm, "V OUT [V]", fontName="DV", fontSize=7, fillColor=GREY))
    d.add(Line(16 * mm + 150 * mm * 30 / 35, 10 * mm, 16 * mm + 150 * mm * 30 / 35, 56 * mm, strokeColor=RED, strokeWidth=0.6, strokeDashArray=[2, 2]))
    d.add(String(16 * mm + 150 * mm * 30 / 35 - 1 * mm, 52 * mm, "30 kV", fontName="DVB", fontSize=6.5, fillColor=RED, textAnchor="end"))
    d.add(String(30 * mm, 50 * mm, "G = 3,32 (satura a ≈ 11 V)", fontName="DVB", fontSize=6.8, fillColor=NAVY))
    d.add(String(100 * mm, 15 * mm, "G = 1", fontName="DVB", fontSize=6.8, fillColor=ORANGE))
    return d
S.append(vplot())
S.append(Paragraph("Figura 4.1 — Tensione d'uscita J2 in funzione dell'alta tensione, per i due guadagni.", cap))
S.append(Paragraph("4.4 · Filtro, banda e tolleranze", h2))
S += B(["<b>Filtro:</b> τ = (R1 ∥ R2 + R4) · C1 = (100 kΩ + 10 kΩ) · 10 nF = %s ms, frequenza di taglio f = 1 / (2π τ) ≈ %s Hz. Basta per seguire "
        "le variazioni dell'alimentatore e taglia i disturbi veloci; la nanoHam campiona comunque con un proprio filtro." % (it(TAU * 1e3, 1), it(FC, 0)),
        "<b>Capacità parassita di R1:</b> un resistore lungo ha una capacità tra i terminali dell'ordine di 0,1–0,3 pF. Con C1 = 10 nF sul nodo il "
        "partitore capacitivo per i transitori vale circa 1 : 30 000–100 000, quindi più del rapporto resistivo: i fronti veloci dell'HV arrivano sul nodo "
        "<b>attenuati</b>, non amplificati.",
        "<b>Tolleranze prima della taratura:</b> R1 ± 5 %, R2 vetro di magazzino (tipicamente ± 5 %), R6 e R7 ± 0,1 %. L'errore di scala atteso è "
        "fino a ± 6–10 %, che la taratura annulla. Dopo la taratura restano la stabilità di R1 (temperatura, tensione, tempo) e l'errore dell'ADC.",
        "<b>Offset:</b> l'OPA197 ha un offset massimo di qualche decina di µV: moltiplicato per k, pochi volt di HV a 0 kV. Si legge e si sottrae "
        "con la misura a zero."])
S.append(Paragraph("4.5 · Cosa succede in caso di guasto", h2))
S.append(T([["Guasto", "Effetto sul nodo DIV", "Chi protegge", "Esito"],
            ["R1 in corto o scarica superficiale su R1", "salirebbe verso 30 kV", "F1 GDT 90 V innesca (in µs), poi l'arco del GDT tiene il nodo a poche decine di volt", "La corrente la limita l'alimentatore HV; U1 protetto da R4 + D1"],
            ["Transitorio sul nodo prima che il GDT inneschi", "fino a ≈ 90 V per pochi µs", "R4 limita a (90 − 12,3) V / 10 kΩ ≈ 7,8 mA in D1", "BAV199 regge 215 mA impulsivi"],
            ["R2 interrotto", "nodo a ≈ 90 V (GDT)", "GDT + R4 + D1", "uscita in saturazione (≈ 11 V): guasto evidente"],
            ["Ritorno HV− staccato", "tutta la massa della scheda sale verso l'HV", "nessuna protezione elettrica possibile", "<b>fascette e saldatura obbligatorie</b> sul filo HV− (cap. 6.4)"],
            ["HV oltre 33 kV", "> 3,3 V", "—", "uscita ferma a ≈ 11 V; R1 oltre il 66 % della nominale"]], [38, 36, 56, 44]))

# ------------------------------------------------------------------ 5 R1 choice
S.append(PageBreak())
S.append(Paragraph("5 · Scelta del resistore HV: alternative valutate", h1))
S.append(P("Il ramo alto è il componente critico: deve reggere 30 kV con margine, dissipare poco e stare su una scheda di dimensioni ragionevoli. "
           "Sono state valutate cinque soluzioni prima di arrivare all'Ohmite MOX-5N. Per ognuna i conti sono fatti a 30 kV."))
S.append(T([["Soluzione", "Conti a 30 kV", "Esito"],
            ["Resistori di magazzino da 10 W (1 MΩ, 2 MΩ, 5 MΩ, 150–500 kΩ) come ramo alto",
             "Anche tutti in serie fanno circa 10 MΩ: I = 3 mA, P = 90 W. Con il solo 5 MΩ: I = 6 mA, P = 180 W.",
             "<font color='#c0392b'><b>Scartata</b></font>: valori troppo bassi, la potenza è impossibile da dissipare."],
            ["5 × 200 MΩ 2 W in serie (1 GΩ) + 300 kΩ 10 W, dal magazzino",
             "6 kV su ogni resistore (0,18 W ciascuno). Corpo 18 mm: 0,33 kV/mm. Le tabelle dei produttori cinesi danno 1,5–3 kV per questo corpo.",
             "<font color='#c0392b'><b>Scartata</b></font>: ogni resistore sarebbe dal 200 al 400 % della sua tensione nominale."],
            ["2 × 500 MΩ 10 W (RI80) in serie + 300 kΩ 10 W (rev. 1)",
             "15 kV e 0,45 W per resistore, rapporto 3334 : 1 (9,0 V a 30 kV). Tensione nominale non documentata (stimata ≈ 30 kV dalla lunghezza).",
             "<font color='#b36b00'><b>Superata</b></font>: due pezzi da comprare, scheda 300 × 130 mm, dati incerti. Il progettista ha chiesto un solo resistore."],
            ["Un solo 1 GΩ 10 W «30 kV» cinese",
             "30 kV su un componente da 30 kV nominali.",
             "<font color='#c0392b'><b>Scartata</b></font>: al 100 % della tensione nominale, nessun margine."],
            ["Ohmite MOX-4N-131007FE: 1 GΩ 1 %, 40 kV, 5 W, 105 × 8,8 mm (rev. 2)",
             "75 % della tensione, 18 % della potenza. Scheda 222 × 130 mm.",
             "<font color='#b36b00'><b>Non disponibile</b></font>: esaurito da Mouser, consegna prevista a febbraio 2027."],
            ["<b>Ohmite MOX-5N-131007JE: 1 GΩ 5 %, 50 kV, 6 W, 130,6 × 8,8 mm</b> (rev. 3)",
             "<b>60 % della tensione, 15 % della potenza, 0,23 kV/mm.</b> Stesso diametro della MOX-4N: cambia solo il passo (145 mm).",
             "<font color='#1a7f37'><b>Scelta</b></font>: margine ampio, un solo componente con datasheet completo, disponibile da Mouser (588-MOX-5N-131007JE)."]],
           [48, 72, 54]))
S.append(P("Si era valutata anche una variante da 20 kV (2 × 200 MΩ 5 W + 200 kΩ 10 W) con i resistori di magazzino, poi non scelta perché l'alimentatore "
           "va letto fino a 30 kV. La tolleranza del 5 % del MOX-5N (codice J) contro l'1 % del MOX-4N (codice F) non conta: il fattore k si misura comunque in taratura."))
S.append(box("Perché un solo resistore", ["Con più resistori in serie la tensione non si divide mai in parti perfettamente uguali: dispersioni superficiali e capacità "
                                          "parassite caricano di più i primi elementi verso l'HV, che possono trovarsi ben oltre la loro quota. Un solo resistore "
                                          "progettato per 50 kV ha la ripartizione del campo già controllata dal costruttore, meno saldature HV (meno punte, meno corona) "
                                          "e un'unica fessura sotto il corpo."], "note"))

# ------------------------------------------------------------------ 6 insulation
S.append(PageBreak())
S.append(Paragraph("6 · Isolamento: creepage, clearance, fessure e fori", h1))
S.append(Paragraph("6.1 · Distanza richiesta (IPC-2221B)", h2))
S.append(P("IPC-2221B, tabella 6-1, dà la distanza minima tra conduttori in funzione della tensione. Oltre 500 V la tabella cresce linearmente:"))
S.append(T([["Colonna", "Condizione", "Formula (V > 500 V)", "A 30 kV"],
            ["<b>B2</b>", "<b>conduttori esterni, senza vernice, fino a 3050 m</b>", "2,5 mm + 0,005 mm/V · (V − 500)", "<b>%s mm</b>" % it(IPC_B2(VHV), 1)],
            ["A5", "conduttori esterni con vernice protettiva", "0,8 mm + 0,00305 mm/V · (V − 500)", "%s mm" % it(IPC_A5(VHV), 1)],
            ["(10 kV, per confronto)", "scheda rev. 8, colonna B2", "2,5 + 0,005 · 9500", "50 mm"]], [32, 62, 50, 30]))
S.append(P("Come per la 10 kV, il progettista ha scelto di <b>non verniciare</b>: tutte le distanze verso l'elettronica sono dimensionate per la colonna "
           "B2, cioè <b>150 mm</b>. Da qui la scheda lunga 222 mm, con l'HV+ in alto a sinistra e tutta l'elettronica in basso a destra."))
S.append(Paragraph("6.2 · Distanze misurate sul PCB", h2))
S.append(P("Le distanze sono misurate sul file del PCB rev. 3g da bordo rame a bordo rame (rete HV+: piazzola J1, pista e piazzola 1 di R1). "
           "«In aria» è la linea retta; «sulla superficie» è il percorso più corto sul laminato, che deve girare attorno alla fessura."))
S.append(T([["Percorso", "In aria", "Sulla superficie", "Equivalente B2", "Esito"],
            ["HV+ ↔ GND (rame del convertitore 9 V)", "%s mm" % it(D_ZONE, 1), "≈ 170 mm (attorno alla fessura)", "%s kV" % it(V_EQ(D_ZONE) / 1e3, 1), "OK: superficie ≥ 150 mm"],
            ["HV+ ↔ pista +12 V", "%s mm" % it(D_12V, 1), "≈ 170 mm", "%s kV" % it(V_EQ(D_12V) / 1e3, 1), "OK"],
            ["HV+ ↔ HV− (J5)", "%s mm" % it(D_J5, 1), "≈ 172 mm", "%s kV" % it(V_EQ(D_J5) / 1e3, 1), "OK"],
            ["HV+ ↔ uscita J2 (segnale verso la nanoHam)", "%s mm" % it(D_J2, 1), "≥ 175 mm", "%s kV" % it(V_EQ(D_J2) / 1e3, 1), "OK"],
            ["HV+ ↔ nodo DIV (piazzola 2 di R1)", "%s mm" % it(D_R1, 1), "≈ 142 mm (fessura sotto R1)", "%s kV" % it(V_EQ(D_R1) / 1e3, 1), "OK: in parallelo a R1 (vedi sotto)"],
            ["HV+ ↔ foro H1 (torretta di nylon)", "%s mm" % it(D_H1, 1), "+ altezza della torretta", "—", "foro senza rame, nylon ≥ 25 mm"],
            ["HV+ ↔ fori fascetta del filo HV− più vicini", "%s mm" % it(D_TH, 1), "—", "—", "fori senza rame; il filo HV− è isolato 40 kV"]], [52, 18, 42, 22, 40]))
S += B(["<b>Verso l'elettronica e il ritorno HV−</b> il percorso superficiale supera i 150 mm in tutti i casi. In linea d'aria la distanza minima è "
        "%s mm verso l'angolo del rame del convertitore: a 30 kV è un campo medio di 0,2 kV/mm, circa 15 volte sotto la rigidità dell'aria (≈ 3 kV/mm)." % it(D_ZONE, 1),
        "<b>Tra i due capi di R1</b> ci sono %s mm: 30 kV su questa distanza equivalgono a %s kV della colonna B2. Qui però la distanza è in parallelo "
        "al resistore stesso, il cui corpo (130,6 mm) è certificato da Ohmite per 50 kV: il percorso sul PCB è più lungo del corpo ed è interrotto dalla fessura. "
        "Il punto debole non è la scheda." % (it(D_R1, 1), it(V_EQ(D_R1) / 1e3, 1)),
        "<b>Regole DRC nel progetto</b> (<i>.kicad_dru</i>): rete HV+ a ≥ 20 mm da qualunque altro rame e ≥ 6 mm dai fori di fissaggio. Le distanze reali "
        "sono molto più grandi di questo minimo di sicurezza del controllo automatico."])
S.append(Paragraph("6.3 · Fessure e zone senza rame", h2))
S += B(["<b>Fessura principale</b> larga 2 mm e lunga 204 mm (da x = 3 a x = 209 mm), subito sotto la fila HV: separa J1, R1, R2 e F1 dal resto della "
        "scheda. Il nodo DIV e la GND di R2/F1 passano dal ponte a destra, dove la tensione è di pochi volt.",
        "<b>Fessura sotto R1</b> (128,5 × 2 mm, nel footprint): toglie il percorso superficiale sotto il corpo del resistore, dove si depositano polvere e flussante.",
        "<b>Nessun rame</b> nella zona HV e nell'area centrale (scritta «NO COPPER: HV ISOLATION ZONE»): i piani GND esistono solo nel riquadro dell'elettronica "
        "e del convertitore, in basso a destra.",
        "<b>Piazzole HV grandi e rotonde</b> (Ø 8 mm per il filo, Ø 4 mm per R1) e pista HV da 2,5 mm: bordi arrotondati, campo più basso, meno effetto corona.",
        "<b>Avviso</b> «HIGH-VOLTAGE 30 kV» grande, con triangolo e fulmine (stile ISO 7010 W012), tra HV+ e HV−; firma «Designer: Ivan IZ0JNY» e ivan@iz0jny.it."])
S.append(Paragraph("6.4 · Fori per le fascette del cavo di ritorno HV−", h2))
S.append(P("Il filo di ritorno HV− è saldato su J5 (in basso, a 154 mm da HV+) e deve uscire dalla scheda a sinistra, parallelo al filo HV+, a circa "
           "100 mm di distanza. Per tenerlo fermo lungo tutto il bordo inferiore ci sono <b>6 coppie di fori Ø 2,6 mm</b> (TH1–TH6, senza rame), una ogni "
           "<b>20 mm</b> da x = 125 a x = 25 mm, a 12 mm dal bordo, con interasse 7 mm tra i due fori della coppia, più la coppia propria di J5. Una "
           "linea tratteggiata in serigrafia indica il percorso del filo («HV− WIRE (TIE-WRAPS), EXIT LEFT PARALLEL TO HV+»)."))
S.append(box("Perché il filo HV− va fissato bene", ["Il ritorno HV− è la massa di tutta la scheda e della nanoHam. Se il filo si staccasse mentre l'alimentatore è acceso, "
                                                    "la massa resterebbe collegata all'HV solo attraverso il partitore e potrebbe salire a tensioni pericolose: buffer, "
                                                    "convertitore, nanoHam e moduli collegati sarebbero a rischio. Saldatura liscia su J5 e fascette in tutte le coppie di fori."]))

# ------------------------------------------------------------------ 7 blocks
S.append(PageBreak())
S.append(Paragraph("7 · Descrizione dei blocchi", h1))
S.append(Paragraph("7.1 · Blocco A — Ingresso HV e partitore", h2))
S.append(img("blkA.png", 110, "Blocco A: J1, R1, R2, J5 e F1."))
S.append(P("L'alta tensione entra da <b>J1</b>, attraversa <b>R1</b> (1 GΩ) verso il nodo DIV; <b>R2</b> (100 kΩ) chiude verso il ritorno <b>J5</b>. "
           "R1 si monta con passo 145 mm (corpo 130,6 mm): i reofori si piegano senza stressare le terminazioni. R2 occupa lo stesso posto e footprint "
           "della scheda da 10 kV (passo 29 mm)."))
S.append(Paragraph("7.2 · Blocco B — Protezione del nodo e buffer", h2))
S.append(img("blkB.png", 140, "Blocco B: R4, D1, C1, U1, R5, R6, R7, JP1, J2."))
S += B(["<b>F1 GDT 90 V</b> (Bourns 2027-09-BLF, 2 elettrodi): se R1 cede, il nodo DIV non supera circa 90 V.",
        "<b>R4 10 kΩ + D1 BAV199</b>: limitano l'ingresso dell'operazionale tra −0,3 V e +12,3 V con perdite di pochi pA.",
        "<b>C1 10 nF C0G</b>: filtro con τ ≈ 1,1 ms.",
        "<b>U1 OPA197</b>: rail-to-rail, Ib ≈ 5 pA, alimentato a ≈ 11,5 V. Non invertente con G = 1 + R6/R7.",
        "<b>R5 100 Ω</b> disaccoppia l'uscita dal cavo verso la nanoHam. <b>JP1</b> (aperto) esclude il buffer se U1 non è montato."])
S.append(box("R6 va SEMPRE montata", "Per G = 3,32 R6 = 23,2 kΩ e R7 = 10 kΩ; per G = 1 R6 = 0 Ω e R7 vuota. Se R6 resta vuota l'uscita va in saturazione (≈ 11 V fissi). "
             "Promemoria in serigrafia: «R6 ALWAYS FITTED, 0Ω G=1, 23.2kΩ G=3.32»."))
S.append(Paragraph("7.3 · Blocco C — Ingresso 12 V e segnalazione", h2))
S.append(img("blkC.png", 120, "Blocco C: J3, F2, D2, C2, C3, R8, D3."))
S.append(P("I 12 V del <b>Mean Well dedicato</b> entrano da J3 (pin 1 GND, pin 2 +12 V), passano per il fusibile F2 (4 A ritardato) e per il diodo "
           "Schottky D2 SS54 contro l'inversione. C2 e C3 filtrano l'alimentazione di U1; R8 e il LED rosso D3 segnalano i 12 V."))
S.append(Paragraph("7.4 · Blocco D — Convertitore 9 V per la nanoHam", h2))
S.append(img("blkD.png", 130, "Blocco D: U2, C4, C5, C6, C7, J6."))
S.append(P("<b>U2 TRACO TSR 3-2490N</b> [4]: regolatore switching SIP-3 non isolato, 11–36 V in ingresso, 9 V ±2 % fino a 3 A, rendimento 93 %, protetto "
           "da corto circuito. Alimenta la <b>nanoHam 1.1</b> (che vuole 9 V) e, attraverso di essa, il DFR1184 e il modulo fibra TEL0153: il loro consumo è una "
           "piccola frazione dei 3 A disponibili. Il TSR vuole almeno 11 V: dopo D2 ne arrivano circa 11,5, quindi il Mean Well va regolato a <b>12–13 V</b>."))
S.append(Paragraph("7.5 · Connettori", h2))
S.append(T([["Rif.", "Tipo", "Pin", "Funzione"],
            ["J1", "Piazzola HV Ø 8 mm, foro 1,8 mm + fori fascetta", "1", "HV+ dall'alimentatore (max 30 kV)"],
            ["J5", "Piazzola HV Ø 8 mm, foro 1,8 mm + fori fascetta", "1", "HV− (ritorno) = GND della scheda"],
            ["J2", "Morsetto a vite 5,08 mm, 2 poli", "1 OUT · 2 GND", "Uscita 0–10 V verso AIN del DFR1184 sulla nanoHam"],
            ["J3", "Morsetto a vite 5,08 mm, 2 poli", "1 GND · 2 +12 V", "12 V dal Mean Well dedicato"],
            ["J6", "Morsetto a vite 5,08 mm, 2 poli", "1 +9 V · 2 GND", "Alimentazione 9 V della nanoHam 1.1"]], [12, 60, 28, 74]))

# ------------------------------------------------------------------ 8 PCB
S.append(PageBreak())
S.append(Paragraph("8 · Circuito stampato", h1))
S.append(P("Scheda 222 × 130 mm a 2 strati. In alto la fila HV: J1, R1 lungo quasi tutta la scheda, poi R2 e F1 a destra; sotto, la fessura principale. "
           "Al centro l'area senza rame con le tabelle di serigrafia e l'avviso HV. In basso a destra l'elettronica (stesso blocco della 10 kV rev. 8, "
           "spostato di 92 mm) con i morsetti J3, J2 e J6 sul bordo destro. In basso J5 e la fila di fori per le fascette."))
S.append(img("pcb.png", 174, "Figura 8.1 — PCB rev. 3g: rame top (rosso), bottom (blu), serigrafia, contorno; in grigio scuro i fori per fascetta."))
S.append(Paragraph("Serigrafia", h2))
S += B(["Tabella «HV DIVIDER (10001 : 1)» con R1 (1GΩ 6W 50kV, Ohmite MOX-5N) e R2 (100kΩ 2W); tabella «OUTPUT RATIO SET BY R6/R7» con G = 1 e G = 3,32.",
        "Riquadro «THIS BOARD: R6 = ___ R7 = ___ G = ___ / RATIO 1 : ___ 10 V = ___ kV» da compilare a pennarello.",
        "Polarità dei morsetti, «3 A MIN» accanto ai 12 V, «J6: 9 V 3 A OUT», «DC-DC 12 V -> 9 V 3 A (TRACO TSR 3-2490N)».",
        "Sul lato bottom: «IZ0JNY HV_Divider_30kV rev3»."])
S.append(Paragraph("8.1 · Ordine JLCPCB", h2))
jl = sorted(glob.glob(os.path.join(IMG, "jlc_*.png")))
for i, f in enumerate(jl, 2):
    S.append(img(os.path.basename(f), 160, "Figura 8.%d — Ordine JLCPCB, rendering della rev. 3g." % i, maxh_mm=88))
S.append(T([["Voce", "Scelta"],
            ["PCB", "2 strati, FR-4, 1,6 mm, 222 × 130 mm, rame 1 oz, HASL senza piombo. Fessure nel contorno (Edge.Cuts) e come fori NPTH ovali: JLCPCB le fresa."],
            ["PCBA", "<b>Economic</b>, solo SMD, lato top: 13 righe di distinta, identiche alla scheda da 10 kV rev. 8 (cambia solo il file CPL)."],
            ["File", "HV_Divider_30kV_rev3g_gerber_JLCPCB.zip, HV_Divider_30kV_rev3g_JLC_BOM.csv, HV_Divider_30kV_rev3g_JLC_CPL.csv"],
            ["Da controllare nell'anteprima", "Pin 1 di U1, verso di D1, D2 e del LED D3, polarità di C4–C6; fessure presenti nel rendering."]], [40, 134]))
jrows = [["Designator", "Valore", "Package", "LCSC"]]
for r in csv.DictReader(open(os.path.join(ROOT, "HV_Divider_30kV", "fab", "HV_Divider_30kV_JLC_BOM.csv"))):
    jrows.append([r["Designator"].replace(",", ", "), r["Comment"], r["Footprint"].replace("_", " "), r["LCSC Part #"]])
S.append(Paragraph("Distinta di montaggio JLC (per scheda)", h2))
S.append(T(jrows, [30, 40, 70, 34]))

# ------------------------------------------------------------------ 9 history
S.append(PageBreak())
S.append(Paragraph("9 · Come ci siamo arrivati: revisioni", h1))
S.append(P("La scheda da 30 kV è nata l'8 dicembre 2026 riusando l'elettronica della 10 kV rev. 8. Le revisioni sono state guidate dalla scelta del resistore "
           "HV, dalla disponibilità dei componenti e dalla meccanica del cavo di ritorno."))
S.append(T([["Rev.", "Modifica principale", "Motivo"],
            ["1", "2 × 500 MΩ 10 W in serie + 300 kΩ 10 W, 3334 : 1; scheda 300 × 130 mm", "Primo progetto con resistori da comprare"],
            ["2", "Un solo R1 Ohmite MOX-4N 1 GΩ 40 kV 5 W; R2 = 100 kΩ di magazzino (10001 : 1); G = 3,32; scheda 222 × 130 mm", "«Mettiamone uno»: scheda più corta, un solo componente HV"],
            ["3", "R1 = Ohmite MOX-5N-131007JE 1 GΩ 50 kV 6 W, footprint con passo 145 mm", "MOX-4N esaurito da Mouser fino a febbraio 2027"],
            ["3b", "R6 22,6 kΩ (G = 3,26)", "23,2 kΩ 0,1 % non trovato inizialmente su Mouser"],
            ["3c", "R6 = Panasonic ERA-6AEB2322V 23,2 kΩ, R7 = TE CPF0805B10KE 10 kΩ: G = 3,32, 10 V a 30 kV", "Codici disponibili da Mouser"],
            ["3d", "Serigrafia «Designer: Ivan IZ0JNY»; 4 coppie di fori per fascetta del filo HV−", "Firma; fissaggio del ritorno"],
            ["3e", "Indirizzo ivan@iz0jny.it in serigrafia", "Contatto"],
            ["3f", "12 coppie di fori fascetta (passo 10 mm) e linea guida tratteggiata", "Fissare il filo HV− per tutta la lunghezza"],
            ["3g", "6 coppie di fori fascetta (passo 20 mm)", "Metà dei fori bastano"]], [12, 104, 58]))
S.append(P("Rame, distinta JLC e file CPL sono identici dalla rev. 3 alla 3g: sono cambiati solo serigrafia, fori non metallizzati e valori di R6/R7 saldati a mano."))

# ------------------------------------------------------------------ 10 assembly
S.append(Paragraph("10 · Montaggio", h1))
S.append(T([["Montati da JLCPCB", "Da saldare a mano"],
            ["U1 OPA197, D1 BAV199, D2 SS54, D3 LED, F2 fusibile, R4, R5, R8, C1–C7 (solo SMD, PCBA Economic)",
             "<b>R1 Ohmite MOX-5N</b>, R2 100 kΩ 2 W, F1 GDT, <b>R6/R7</b> (guadagno), U2 TRACO TSR 3-2490N, morsetti J2, J3, J6, fili HV su J1/J5"]], [87, 87]))
S += B(["Saldare R6 = 23,2 kΩ e R7 = 10 kΩ (0805). Segnare i valori nel riquadro di serigrafia.",
        "Montare U2, il GDT F1 e i morsetti J2, J3, J6 con l'ingresso dei fili verso il bordo destro.",
        "Fare le prove della fase 1 e 2 (cap. 11) <b>prima</b> di montare R1.",
        "Montare R1 sollevato di 2–3 mm, centrato sulla fessura, reofori piegati dolcemente. Maneggiarlo per i reofori: il grasso delle dita sul corpo riduce l'isolamento.",
        "Saldature HV (R1, J1, J5) lisce e arrotondate, <b>senza punte</b>: a 30 kV una punta di stagno fa corona.",
        "Saldare i fili HV in silicone da 40 kV su J1 e J5 e fissarli con le fascette (J5: tutte le coppie TH1–TH6).",
        "Lavare bene il flussante con alcool isopropilico e asciugare. Nessuna vernice.",
        "Fissare la scheda su 5 torrette di nylon da 25 mm con viti di nylon."])

# ------------------------------------------------------------------ 11 test
S.append(PageBreak())
S.append(Paragraph("11 · Collaudo e taratura", h1))
S.append(Paragraph("11.1 · Fase 1 — Solo 12 V, senza R1", h2))
S.append(T([["#", "Prova", "Atteso"],
            ["1.1", "12 V su J3 da alimentatore con limite di corrente (100 mA), J6 senza carico", "LED acceso, ≈ 10–20 mA"],
            ["1.2", "Tensione su U1 pin 7", "≈ 11,5 V"],
            ["1.3", "Tensione su J6 a vuoto", "9,0 V ± 2 %"],
            ["1.4", "Collegare la nanoHam a J6 e J2", "nanoHam accesa, lettura vicina a 0 V"]], [12, 104, 58]))
S.append(Paragraph("11.2 · Fase 2 — Buffer con tensione iniettata", h2))
S.append(P("Senza R1, iniettare 0–3 V sul nodo DIV (piazzola di R2) e misurare J2: l'uscita deve valere 3,32 volte l'ingresso (1 V → 3,32 V; 3 V → 9,96 V) "
           "fino a circa 11 V. Verificare la stessa lettura sulla nanoHam / GigaDisplay."))
S.append(Paragraph("11.3 · Fase 3 — Isolamento e prima accensione HV", h2))
S += B(["Con R1 montato e la scheda pulita, misurare se possibile J1–GND con un megaohmmetro a 5 kV: circa 1 GΩ (cioè R1).",
        "Collegare prima HV− a J5, poi HV+ a J1. Salire per gradi (1, 5, 10, 20, 30 kV): niente rumori di scarica, odore di ozono o riscaldamento.",
        "A 1 kV in ingresso l'uscita vale circa 0,33 V; a 10 kV circa 3,32 V."])
S.append(Paragraph("11.4 · Fase 4 — Taratura", h2))
S.append(P("Con una sonda HV di riferimento si misurano più punti e si calcola k = V<sub>HV</sub> / V<sub>OUT</sub>. Il valore teorico è %s; la tolleranza "
           "attesa prima della taratura è ± 6–10 %%. Se k cambia tra 5 e 30 kV oltre lo 0,1–0,2 %% (effetto del coefficiente di tensione di R1), si può "
           "inserire nel firmware della nanoHam una correzione a due coefficienti (V<sub>HV</sub> = k·V + c·V²)." % it(K, 1)))
S.append(T([["Grandezza", "Atteso", "Misurato"],
            ["V su J6 a vuoto", "9,0 V", ""], ["V<sub>OUT</sub> a 0 kV (offset)", "≈ 0 V", ""], ["V<sub>OUT</sub> a 5 kV", "%s V" % it(5e3 / K, 3), ""],
            ["V<sub>OUT</sub> a 10 kV", "%s V" % it(10e3 / K, 3), ""], ["V<sub>OUT</sub> a 20 kV", "%s V" % it(20e3 / K, 3), ""], ["V<sub>OUT</sub> a 30 kV", "%s V" % it(30e3 / K, 3), ""],
            ["Fattore k misurato", it(K, 1), ""]], [70, 52, 52]))

# ------------------------------------------------------------------ 12 user manual
S.append(Paragraph("12 · Manuale d'uso e avvertenze", h1))
S += B(["<b>J5</b> (HV−) si collega per primo, <b>J1</b> (HV+) per ultimo, ad alimentatore spento e scarico.",
        "<b>J3</b>: Mean Well 12–13 V dedicato al lato HV, flottante. Non usare lo stesso alimentatore del GigaDisplay.",
        "<b>J2 e J6</b> vanno solo alla nanoHam 1.1. Verso la postazione operatore passa solo la fibra ottica.",
        "Non collegare GND/HV− a terra o a strumenti riferiti a terra mentre l'HV è attiva.",
        "Non superare 30 kV in servizio continuo (oltre ≈ 33 kV l'uscita satura e R1 supera i due terzi della nominale).",
        "Tenere la scheda pulita e asciutta: non è verniciata.",
        "Se l'uscita resta fissa a circa 11 V, controllare R6 e R2 (cap. 4.5 e 7.2)."])

# ------------------------------------------------------------------ 13 purchases
S.append(PageBreak())
S.append(Paragraph("13 · Acquisti", h1))
S.append(Paragraph("13.1 · Ordine Mouser (8 dicembre 2026)", h2))
S.append(P("I componenti a mano per la scheda da 30 kV e per le due da 10 kV sono stati ordinati da Mouser in un unico carrello (totale <b>84,83 €</b>). "
           "Le quantità includono le scorte."))
S.append(T([["Componente", "Codice Mouser", "Q.tà", "Uso"],
            ["Ohmite MOX-5N-131007JE, 1 GΩ 5 % 50 kV 6 W", "588-MOX-5N-131007JE", "1", "R1 della 30 kV"],
            ["TRACO TSR 3-2490N, 9 V 3 A", "495-TSR3-2490N", "3", "U2 (una 30 kV + due 10 kV)"],
            ["Panasonic ERA-6AEB2322V, 23,2 kΩ 0,1 % 0805", "667-ERA-6AEB2322V", "20", "R6 della 30 kV (G = 3,32)"],
            ["TE CPF0805B10KE, 10 kΩ 0,1 % 0805", "279-CPF0805B10KE", "20", "R7 della 30 kV"],
            ["Vishay CRCW08050000Z0EA, 0 Ω 0805", "71-CRCW0805-0-E3", "100", "R6 delle 10 kV (G = 1)"],
            ["Bourns 2027-09-BLF, GDT 90 V", "652-2027-09-BLF", "3", "F1"],
            ["Phoenix Contact MKDS 1,5/2-5,08 (1715721)", "651-1715721", "9", "J2, J3, J6"],
            ["TE ROX2SJ200K, 200 kΩ 2 W", "279-ROX2SJ200K", "1", "R2 della seconda 10 kV"],
            ["Essentra, torretta nylon M4 25 mm autofilettante", "144-35MHSP025", "25", "Fissaggio schede"],
            ["Essentra, vite nylon M4", "144-50M040070K008", "50", "Fissaggio schede"]], [64, 40, 12, 58]))
S.append(Paragraph("13.2 · Ancora da comprare o dal magazzino", h2))
S += B(["<b>Filo HV in silicone da 40 kV</b> (circa 1 m) per J1 e J5: AliExpress, non disponibile su Mouser.",
        "Fascette piccole da 2,5 mm (circa 8).",
        "Dal magazzino: R2 = 100 kΩ 2 W vetro.",
        "Mean Well 12 V dedicato per il lato HV (almeno 1 A con la sola nanoHam; 3 A se si usa tutta l'uscita 9 V).",
        "PCB con montaggio SMD: ordine JLCPCB della rev. 3g (cap. 8.1)."])

# ------------------------------------------------------------------ 14 BOM
S.append(Paragraph("14 · Distinta materiali (BOM)", h1))
def _mpnlink(m):
    if " - TME: " in m:
        t, u = m.split(" - TME: ", 1)
        return t + " — <link href='%s' color='#1f3a5f'><u>link TME</u></link>" % u
    return m
rows = [["Rif.", "Valore", "Package", "LCSC", "Codice / note", "Q.tà", "Montaggio"]]
for r in csv.DictReader(open(os.path.join(ROOT, "HV_Divider_30kV", "fab", "HV_Divider_30kV_BOM_completa.csv"))):
    m = r["MPN"]
    if r["Designator"] == "F1": m = "Bourns 2027-09-BLF (Mouser 652-2027-09-BLF)"
    if r["Designator"] in ("J2", "J3", "J6"): m = "Phoenix Contact MKDS 1,5/2-5,08 (Mouser 651-1715721)"
    if r["Designator"] == "U2": m = "TRACO POWER TSR 3-2490N (Mouser 495-TSR3-2490N)"
    rows.append([r["Designator"].replace(",", ", "), r["Comment"], r["Footprint"].replace("_", " "), r["LCSC Part #"], _mpnlink(m), r["Qty"], r["Montaggio"]])
S.append(T(rows, [17, 26, 34, 18, 46, 9, 24]))
S.append(P("<br/>Totale: %d componenti più 5 fori di fissaggio e 6 coppie di fori per fascetta. A parte: torrette e viti di nylon, fascette, filo HV da 40 kV." % sum(int(r[5]) for r in rows[1:])))

# ------------------------------------------------------------------ 15 bibliography
S.append(Paragraph("15 · Bibliografia e documenti di riferimento", h1))
refs = ["Ohmite, <i>MOX Series — Maxi-Mox high voltage thick film resistors</i>, datasheet (MOX-5N-131007JE: 1 GΩ, 50 kV, 6 W, 130,6 × 8,8 mm).",
        "Texas Instruments, <i>OPA197 — 36-V, precision, rail-to-rail input/output operational amplifier</i>, datasheet SBOS737.",
        "DFRobot, <i>DFR1184 — Gravity 0–10 V ADC module (ADS1115)</i>: <link href='https://wiki.dfrobot.com/dfr1184/' color='#1f3a5f'>https://wiki.dfrobot.com/dfr1184/</link>",
        "TRACO POWER, <i>TSR 3N Series, 3 A non-isolated DC/DC converters</i>, datasheet (TSR 3-2490N).",
        "Bourns, <i>2027 Series gas discharge tubes</i>, datasheet (2027-09-BLF, 90 V).",
        "Nexperia, <i>BAV199 — low-leakage double diode</i>, datasheet.",
        "Texas Instruments, <i>ADS1115</i>, datasheet SBAS444.",
        "IPC-2221B, <i>Generic Standard on Printed Board Design</i>, tabella 6-1 (distanze tra conduttori).",
        "ISO 7010, segnale W012 «Pericolo di elettricità».",
        "JLCPCB, <i>PCB capabilities</i> e <i>PCB assembly (Economic)</i>, documentazione online.",
        "Documentazione della scheda HV_Divider_10kV rev. 8 (stessa elettronica di controllo), DC-Lab, 07/12/2026.",
        "Ivan IZ0JNY, <i>nanoHam 1.1 — scheda di monitoraggio</i>: <link href='https://www.iz0jny.it/it/nanoham-it/' color='#1f3a5f'>https://www.iz0jny.it/it/nanoham-it/</link>",
        "Progetto KiCad 7: repository IZ0JNY/HV-divider, branch claude/project-thread-9350za; file HV_Divider_30kV_rev3g_* (gerber, BOM, CPL, schema, KiCad)."]
for i, r in enumerate(refs, 1):
    S.append(Paragraph("[%d] %s" % (i, r), ParagraphStyle("ref", parent=bodyL, fontSize=8.4, leading=11, leftIndent=16, firstLineIndent=-16, spaceAfter=3)))

doc = Doc(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
          title="HV_Divider_30kV rev. 3g — documentazione tecnica", author="Ivan IZ0JNY · DC-Lab", subject="Partitore HV 30 kV")
fr = Frame(18 * mm, 18 * mm, A4[0] - 36 * mm, A4[1] - 36 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", [fr], onPage=on_cover), PageTemplate("normal", [fr], onPage=on_page)])
doc.multiBuild(S)
print("ok", OUT)
