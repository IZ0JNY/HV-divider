# -*- coding: utf-8 -*-
"""System design report (Italian or English): HV dividers 10 kV + 30 kV, nanoHam 1.1, fiber, GigaDisplay.
usage: python3 tools/report_sistema.py <images_dir> <out.pdf> it|en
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
LANG = sys.argv[3] if len(sys.argv) > 3 else "it"
def L(it_, en_): return it_ if LANG == "it" else en_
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
import math
def num(x, nd=2):
    s = ("%." + str(nd) + "f") % x
    a, _, b = s.partition(".")
    sep_t, sep_d = (".", ",") if LANG == "it" else (",", ".")
    g = ""
    while len(a) > 3: g = sep_t + a[-3:] + g; a = a[:-3]
    return a + g + (sep_d + b if b else "")

TITLE = L("SISTEMA HV ISOLATO · nanoHam 1.1", "ISOLATED HV SYSTEM · nanoHam 1.1")
SUB = L("Relazione di progetto", "Design report")
FOOT = L("Progetto Ivan IZ0JNY · Gruppo DC-Lab · Relazione rev. 1.0 · 08/12/2026", "Design by Ivan IZ0JNY · DC-Lab group · Report rev. 1.0 · 08/12/2026")

def on_cover(c, d):
    W, H = A4
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, H - 95 * mm, W, 95 * mm, stroke=0, fill=1)
    c.setFillColor(RED); c.rect(0, H - 98 * mm, W, 3 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("DV", 9.5); c.drawString(20 * mm, H - 27 * mm, L("RELAZIONE DI PROGETTO · DC-LAB", "DESIGN REPORT · DC-LAB"))
    c.setFont("DVB", 20); c.drawString(20 * mm, H - 44 * mm, L("Misura e controllo dell'alta tensione", "High-voltage measurement and control"))
    c.drawString(20 * mm, H - 54 * mm, L("isolati in fibra ottica", "isolated over optical fiber"))
    c.setFont("DV", 10.5); c.drawString(20 * mm, H - 66 * mm, L("Partitori HV 10 kV e 30 kV · nanoHam 1.1 con ADC 15 bit · GigaDisplay touch",
                                                                "10 kV and 30 kV HV dividers · nanoHam 1.1 with 15-bit ADC · GigaDisplay touch screen"))
    c.setFont("DV", 8.8); c.drawString(20 * mm, H - 77 * mm, L("Architettura, isolamento galvanico, calcoli di alta tensione, catena di misura, regolazione e stato del progetto",
                                                               "Architecture, galvanic isolation, high-voltage calculations, measurement chain, regulation and project status"))
    c.restoreState()

# ---------------- numbers ----------------
B10 = dict(name="HV_Divider_10kV", rev="8", V=10e3, R1=200e6, R2=200e3, R1V=15e3, R1P=5.0, R1L=51.0, G=1.0, board="130 × 130 mm",
           r1=L("vetro-glassa assiale 200 MΩ 5 W 15 kV (magazzino)", "axial glass-glaze 200 MΩ 5 W 15 kV (stock)"), r2="200 kΩ 2 W", gain="R6 = 0 Ω, R7 —", holes=4)
B30 = dict(name="HV_Divider_30kV", rev="3g", V=30e3, R1=1e9, R2=100e3, R1V=50e3, R1P=6.0, R1L=130.6, G=3.32, board="222 × 130 mm",
           r1="Ohmite MOX-5N-131007JE 1 GΩ 6 W 50 kV", r2=L("100 kΩ 2 W (magazzino)", "100 kΩ 2 W (stock)"), gain="R6 = 23,2 kΩ, R7 = 10 kΩ" if LANG == "it" else "R6 = 23.2 kΩ, R7 = 10 kΩ", holes=5)
LSB = 0.3125e-3; AERR = 2e-3
for b in (B10, B30):
    b["n"] = (b["R1"] + b["R2"]) / b["R2"]; b["I"] = b["V"] / (b["R1"] + b["R2"]); b["P1"] = b["I"] ** 2 * b["R1"]
    b["VR1"] = b["I"] * b["R1"]; b["Vdiv"] = b["V"] / b["n"]; b["Vout"] = b["Vdiv"] * b["G"]; b["k"] = b["n"] / b["G"]
    b["tau"] = (b["R2"] + 10e3) * 10e-9; b["fc"] = 1 / (2 * math.pi * b["tau"]); b["ipc"] = 2.5 + 0.005 * (b["V"] - 500)
    b["vmax"] = 11.0 * b["k"]

S = []
# ------------------------------------------------------------------ cover
S.append(NextPageTemplate("normal")); S.append(Spacer(1, 88 * mm))
cred = Table([[Paragraph(L("<b>Progetto del sistema e dei PCB</b><br/>Ivan <b>IZ0JNY</b>", "<b>System and PCB design</b><br/>Ivan <b>IZ0JNY</b>"), bodyL),
               Paragraph(L("<b>Gruppo</b><br/>DC-Lab", "<b>Group</b><br/>DC-Lab"), bodyL),
               Paragraph(L("<b>Contatti</b><br/>www.iz0jny.it · ivan@iz0jny.it", "<b>Contact</b><br/>www.iz0jny.it · ivan@iz0jny.it"), bodyL)]], colWidths=[62 * mm, 40 * mm, 72 * mm])
cred.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.0, NAVY), ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
                          ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f4f6f9")), ("TOPPADDING", (0, 0), (-1, -1), 5), ("LEFTPADDING", (0, 0), (-1, -1), 7)]))
S += [cred, Spacer(1, 4 * mm)]
def kpi(v, l): return [Paragraph("<b>%s</b>" % v, ParagraphStyle("k", fontName="DVB", fontSize=10.5, leading=13, textColor=NAVY)), Paragraph(l, small)]
k = Table([[kpi("10 / 30 kV", L("due tipi di partitore", "two divider types")), kpi("0–10 V", L("uscita di ogni partitore", "output of every divider")),
            kpi("15 bit", L("ADC DFR1184 (ADS1115)", "DFR1184 ADC (ADS1115)")), kpi(L("fibra", "fiber"), L("isolamento galvanico totale", "full galvanic isolation")),
            kpi("touch", L("GigaDisplay: lettura e regolazione", "GigaDisplay: readout and regulation"))]], colWidths=[34.8 * mm] * 5)
k.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.0, NAVY), ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
                       ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
S += [k, Spacer(1, 4 * mm)]
from PIL import Image as _PI
def _im(name, w):
    p = os.path.join(IMG, name); a, b_ = _PI.open(p).size; return Image(p, w * mm, w * mm * b_ / a)
ct = Table([[_im("jlc_2_rev8_3d.png", 66), _im("pcb30.png", 100)],
            [Paragraph(L("Partitore 10 kV rev. 8 (vista 3D JLCPCB)", "10 kV divider rev. 8 (JLCPCB 3D view)"), cap), Paragraph(L("Partitore 30 kV rev. 3g (PCB)", "30 kV divider rev. 3g (PCB)"), cap)]],
           colWidths=[72 * mm, 102 * mm])
ct.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
S += [ct, Spacer(1, 2 * mm)]
S.append(P(L("<b>In sintesi.</b> Il sistema permette di <b>leggere, regolare e visualizzare</b> la tensione di alimentatori ad alta tensione (10 kV e 30 kV) "
             "da una postazione <b>separata e galvanicamente isolata</b>. Su ogni alimentatore un partitore resistivo con buffer riduce l'alta tensione a 0–10 V; "
             "la scheda nanoHam 1.1 la converte con un ADC a 15 bit (DFRobot DFR1184) e la trasmette in <b>fibra ottica</b> al GigaDisplay, un display touch "
             "che mostra le misure e comanda la regolazione dell'HV. Lato HV e lato operatore hanno alimentatori diversi e nessun conduttore in comune.",
             "<b>Summary.</b> The system lets the operator <b>read, regulate and display</b> the voltage of high-voltage supplies (10 kV and 30 kV) from a "
             "<b>separate, galvanically isolated</b> position. On each supply a resistive divider with a buffer scales the high voltage down to 0–10 V; the "
             "nanoHam 1.1 board digitises it with a 15-bit ADC (DFRobot DFR1184) and sends it over <b>optical fiber</b> to the GigaDisplay, a touch screen "
             "that shows the readings and drives the HV regulation. The HV side and the operator side have separate power supplies and no conductor in common.")))
S.append(PageBreak())
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle("t0", fontName="DV", fontSize=9.5, leading=15, leftIndent=4),
                   ParagraphStyle("t1", fontName="DV", fontSize=8.3, leading=12, leftIndent=18, textColor=GREY)]
S += [Paragraph(L("Indice", "Contents"), ParagraphStyle("ix", parent=h1, spaceAfter=10)), toc, PageBreak()]

# ------------------------------------------------------------------ 1 purpose
S.append(Paragraph(L("1 · Scopo e requisiti", "1 · Purpose and requirements"), h1))
S.append(P(L("Nel laboratorio DC-Lab sono in uso alimentatori ad alta tensione da 10 kV e da 30 kV. L'obiettivo è misurarne la tensione con buona "
             "precisione e regolarla da una postazione di lavoro lontana dall'alta tensione, senza che l'operatore o gli strumenti della postazione siano mai "
             "collegati elettricamente al circuito HV.",
             "The DC-Lab laboratory uses 10 kV and 30 kV high-voltage supplies. The goal is to measure their voltage accurately and regulate it from a "
             "workstation away from the high voltage, without the operator or the workstation instruments ever being electrically connected to the HV circuit.")))
S.append(T([[L("Requisito", "Requirement"), L("Soluzione adottata", "Adopted solution")],
            [L("Misurare 0–10 kV e 0–30 kV", "Measure 0–10 kV and 0–30 kV"), L("Due partitori resistivi dedicati, con buffer e uscita 0–10 V a fondo scala", "Two dedicated resistive dividers with buffer, 0–10 V full-scale output")],
            [L("Misura precisa e stabile", "Accurate, stable measurement"), L("Resistori HV usati al 60–67 % della tensione nominale e al 10–15 % della potenza; ADC a 15 bit; taratura per scheda", "HV resistors used at 60–67 % of rated voltage and 10–15 % of rated power; 15-bit ADC; per-board calibration")],
            [L("Isolamento galvanico dell'operatore", "Galvanic isolation of the operator"), L("Collegamento in fibra ottica; alimentatori separati per lato HV e lato operatore", "Optical-fiber link; separate power supplies for the HV side and the operator side")],
            [L("Regolazione da remoto", "Remote regulation"), L("GigaDisplay touch: impostazione della tensione, anello di regolazione sulla misura, comando verso il lato HV via fibra", "GigaDisplay touch screen: voltage set-point, control loop on the measurement, command to the HV side over fiber")],
            [L("Sicurezza senza vernici", "Safety without conformal coating"), L("Distanze IPC-2221B colonna B2 (50 mm a 10 kV, 150 mm a 30 kV), fessure fresate, terminali HV a saldare con fascette", "IPC-2221B column B2 spacing (50 mm at 10 kV, 150 mm at 30 kV), routed slots, solder-on HV terminals with cable ties")],
            [L("Un solo cablaggio di alimentazione sul lato HV", "Single power wiring on the HV side"), L("Ogni partitore genera i 9 V per la nanoHam (TRACO TSR 3-2490N) dalla sua 12 V", "Each divider generates the 9 V for the nanoHam (TRACO TSR 3-2490N) from its 12 V input")]], [52, 122]))

# ------------------------------------------------------------------ 2 architecture
def sysdiag():
    W, H = 174 * mm, 96 * mm
    d = Drawing(W, H)
    def bx(x, y, w, h, t1, t2, col=NAVY, fill=colors.HexColor("#e9eef5"), t3=None):
        d.add(Rect(x * mm, y * mm, w * mm, h * mm, rx=2 * mm, ry=2 * mm, strokeColor=col, fillColor=fill, strokeWidth=1.1))
        d.add(String((x + w / 2) * mm, (y + h / 2 + 2.2) * mm, t1, fontName="DVB", fontSize=7.2, fillColor=col, textAnchor="middle"))
        d.add(String((x + w / 2) * mm, (y + h / 2 - 2.0) * mm, t2, fontName="DV", fontSize=5.9, fillColor=GREY, textAnchor="middle"))
        if t3: d.add(String((x + w / 2) * mm, (y + h / 2 - 5.4) * mm, t3, fontName="DV", fontSize=5.9, fillColor=GREY, textAnchor="middle"))
    def ar(x0, y0, x1, y1, col=colors.black, lab=None, lx=0, ly=1.2, dash=None, both=False):
        d.add(Line(x0 * mm, y0 * mm, x1 * mm, y1 * mm, strokeColor=col, strokeWidth=1.0, strokeDashArray=dash))
        for (xa, ya, xb, yb) in ([(x0, y0, x1, y1), (x1, y1, x0, y0)] if both else [(x0, y0, x1, y1)]):
            a = math.atan2(yb - ya, xb - xa); Lh = 2.0; Wd = 1.0
            p = [xb, yb, xb - Lh * math.cos(a) + Wd * math.sin(a), yb - Lh * math.sin(a) - Wd * math.cos(a), xb - Lh * math.cos(a) - Wd * math.sin(a), yb - Lh * math.sin(a) + Wd * math.cos(a)]
            d.add(Polygon([v * mm for v in p], fillColor=col, strokeColor=col))
        if lab: d.add(String(((x0 + x1) / 2 + lx) * mm, ((y0 + y1) / 2 + ly) * mm, lab, fontName="DV", fontSize=5.7, fillColor=col, textAnchor="middle"))
    d.add(Rect(0, 0, 116 * mm, 94 * mm, strokeColor=RED, fillColor=None, strokeWidth=0.7, strokeDashArray=[3, 2]))
    d.add(String(2 * mm, 90 * mm, L("LATO HV (flottante, riferito a HV−)", "HV SIDE (floating, referred to HV−)"), fontName="DVB", fontSize=6.3, fillColor=RED))
    d.add(Rect(126 * mm, 0, 48 * mm, 94 * mm, strokeColor=BLUE, fillColor=None, strokeWidth=0.7, strokeDashArray=[3, 2]))
    d.add(String(128 * mm, 90 * mm, L("POSTAZIONE OPERATORE", "OPERATOR STATION"), fontName="DVB", fontSize=6.3, fillColor=BLUE))
    bx(3, 66, 30, 16, L("Alimentatore HV", "HV supply"), "0…10 / 0…30 kV", RED, colors.HexColor("#fdecee"))
    bx(44, 66, 40, 16, L("Partitore HV", "HV divider"), "10 kV rev. 8 / 30 kV rev. 3g", NAVY, t3=L("0–10 V (J2) · 9 V (J6)", "0–10 V (J2) · 9 V (J6)"))
    ar(33, 77, 44, 77, RED, "HV+"); ar(44, 71, 33, 71, colors.black, "HV−", 0, -2.8)
    bx(3, 38, 30, 16, "Mean Well 12 V", L("dedicato al lato HV", "dedicated to HV side"), NAVY, colors.HexColor("#f2f2f2"))
    ar(33, 48, 52, 66, colors.black, "12 V → J3", -7, 0)
    bx(40, 6, 72, 26, "nanoHam 1.1", "Arduino Nano ESP32 · 9 V", BLUE, colors.HexColor("#eaf1fb"), L("DFR1184 ADC 15 bit (I²C) · TEL0153 fibra", "DFR1184 15-bit ADC (I²C) · TEL0153 fiber"))
    ar(72, 66, 72, 32, colors.black, "0–10 V", 7, 6)
    ar(60, 66, 60, 32, GREEN, "9 V", -4, 6)
    ar(40, 14, 18, 14, colors.HexColor("#7a4fb3"), None, dash=[2, 1.5]); ar(18, 14, 18, 66, colors.HexColor("#7a4fb3"), None, dash=[2, 1.5])
    d.add(String(20 * mm, 24 * mm, L("comando di regolazione", "regulation command"), fontName="DVI", fontSize=5.7, fillColor=colors.HexColor("#7a4fb3")))
    bx(130, 50, 40, 22, "GigaDisplay", "Arduino GIGA R1", BLUE, colors.HexColor("#eaf1fb"), L("+ GIGA Display Shield (touch)", "+ GIGA Display Shield (touch)"))
    bx(130, 10, 40, 16, L("Alimentatore", "Power supply"), L("della postazione (separato)", "of the station (separate)"), NAVY, colors.HexColor("#f2f2f2"))
    ar(150, 26, 150, 50, colors.black)
    ar(112, 22, 130, 58, ORANGE, None, both=True)
    d.add(String(121 * mm, 12 * mm, L("fibra ottica duplex", "duplex optical fiber"), fontName="DV", fontSize=5.7, fillColor=ORANGE, textAnchor="middle"))
    d.add(String(121 * mm, 8.5 * mm, "OS2 9/125 SC", fontName="DV", fontSize=5.7, fillColor=ORANGE, textAnchor="middle"))
    return d

S.append(PageBreak())
S.append(Paragraph(L("2 · Architettura del sistema", "2 · System architecture"), h1))
S.append(P(L("Il sistema è diviso in due zone separate da un collegamento in fibra ottica. Nel <b>lato HV</b> stanno l'alimentatore ad alta tensione, il "
             "partitore, la nanoHam e il loro alimentatore Mean Well; tutto è riferito al ritorno HV− e flottante rispetto a terra. Nella <b>postazione "
             "operatore</b> stanno il GigaDisplay e il suo alimentatore. L'unico collegamento tra le due zone è la fibra.",
             "The system is split into two zones joined only by an optical-fiber link. The <b>HV side</b> holds the high-voltage supply, the divider, the "
             "nanoHam and their Mean Well power supply; everything there is referred to the HV− return and floating with respect to earth. The <b>operator "
             "station</b> holds the GigaDisplay and its own power supply. The fiber is the only link between the two zones.")))
S.append(sysdiag())
S.append(Paragraph(L("Figura 2.1 — Architettura. In rosso il lato HV, in blu la postazione operatore, in arancione la fibra, in viola il comando di regolazione verso l'alimentatore HV.",
                     "Figure 2.1 — Architecture. Red: HV side; blue: operator station; orange: fiber; purple: regulation command to the HV supply."), cap))
S.append(T([[L("Blocco", "Block"), L("Funzione", "Function"), L("Riferito a", "Referred to")],
            [L("Partitore 10 kV / 30 kV", "10 kV / 30 kV divider"), L("Riduce l'HV a 0–10 V con un buffer OPA197; genera 9 V 3 A per la nanoHam; protezioni GDT + clamp", "Scales the HV to 0–10 V through an OPA197 buffer; provides 9 V 3 A for the nanoHam; GDT + clamp protection"), "HV−"],
            ["nanoHam 1.1", L("Acquisisce con il DFR1184 (15 bit), elabora, comunica in fibra; alimenta ADC e modulo fibra", "Acquires through the DFR1184 (15 bit), processes, talks over fiber; powers the ADC and the fiber module"), "HV−"],
            ["Mean Well 12 V", L("Alimenta il partitore (e da lì la nanoHam); flottante", "Powers the divider (and through it the nanoHam); floating"), "HV−"],
            [L("Fibra ottica", "Optical fiber"), L("Seriale duplex 115200 baud (TEL0153), non conduttiva", "Duplex serial link at 115200 baud (TEL0153), non-conductive"), "—"],
            ["GigaDisplay", L("Visualizza le misure, impostazione della tensione da touch, regolazione e allarmi", "Displays readings, touch set-point entry, regulation and alarms"), L("terra / postazione", "earth / station")]], [34, 112, 28]))

# ------------------------------------------------------------------ 3 isolation
S.append(Paragraph(L("3 · Isolamento galvanico", "3 · Galvanic isolation"), h1))
S += B([L("<b>Fibra ottica</b>: la luce porta i dati senza alcun conduttore. Anche se il lato HV salisse a un potenziale pericoloso per un guasto, la postazione operatore resterebbe isolata.",
          "<b>Optical fiber</b>: light carries the data without any conductor. Even if a fault lifted the HV side to a dangerous potential, the operator station would stay isolated."),
        L("<b>Alimentatori separati</b>: il lato HV usa un Mean Well 12 V dedicato, diverso da quello del GigaDisplay. I due alimentatori non hanno masse in comune.",
          "<b>Separate power supplies</b>: the HV side uses a dedicated Mean Well 12 V unit, different from the GigaDisplay supply. The two supplies share no ground."),
        L("<b>HV− flottante</b>: il ritorno dell'alimentatore HV è la massa del partitore, della nanoHam e dell'ADC. Non va collegato a terra né a strumenti riferiti a terra.",
          "<b>Floating HV−</b>: the HV supply return is the ground of the divider, the nanoHam and the ADC. It must not be tied to earth or to earth-referenced instruments."),
        L("<b>Massa unica sul lato HV</b>: la nanoHam prende i 9 V dal partitore (J6, 0 V = HV−), quindi l'ADC misura l'uscita J2 riferita alla stessa massa, senza anelli.",
          "<b>Single ground on the HV side</b>: the nanoHam takes its 9 V from the divider (J6, 0 V = HV−), so the ADC reads the J2 output against the same ground, with no loops."),
        L("<b>Ritorno HV− fissato meccanicamente</b>: saldato e legato con fascette; se si staccasse, la massa del lato HV potrebbe salire verso l'alta tensione.",
          "<b>Mechanically secured HV− return</b>: soldered and tied with cable ties; if it came loose, the HV-side ground could rise towards the high voltage.")])


# ------------------------------------------------------------------ 4 HV supplies
S.append(Paragraph(L("4 · Gli alimentatori HV", "4 · The HV supplies"), h1))
S.append(P(L("Gli alimentatori da misurare sono due modelli CXDZ alimentati a 230 V AC, con regolazione della tensione da potenziometro frontale e display a bordo.",
             "The supplies to be measured are two CXDZ models powered from 230 V AC, with front-panel potentiometer voltage adjustment and a built-in display.")))
S.append(T([[L("Modello", "Model"), L("Uscita", "Output"), L("Corrente / potenza", "Current / power"), L("Partitore", "Divider"), L("Carico del partitore", "Divider load")],
            ["CXDZ CX-50", "1–10 kV DC", "0–5 mA, 50 W", "HV_Divider_10kV rev. 8", L("50 µA = 1 % della corrente max", "50 µA = 1 % of max current")],
            ["CXDZ CX-300A", "3–30 kV DC", "0–10 mA, 200 W", "HV_Divider_30kV rev. 3g", L("30 µA = 0,3 % della corrente max", "30 µA = 0.3 % of max current")]], [28, 26, 30, 44, 46]))
S += B([L("<b>Carico minimo:</b> il manuale chiede che l'uscita sia sempre collegata a un carico prima dell'accensione. Il partitore (1 GΩ o 200 MΩ) è un carico molto leggero: va considerato in aggiunta al carico reale, non al suo posto.",
          "<b>Minimum load:</b> the manual requires the output to be connected to a load before power-up. The divider (1 GΩ or 200 MΩ) is a very light load: count it in addition to the real load, not instead of it."),
        L("<b>Modo impulsivo:</b> il CX-300A (e la stessa famiglia) può modulare l'uscita a impulsi (1–2000 Hz, duty 10–100 %). Il partitore ha un filtro d'ingresso (taglio a 75 Hz sulla 10 kV, 145 Hz sulla 30 kV): con duty 100 % la lettura è la tensione continua; in modo impulsivo la lettura è un valore filtrato, che dipende da frequenza e duty e non va confuso con la tensione di picco.",
          "<b>Pulsed mode:</b> the CX-300A (and the same family) can pulse the output (1–2000 Hz, duty 10–100 %). The divider has an input filter (75 Hz cut-off on the 10 kV board, 145 Hz on the 30 kV board): at 100 % duty the reading is the DC voltage; in pulsed mode it is a filtered value that depends on frequency and duty and must not be taken as the peak voltage."),
        L("<b>Lettura indipendente:</b> il display dell'alimentatore dà un'indicazione; il partitore tarato con la nanoHam dà una misura indipendente, precisa e leggibile a distanza.",
          "<b>Independent readback:</b> the supply's display gives an indication; the calibrated divider with the nanoHam gives an independent, accurate measurement that can be read remotely."),
        L("<b>Nessun ingresso di programmazione:</b> la tensione si regola solo con il potenziometro «Volt Adj», e al minimo l'uscita resta a circa 1 kV (CX-50) o 3 kV (CX-300A). Lo zero vero si ottiene solo togliendo la rete. Il comando remoto è descritto al cap. 7.1.",
          "<b>No programming input:</b> the voltage is set only by the «Volt Adj» potentiometer, and at minimum the output stays at about 1 kV (CX-50) or 3 kV (CX-300A). A true zero is reached only by removing mains power. Remote control is described in section 7.1.")])
# ------------------------------------------------------------------ 4 dividers
S.append(PageBreak())
S.append(Paragraph(L("5 · I partitori HV: calcoli di alta tensione", "5 · The HV dividers: high-voltage calculations"), h1))
S.append(P(L("Le due schede hanno la stessa elettronica di controllo (protezione, buffer, alimentazione 12 V, convertitore 9 V) e differiscono nel ramo alto del partitore, "
             "nel guadagno del buffer e nelle distanze di isolamento. Le formule sono quelle del partitore resistivo, calcolate alla tensione massima di ciascuna scheda.",
             "Both boards share the same control electronics (protection, buffer, 12 V input, 9 V converter); they differ in the divider high arm, the buffer gain and "
             "the insulation distances. The formulas are those of a resistive divider, evaluated at each board's maximum voltage.")))
def row(lbl, f, fmt): return [lbl, f, fmt(B10), fmt(B30)]
S.append(T([[L("Grandezza", "Quantity"), L("Formula", "Formula"), "10 kV (rev. 8)", "30 kV (rev. 3g)"],
            row(L("Ramo alto R1", "High arm R1"), "—", lambda b: b["r1"]),
            row(L("Ramo basso R2", "Low arm R2"), "—", lambda b: b["r2"]),
            row(L("Rapporto", "Ratio"), "n = (R1 + R2) / R2", lambda b: "<b>%s : 1</b>" % num(b["n"], 0)),
            row(L("Corrente a fondo scala", "Full-scale current"), "I = V / (R1 + R2)", lambda b: "%s µA" % num(b["I"] * 1e6, 1)),
            row(L("Potenza su R1", "Power in R1"), "P = I² · R1", lambda b: "%s W (%s %%)" % (num(b["P1"], 2), num(b["P1"] / b["R1P"] * 100, 0))),
            row(L("Tensione su R1 / nominale", "Voltage on R1 / rating"), "V<sub>R1</sub> / V<sub>nom</sub>", lambda b: "%s / %s kV (%s %%)" % (num(b["VR1"] / 1e3, 2), num(b["R1V"] / 1e3, 0), num(b["VR1"] / b["R1V"] * 100, 0))),
            row(L("Gradiente sul corpo di R1", "Gradient along R1 body"), "V<sub>R1</sub> / L", lambda b: "%s kV/mm" % num(b["VR1"] / 1e3 / b["R1L"], 2)),
            row(L("Nodo DIV a fondo scala", "DIV node at full scale"), "V / n", lambda b: "%s V" % num(b["Vdiv"], 3)),
            row(L("Guadagno del buffer", "Buffer gain"), "G = 1 + R6 / R7", lambda b: "%s (%s)" % (num(b["G"], 2), b["gain"])),
            row(L("Uscita a fondo scala", "Full-scale output"), "V / n · G", lambda b: "%s V" % num(b["Vout"], 2)),
            row(L("Fattore complessivo k", "Overall factor k"), "k = n / G", lambda b: "%s V/V" % num(b["k"], 1)),
            row(L("Massimo leggibile (≈ 11 V)", "Max readable (≈ 11 V)"), "11 V · k", lambda b: "≈ %s kV" % num(b["vmax"] / 1e3, 1)),
            row(L("Filtro d'ingresso", "Input filter"), "τ = (R2 + R4) · C1", lambda b: "%s ms, %s Hz" % (num(b["tau"] * 1e3, 1), num(b["fc"], 0))),
            row(L("Distanza IPC-2221B B2", "IPC-2221B B2 spacing"), "2,5 + 0,005 · (V − 500)" if LANG == "it" else "2.5 + 0.005 · (V − 500)", lambda b: "%s mm" % num(b["ipc"], 0)),
            row(L("Scheda", "Board"), "—", lambda b: "%s, %d %s" % (b["board"], b["holes"], L("fori", "holes")))], [36, 40, 49, 49]))
S.append(Paragraph(L("5.1 · Scelte principali", "5.1 · Key choices"), h2))
S += B([L("<b>Margini sui resistori HV:</b> nei resistori ad alta tensione il limite vero è la tensione. Entrambi i partitori lavorano sotto i due terzi della nominale (67 % e 60 %) e a una potenza minima (10 % e 15 %), quindi quasi a temperatura ambiente: poca deriva del rapporto.",
          "<b>HV resistor margins:</b> in high-voltage resistors the real limit is voltage. Both dividers run below two thirds of the rating (67 % and 60 %) and at minimal power (10 % and 15 %), so almost at room temperature: little ratio drift."),
        L("<b>Un solo resistore HV:</b> più resistori in serie non si ripartiscono la tensione in parti uguali (dispersioni e capacità parassite). Per la 30 kV si è scelto un unico Ohmite MOX-5N da 50 kV invece di 5 × 200 MΩ 2 W (6 kV ciascuno, oltre la loro tensione) o 2 × 500 MΩ 10 W.",
          "<b>A single HV resistor:</b> series resistors never share the voltage equally (leakage and stray capacitance). For the 30 kV board a single 50 kV Ohmite MOX-5N was chosen instead of 5 × 200 MΩ 2 W (6 kV each, above their rating) or 2 × 500 MΩ 10 W."),
        L("<b>Buffer su ogni scheda:</b> l'ingresso dell'ADC caricherebbe il ramo basso e altererebbe il rapporto; l'OPA197 (Ib ≈ 5 pA) lo isola e fissa il fondo scala a 10 V con R6/R7 0,1 %.",
          "<b>Buffer on every board:</b> the ADC input would load the low arm and change the ratio; the OPA197 (Ib ≈ 5 pA) isolates it and sets the 10 V full scale with 0.1 % R6/R7."),
        L("<b>Taratura:</b> le tolleranze di R1 e R2 (fino a ± 5 % ciascuna) si annullano misurando k di ogni scheda con una sonda HV di riferimento e salvandolo nel firmware.",
          "<b>Calibration:</b> the R1 and R2 tolerances (up to ± 5 % each) are cancelled by measuring k for each board with a reference HV probe and storing it in firmware.")])

S.append(CondPageBreak(120 * mm))
S.append(Paragraph(L("5.2 · Partitore 10 kV (rev. 8)", "5.2 · 10 kV divider (rev. 8)"), h2))
S.append(img("pcb10.png", 85, L("Figura 5.1 — PCB del partitore 10 kV rev. 8 (130 × 130 mm).", "Figure 5.1 — 10 kV divider PCB rev. 8 (130 × 130 mm).")))
S += B([L("R1 = 200 MΩ 5 W 15 kV vetro-glassa (magazzino), R2 = 200 kΩ 2 W: rapporto 1001 : 1, 10 kV → 9,99 V con G = 1 (R6 = 0 Ω).",
          "R1 = 200 MΩ 5 W 15 kV glass-glaze (stock), R2 = 200 kΩ 2 W: ratio 1001 : 1, 10 kV → 9.99 V with G = 1 (R6 = 0 Ω)."),
        L("A 10 kV: 50 µA, 0,5 W su R1 (10 %), 67 % della tensione nominale. Distanza B2 richiesta 50 mm, rispettata con fessure e scheda 130 × 130 mm.",
          "At 10 kV: 50 µA, 0.5 W in R1 (10 %), 67 % of rated voltage. Required B2 spacing 50 mm, met with slots and a 130 × 130 mm board."),
        L("Ordinata a JLCPCB in 5 esemplari (SMD montati); due servono i due CX-50.", "Ordered from JLCPCB, 5 pieces (SMD assembled); two serve the two CX-50 units.")])
S.append(Paragraph(L("5.3 · Partitore 30 kV (rev. 3g)", "5.3 · 30 kV divider (rev. 3g)"), h2))
S.append(img("pcb30.png", 150, L("Figura 5.2 — PCB del partitore 30 kV rev. 3g (222 × 130 mm).", "Figure 5.2 — 30 kV divider PCB rev. 3g (222 × 130 mm).")))
S += B([L("R1 = Ohmite MOX-5N 1 GΩ 6 W 50 kV, R2 = 100 kΩ 2 W: rapporto 10001 : 1; G = 3,32 (R6 = 23,2 kΩ, R7 = 10 kΩ 0,1 %) → 9,96 V a 30 kV.",
          "R1 = Ohmite MOX-5N 1 GΩ 6 W 50 kV, R2 = 100 kΩ 2 W: ratio 10001 : 1; G = 3.32 (R6 = 23.2 kΩ, R7 = 10 kΩ 0.1 %) → 9.96 V at 30 kV."),
        L("A 30 kV: 30 µA, 0,9 W su R1 (15 %), 60 % della tensione nominale. Distanza B2 richiesta 150 mm; fessura di 204 mm sotto la fila HV e 6 coppie di fori per fascettare il ritorno HV−.",
          "At 30 kV: 30 µA, 0.9 W in R1 (15 %), 60 % of rated voltage. Required B2 spacing 150 mm; 204 mm slot under the HV row and 6 pairs of holes to tie down the HV− return."),
        L("Alternative scartate per R1: resistori di magazzino da 10 W (potenza impossibile), 5 × 200 MΩ 2 W (6 kV ciascuno), 2 × 500 MΩ 10 W (scheda 300 mm, dati incerti), Ohmite MOX-4N (esaurito). Dettagli nel report della scheda.",
          "Rejected R1 options: stock 10 W resistors (impossible power), 5 × 200 MΩ 2 W (6 kV each), 2 × 500 MΩ 10 W (300 mm board, uncertain data), Ohmite MOX-4N (out of stock). Details in the board report.")])
S.append(Paragraph(L("5.4 · Isolamento sui PCB", "5.4 · PCB insulation"), h2))
S.append(P(L("Le schede non sono verniciate, quindi valgono le distanze IPC-2221B colonna B2: 50 mm a 10 kV e 150 mm a 30 kV. Fessure fresate separano la fila HV "
             "dall'elettronica e tolgono il percorso superficiale sotto R1; nella zona HV non c'è rame. Sulla 30 kV, misurata sul file del PCB, la distanza superficiale "
             "da HV+ verso elettronica e HV− supera i 150 mm (minimo in aria 148 mm, cioè 0,2 kV/mm). I terminali HV sono piazzole a saldare con fori per fascetta; "
             "sulla 30 kV il filo di ritorno HV− è fissato da 6 coppie di fori lungo il bordo.",
             "The boards are not coated, so IPC-2221B column B2 applies: 50 mm at 10 kV and 150 mm at 30 kV. Routed slots separate the HV row from the electronics and "
             "remove the surface path under R1; there is no copper in the HV zone. On the 30 kV board, measured on the PCB file, the surface distance from HV+ to the "
             "electronics and to HV− exceeds 150 mm (minimum through air 148 mm, i.e. 0.2 kV/mm). HV terminals are solder pads with cable-tie holes; on the 30 kV board "
             "the HV− return wire is held by 6 pairs of holes along the edge.")))
S.append(T([[L("Protezione (entrambe le schede)", "Protection (both boards)"), L("Come agisce", "How it works")],
            [L("GDT 90 V sul nodo DIV", "90 V GDT on the DIV node"), L("Se R1 cede o scarica, il nodo viene chiuso verso HV−: l'ADC e la nanoHam non vedono mai l'alta tensione.", "If R1 fails or flashes over, the node is shorted to HV−: the ADC and the nanoHam never see the high voltage.")],
            ["R4 10 kΩ + BAV199", L("Limitano l'ingresso del buffer tra −0,3 V e 12,3 V con perdite di pA.", "Clamp the buffer input between −0.3 V and 12.3 V with pA leakage.")],
            ["R5 100 Ω", L("Protegge l'uscita verso la nanoHam da corti e capacità del cavo.", "Protects the output towards the nanoHam from shorts and cable capacitance.")],
            ["F2 4 A, D2 SS54", L("Fusibile e protezione dall'inversione sulla 12 V.", "Fuse and reverse-polarity protection on the 12 V input.")],
            ["TSR 3-2490N", L("Limitazione di corrente e ripartenza automatica sull'uscita 9 V.", "Current limit and automatic restart on the 9 V output.")]], [50, 124]))

# ------------------------------------------------------------------ 5 nanoHam
S.append(PageBreak())
S.append(Paragraph(L("6 · nanoHam 1.1 e ADC a 15 bit", "6 · nanoHam 1.1 and 15-bit ADC"), h1))
S.append(P(L("La <b>nanoHam 1.1</b> è una scheda di monitoraggio progettata da IZ0JNY per le stazioni radioamatoriali, basata su <b>Arduino Nano ESP32</b> e alimentata a 9 V. "
             "In questo sistema è il nodo di acquisizione sul lato HV: riceve i 9 V dal partitore, legge l'uscita 0–10 V con l'ADC di precisione e comunica in fibra.",
             "The <b>nanoHam 1.1</b> is a monitoring board designed by IZ0JNY for amateur-radio stations, based on an <b>Arduino Nano ESP32</b> and powered from 9 V. "
             "In this system it is the acquisition node on the HV side: it takes 9 V from the divider, reads the 0–10 V output with the precision ADC and talks over fiber.")))
S.append(T([[L("Elemento", "Item"), L("Caratteristiche", "Characteristics")],
            ["nanoHam 1.1", L("Arduino Nano ESP32, 9 V DC; 3 ingressi di tensione a 12 bit, 2 temperature (LM35), corrente (INA219/ACS712), 2 uscite (relè optoisolati), 2 ingressi logici, Wi-Fi con pagina web",
                              "Arduino Nano ESP32, 9 V DC; 3 voltage inputs at 12 bit, 2 temperatures (LM35), current (INA219/ACS712), 2 outputs (opto-isolated relays), 2 logic inputs, Wi-Fi with web page")],
            ["DFRobot DFR1184", L("ADC TI ADS1115, 2 ingressi 0–10 V, 15 bit utili, risoluzione 0,3125 mV, errore ± 2 mV; I²C (0x48 / 0x49: fino a 2 moduli, 4 ingressi); alimentato a 3,3 V dalla nanoHam",
                                  "TI ADS1115 ADC, 2 inputs 0–10 V, 15 effective bits, 0.3125 mV resolution, ± 2 mV error; I²C (0x48 / 0x49: up to 2 modules, 4 inputs); powered at 3.3 V by the nanoHam")],
            ["DFRobot TEL0153", L("Modulo seriale-fibra (D0/D1, 115200 baud), fibra monomodale OS2 9/125 SC duplex; alimentato dalla nanoHam",
                                  "Serial-to-fiber module (D0/D1, 115200 baud), single-mode OS2 9/125 SC duplex fiber; powered by the nanoHam")]], [34, 140]))
S.append(Paragraph(L("6.1 · Risoluzione della misura HV", "6.1 · HV measurement resolution"), h2))
S.append(T([[L("Grandezza", "Quantity"), L("Formula", "Formula"), "10 kV", "30 kV"],
            row(L("1 LSB riportato all'HV", "1 LSB referred to HV"), "0,3125 mV · k" if LANG == "it" else "0.3125 mV · k", lambda b: "%s V" % num(LSB * b["k"], 2)),
            row(L("Errore ADC riportato all'HV", "ADC error referred to HV"), "± 2 mV · k", lambda b: "± %s V" % num(AERR * b["k"], 0)),
            row(L("Errore ADC sul fondo scala", "ADC error vs full scale"), "2 mV / 10 V", lambda b: "± 0,02 %" if LANG == "it" else "± 0.02 %")], [46, 40, 44, 44]))
S.append(P(L("Il firmware calcola V<sub>HV</sub> = k · V<sub>ADC</sub> con il k misurato in taratura per ogni scheda. Con due DFR1184 la stessa nanoHam può leggere fino a quattro uscite di partitore.",
             "The firmware computes V<sub>HV</sub> = k · V<sub>ADC</sub> using the k measured for each board during calibration. With two DFR1184 modules one nanoHam can read up to four divider outputs.")))


S.append(Paragraph(L("6.2 · Campo di misura: leggere anche tensioni più basse", "6.2 · Measuring range: reading lower voltages too"), h2))
S.append(P(L("Il fondo scala della 10 kV è 10 kV, ma la scheda legge con la stessa precisione assoluta qualunque tensione inferiore: l'ADC ha un passo fisso, quindi "
             "a 5 kV l'uscita vale 5 V e ogni LSB vale sempre 0,31 V di HV. Lo stesso vale per la 30 kV, con passo di 0,94 V. In pratica a 5 kV la risoluzione è "
             "di sei millesimi per cento e l'errore dell'ADC di qualche centesimo per cento: l'incertezza vera è quella della taratura e della stabilità di R1.",
             "The 10 kV board has a 10 kV full scale, but it reads any lower voltage with the same absolute precision: the ADC step is fixed, so at 5 kV the "
             "output is 5 V and each LSB is still 0.31 V of HV. The same holds for the 30 kV board, with a 0.94 V step. At 5 kV the resolution is a few "
             "thousandths of a percent and the ADC error a few hundredths of a percent: the real uncertainty comes from calibration and R1 stability.")))
rr = [[L("Scheda", "Board"), L("Tensione HV", "HV voltage"), L("Uscita J2", "J2 output"), L("1 LSB in HV", "1 LSB in HV"), L("Risoluzione relativa", "Relative resolution"), L("Errore ADC (± 2 mV)", "ADC error (± 2 mV)")]]
for b, vs in ((B10, (1e3, 5e3, 10e3)), (B30, (3e3, 5e3, 10e3, 30e3))):
    for v in vs:
        rr.append(["%s kV" % num(b["V"] / 1e3, 0), "%s kV" % num(v / 1e3, 0), "%s V" % num(v / b["k"], 3), "%s V" % num(LSB * b["k"], 2),
                   "%s %%" % num(LSB * b["k"] / v * 100, 4), "± %s V (%s %%)" % (num(AERR * b["k"], 1), num(AERR * b["k"] / v * 100, 3))])
S.append(T(rr, [20, 26, 26, 28, 34, 40]))
S.append(P(L("Se serve ancora più risoluzione su una tensione bassa, si alza il guadagno con R6/R7 (saldate a mano), accettando un fondo scala più basso: oltre "
             "circa 1,1 volte il nuovo fondo scala l'uscita satura a ≈ 11 V.",
             "If even more resolution is needed at a low voltage, the gain can be raised with R6/R7 (hand-soldered), accepting a lower full scale: above "
             "about 1.1 times the new full scale the output saturates at ≈ 11 V.")))
S.append(T([[L("Scheda", "Board"), "R6", "R7", "G", L("10 V corrispondono a", "10 V corresponds to"), L("1 LSB in HV", "1 LSB in HV")],
            ["10 kV", "0 Ω", L("non montata", "not fitted"), "1", "9,99 kV" if LANG == "it" else "9.99 kV", "0,31 V" if LANG == "it" else "0.31 V"],
            ["10 kV", "10 kΩ 0,1 %" if LANG == "it" else "10 kΩ 0.1 %", "10 kΩ 0,1 %" if LANG == "it" else "10 kΩ 0.1 %", "2", "5,0 kV" if LANG == "it" else "5.0 kV", "0,16 V" if LANG == "it" else "0.16 V"],
            ["30 kV", "23,2 kΩ" if LANG == "it" else "23.2 kΩ", "10 kΩ", "3,32" if LANG == "it" else "3.32", "30,1 kV" if LANG == "it" else "30.1 kV", "0,94 V" if LANG == "it" else "0.94 V"],
            ["30 kV", "0 Ω", L("non montata", "not fitted"), "1", L("3,0 V a 30 kV (fondo scala non usato)", "3.0 V at 30 kV (full scale unused)"), "3,1 V" if LANG == "it" else "3.1 V"]], [18, 30, 30, 14, 52, 30]))
# ------------------------------------------------------------------ 6 fiber + GigaDisplay + regulation
S.append(Paragraph(L("7 · Fibra ottica, GigaDisplay e regolazione", "7 · Optical fiber, GigaDisplay and regulation"), h1))
S.append(P(L("La fibra porta le misure dalla nanoHam alla postazione operatore e, nel verso opposto, i comandi. Alla postazione il <b>GigaDisplay</b> (Arduino GIGA R1 con GIGA "
             "Display Shield touch) mostra tensione e stato di ogni alimentatore, permette di impostare la tensione desiderata e chiude l'anello di regolazione.",
             "The fiber carries the readings from the nanoHam to the operator station and the commands in the opposite direction. At the station the <b>GigaDisplay</b> "
             "(Arduino GIGA R1 with the GIGA Display Shield touch screen) shows the voltage and status of each supply, lets the operator enter the desired voltage and closes the regulation loop.")))
S += B([L("<b>Misura:</b> la nanoHam campiona l'uscita del partitore, la converte in kV con k e la invia in fibra.",
          "<b>Measurement:</b> the nanoHam samples the divider output, converts it to kV with k and sends it over fiber."),
        L("<b>Visualizzazione:</b> il GigaDisplay mostra il valore, l'andamento e gli allarmi; i dati possono essere registrati anche su PC con nanoHam Console.",
          "<b>Display:</b> the GigaDisplay shows the value, its trend and alarms; data can also be logged on a PC with nanoHam Console."),
        L("<b>Regolazione:</b> l'operatore imposta la tensione dal touch; il GigaDisplay confronta il valore impostato con quello misurato e invia la correzione al lato HV, che agisce sul potenziometro dell'alimentatore tramite la scheda «pot remoto» (cap. 7.1).",
          "<b>Regulation:</b> the operator enters the set-point on the touch screen; the GigaDisplay compares it with the measured value and sends the correction to the HV side, which drives the supply's potentiometer through the «remote pot» board (section 7.1)."),
        L("<b>Isolamento anche per il comando:</b> anche il comando passa per la fibra, quindi la regolazione non crea nessun collegamento elettrico tra le due zone.",
          "<b>Isolated command path:</b> the command also travels over the fiber, so regulation creates no electrical connection between the two zones.")])
S.append(box(L("Sicurezza della regolazione (consigliato)", "Regulation safety (recommended)"),
             [L("Limite massimo della tensione impostabile per ogni alimentatore (10 kV / 30 kV) e rampa di salita limitata. Se la fibra si interrompe o la nanoHam non riceve comandi per un tempo prefissato, "
                "il lato HV deve portare l'alimentatore a zero da solo. Le uscite a relè della nanoHam possono servire come interblocco hardware. Una lettura bloccata a circa 11 V indica saturazione o guasto del partitore e deve spegnere l'HV.",
                "Maximum settable voltage per supply (10 kV / 30 kV) and a limited ramp rate. If the fiber breaks or the nanoHam receives no command for a set time, the HV side must bring the supply to zero on its own. "
                "The nanoHam relay outputs can serve as a hardware interlock. A reading stuck at about 11 V means divider saturation or failure and must switch the HV off.")], "note"))


S.append(Paragraph(L("7.1 · Comando remoto del potenziometro (lavoro futuro)", "7.1 · Remote potentiometer control (future work)"), h2))
S.append(P(L("Poiché gli alimentatori CXDZ non hanno un ingresso di programmazione, è stata studiata una piccola scheda «pot remoto» che sostituisce il potenziometro. "
             "Non esiste ancora un PCB: la soluzione dipende dalle misure del potenziometro originale, ancora da fare.",
             "Since the CXDZ supplies have no programming input, a small «remote pot» board replacing the potentiometer has been studied. No PCB exists yet: "
             "the solution depends on measurements of the original potentiometer, still to be done.")))
S.append(T([[L("Elemento", "Item"), L("Proposta A (consigliata)", "Option A (recommended)")],
            [L("Comando", "Command"), L("La nanoHam genera un PWM e lo invia su fibra plastica (HFBR-1521Z / HFBR-2521Z) alla scheda «pot remoto» sul lato rete dell'alimentatore.",
                                         "The nanoHam generates a PWM signal and sends it over plastic fiber (HFBR-1521Z / HFBR-2521Z) to the «remote pot» board on the mains side of the supply.")],
            [L("Attuazione", "Actuation"), L("Filtro RC e OPA197 pilotano il nodo del cursore del potenziometro, con un limite massimo hardware della tensione impostabile.",
                                             "An RC filter and an OPA197 drive the potentiometer wiper node, with a hardware limit on the maximum settable voltage.")],
            [L("Sicurezza", "Safety"), L("Un watchdog a pompa di carica tiene chiuso un relè bipolare di rete solo finché arrivano i fronti del PWM; un pulsante di emergenza è in serie alla bobina. Senza comando l'alimentatore resta senza rete, cioè a 0 V veri.",
                                         "A charge-pump watchdog keeps a double-pole mains relay closed only while PWM edges keep arriving; an emergency button is in series with the coil. Without a command the supply has no mains power, i.e. a true 0 V.")],
            [L("Regolazione", "Regulation"), L("Anello PI nella nanoHam a 20 Hz, sulla misura del partitore, con rampa di 1 kV/s. Intervento su sovratensione, partitore aperto (lettura satura) o messaggio di vita del GigaDisplay assente per 1 s.",
                                               "PI loop in the nanoHam at 20 Hz on the divider reading, with a 1 kV/s ramp. Trips on overvoltage, open divider (saturated reading) or GigaDisplay heartbeat missing for 1 s.")],
            [L("Proposta B", "Option B"), L("Potenziometro digitale MCP41HV51 con ATtiny, se il potenziometro originale risulta usato come resistenza variabile.",
                                            "MCP41HV51 digital potentiometer with an ATtiny, if the original potentiometer turns out to be wired as a variable resistor.")]], [30, 144]))
S.append(P(L("Così il GigaDisplay imposta la tensione e mostra la misura, la nanoHam chiude l'anello vicino all'alimentatore, e tutti i collegamenti tra le zone restano in fibra.",
             "This way the GigaDisplay sets the voltage and shows the reading, the nanoHam closes the loop next to the supply, and every link between zones stays optical.")))
# ------------------------------------------------------------------ 7 status
S.append(PageBreak())
S.append(Paragraph(L("8 · Stato del progetto", "8 · Project status"), h1))
S.append(T([[L("Parte", "Part"), L("Stato", "Status")],
            [L("Partitore 10 kV rev. 8", "10 kV divider rev. 8"), L("Ordinato a JLCPCB: 5 schede con montaggio SMD (PCBA Economic). Componenti a mano da Mouser/TME. Due schede servono i due alimentatori da 10 kV.",
                                                                    "Ordered from JLCPCB: 5 boards with SMD assembly (PCBA Economic). Hand-fitted parts from Mouser/TME. Two boards serve the two 10 kV supplies.")],
            [L("Partitore 30 kV rev. 3g", "30 kV divider rev. 3g"), L("File di produzione JLCPCB rev. 3g pronti (DRC senza errori, netlist verificata). R1 Ohmite MOX-5N, R6/R7, TSR 3-2490N, GDT e morsetti ordinati da Mouser. Da comprare: filo HV in silicone da 40 kV.",
                                                                      "JLCPCB production files rev. 3g ready (DRC clean, netlist verified). R1 Ohmite MOX-5N, R6/R7, TSR 3-2490N, GDT and terminals ordered from Mouser. Still to buy: 40 kV silicone HV wire.")],
            [L("Ordine Mouser", "Mouser order"), L("Effettuato l'8/12/2026, 84,83 €: componenti a mano per 2 × 10 kV e 1 × 30 kV, torrette e viti di nylon.", "Placed on 08/12/2026, €84.83: hand-fitted parts for 2 × 10 kV and 1 × 30 kV, nylon standoffs and screws.")],
            [L("Comando remoto dell'HV", "Remote HV control"), L("Studio fatto (proposta A consigliata, cap. 7.1); in attesa delle misure del potenziometro. Nessun PCB ancora.", "Study done (option A recommended, section 7.1); waiting for potentiometer measurements. No PCB yet.")],
            ["nanoHam 1.1, DFR1184, TEL0153, GigaDisplay", L("Hardware esistente di IZ0JNY; firmware di misura e regolazione da completare con i fattori k di taratura.", "Existing IZ0JNY hardware; measurement and regulation firmware to be completed with the calibration factors k.")],
            [L("Collaudo", "Testing"), L("Tutti i valori di questa relazione sono calcolati: le schede non sono ancora state provate al banco.", "All values in this report are calculated: the boards have not been bench-tested yet.")]], [44, 130]))
S.append(Paragraph(L("8.1 · Collaudo previsto", "8.1 · Planned tests"), h2))
S += B([L("Partitore senza R1: 12 V, 9 V su J6, buffer con tensione iniettata sul nodo DIV.", "Divider without R1: 12 V, 9 V on J6, buffer with a voltage injected on the DIV node."),
        L("Collegamento nanoHam e fibra: lettura a zero sul GigaDisplay.", "nanoHam and fiber connection: zero reading on the GigaDisplay."),
        L("Prima accensione HV a gradini, con sonda HV di riferimento: calcolo di k per ogni scheda.", "First HV power-up in steps with a reference HV probe: k computed for each board."),
        L("Misura del potenziometro degli alimentatori, scelta tra proposta A e B, progetto della scheda «pot remoto»; poi prova della regolazione e delle sicurezze.", "Measure the supplies' potentiometer, choose option A or B, design the «remote pot» board; then test regulation and safety functions.")])
S.append(Paragraph(L("8.2 · Documenti di dettaglio", "8.2 · Detailed documents"), h2))
S += B([L("HV_Divider_10kV_rev8_documentazione_DC-Lab_ordinato_5pz.pdf — partitore 10 kV (italiano).", "HV_Divider_10kV_rev8_documentazione_DC-Lab_ordinato_5pz.pdf — 10 kV divider (Italian)."),
        L("HV_Divider_30kV_rev3g_documentazione_DC-Lab.pdf — partitore 30 kV, con tutti i calcoli HV (italiano).", "HV_Divider_30kV_rev3g_documentazione_DC-Lab.pdf — 30 kV divider, with all HV calculations (Italian)."),
        L("File KiCad, gerber, BOM e CPL: repository IZ0JNY/HV-divider, branch claude/project-thread-9350za.", "KiCad, gerber, BOM and CPL files: repository IZ0JNY/HV-divider, branch claude/project-thread-9350za.")])

S.append(Paragraph(L("9 · Bibliografia", "9 · References"), h1))
refs = ["Ivan IZ0JNY, <i>nanoHam 1.1</i>: <link href='https://www.iz0jny.it/it/nanoham-it/' color='#1f3a5f'>https://www.iz0jny.it/it/nanoham-it/</link>",
        "DFRobot, <i>DFR1184 — 0–10 V ADC module (ADS1115)</i>: <link href='https://wiki.dfrobot.com/dfr1184/' color='#1f3a5f'>https://wiki.dfrobot.com/dfr1184/</link>",
        "DFRobot, <i>TEL0153</i> serial-to-fiber module, product documentation.",
        "Arduino, <i>GIGA R1 WiFi</i> and <i>GIGA Display Shield</i>, product documentation.",
        "Ohmite, <i>MOX Series high voltage resistors</i>, datasheet (MOX-5N-131007JE).",
        "Texas Instruments, <i>OPA197</i> (SBOS737) and <i>ADS1115</i> (SBAS444), datasheets.",
        "TRACO POWER, <i>TSR 3N Series</i>, datasheet (TSR 3-2490N).",
        "IPC-2221B, <i>Generic Standard on Printed Board Design</i>, table 6-1.",
        L("DC-Lab, documentazione delle schede HV_Divider_10kV rev. 8 e HV_Divider_30kV rev. 3g.", "DC-Lab, documentation of the HV_Divider_10kV rev. 8 and HV_Divider_30kV rev. 3g boards.")]
for i, r in enumerate(refs, 1):
    S.append(Paragraph("[%d] %s" % (i, r), ParagraphStyle("ref", parent=bodyL, fontSize=8.4, leading=11, leftIndent=16, firstLineIndent=-16, spaceAfter=3)))

doc = Doc(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
          title=L("Sistema HV isolato — relazione di progetto", "Isolated HV system — design report"), author="Ivan IZ0JNY · DC-Lab")
fr = Frame(18 * mm, 18 * mm, A4[0] - 36 * mm, A4[1] - 36 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", [fr], onPage=on_cover), PageTemplate("normal", [fr], onPage=on_page)])
doc.multiBuild(S)
print("ok", OUT)
