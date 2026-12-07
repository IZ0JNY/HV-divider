# -*- coding: utf-8 -*-
"""Professional project report (Italian) for HV_Divider_10kV rev8, DC-Lab style.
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

def block_diagram():
    W, H = 174 * mm, 92 * mm
    d = Drawing(W, H)
    def bx(x, y, w, h, t1, t2, col=NAVY, fill=colors.HexColor("#e9eef5")):
        d.add(Rect(x * mm, y * mm, w * mm, h * mm, rx=2 * mm, ry=2 * mm, strokeColor=col, fillColor=fill, strokeWidth=1.1))
        d.add(String((x + w / 2) * mm, (y + h / 2 + 1.3) * mm, t1, fontName="DVB", fontSize=7.6, fillColor=col, textAnchor="middle"))
        d.add(String((x + w / 2) * mm, (y + h / 2 - 3.2) * mm, t2, fontName="DV", fontSize=6.2, fillColor=GREY, textAnchor="middle"))
    def ar(x0, y0, x1, y1, col=colors.black, lab=None, lx=0, ly=1.2):
        d.add(Line(x0 * mm, y0 * mm, x1 * mm, y1 * mm, strokeColor=col, strokeWidth=0.9))
        import math
        a = math.atan2(y1 - y0, x1 - x0); L = 2.0; Wd = 1.0
        p = [x1, y1, x1 - L * math.cos(a) + Wd * math.sin(a), y1 - L * math.sin(a) - Wd * math.cos(a),
             x1 - L * math.cos(a) - Wd * math.sin(a), y1 - L * math.sin(a) + Wd * math.cos(a)]
        d.add(Polygon([v * mm for v in p], fillColor=col, strokeColor=col))
        if lab: d.add(String(((x0 + x1) / 2 + lx) * mm, ((y0 + y1) / 2 + ly) * mm, lab, fontName="DV", fontSize=5.8, fillColor=col, textAnchor="middle"))
    # HV side
    bx(0, 70, 32, 15, "Alimentatore HV", "0…10 kV, flottante", RED, colors.HexColor("#fdecee"))
    bx(44, 70, 36, 15, "A · Partitore", "R1 200 MΩ / R2 200 kΩ", NAVY)
    bx(92, 70, 36, 15, "B · Protezione", "F1 GDT, R4, D1, C1", NAVY)
    bx(138, 70, 36, 15, "C · Buffer U1", "OPA197, G = 1 / 2", NAVY)
    ar(32, 80, 44, 80, RED, "HV+ J1"); ar(44, 74.5, 32, 74.5, colors.black, "HV− J5", 0, -2.8)
    ar(80, 77.5, 92, 77.5, colors.black, "DIV"); ar(128, 77.5, 138, 77.5, colors.black, "VPROT")
    bx(138, 44, 36, 15, "J2 → ADC DFR1184", "0–10 V, R5 100 Ω", BLUE, colors.HexColor("#eaf1fb"))
    ar(156, 70, 156, 59, colors.black, "OUT", 4, 0)
    bx(138, 18, 36, 15, "Display", "via fibra ottica", BLUE, colors.HexColor("#eaf1fb"))
    ar(156, 44, 156, 33, BLUE, "fibra", 4, 0)
    # supply
    bx(0, 30, 32, 15, "Alim. 12 V", "esterna, flottante, ≥ 3 A", NAVY, colors.HexColor("#f2f2f2"))
    bx(44, 30, 36, 15, "D · Ingresso 12 V", "J3, F2 4 A, D2 SS54", NAVY)
    ar(32, 37.5, 44, 37.5, colors.black, "J3")
    ar(80, 41, 104, 70, colors.black, "+12 V (U1)", -7, 1)
    bx(92, 30, 36, 15, "E · DC-DC U2", "TRACO TSR 3-2490N", NAVY)
    ar(80, 35, 92, 35, colors.black, "+12 V")
    bx(92, 4, 36, 15, "J6 · 9 V 3 A", "0 V = GND (non isolata)", GREEN, colors.HexColor("#e8f5ec"))
    ar(110, 30, 110, 19, GREEN, "9 V", 6, 0)
    d.add(String(0, 63 * mm, "lato HV (sopra la fessura S2)", fontName="DVI", fontSize=6.3, fillColor=RED))
    d.add(Line(0, 66.5 * mm, 132 * mm, 66.5 * mm, strokeColor=RED, strokeDashArray=[3, 2], strokeWidth=0.6))
    return d

S = []
# ------------------------------------------------------------------ cover
S.append(NextPageTemplate("normal")); S.append(Spacer(1, 88 * mm))
cred = Table([[Paragraph("<b>Progetto, schema e PCB</b><br/>Ivan <b>IZ0JNY</b>", bodyL),
               Paragraph("<b>Gruppo</b><br/>DC-Lab", bodyL),
               Paragraph("<b>Produzione</b><br/>JLCPCB (PCB + montaggio)", bodyL)]], colWidths=[62 * mm, 50 * mm, 62 * mm])
cred.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.0, NAVY), ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
                          ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f4f6f9")), ("TOPPADDING", (0, 0), (-1, -1), 5),
                          ("LEFTPADDING", (0, 0), (-1, -1), 7)]))
S += [cred, Spacer(1, 4 * mm)]
S.append(T([["Documento", "Dati"],
            ["Progetto di riferimento", "KiCad 7 «HV_Divider_10kV», rev. 8 — repository IZ0JNY/HV-divider, branch claude/project-thread-9350za"],
            ["Revisione del documento", "1.0 — 07/12/2026"],
            ["Stato del progetto", "Schema e PCB verificati: DRC senza errori, netlist dello schema identica al PCB. Ordine JLCPCB in corso. <b>Valori calcolati, non ancora provati al banco.</b>"],
            ["Quantità", "5 schede assemblate ordinate a JLCPCB; 2 in uso, una per ciascun alimentatore da 10 kV"],
            ["Lingua", "Italiano"]], [45, 129]))
S.append(Spacer(1, 4 * mm))
def kpi(v, l): return [Paragraph("<b>%s</b>" % v, ParagraphStyle("k", fontName="DVB", fontSize=10.5, leading=13, textColor=NAVY)), Paragraph(l, small)]
k = Table([[kpi("10 kV", "ingresso max HV+"), kpi("1001 : 1", "partitore R1/R2"), kpi("0–10 V", "uscita (G = 1 o 2)"),
            kpi("50 µA", "corrente a 10 kV"), kpi("9 V 3 A", "uscita per altra scheda")]], colWidths=[34.8 * mm] * 5)
k.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.0, NAVY), ("INNERGRID", (0, 0), (-1, -1), 0.4, GRID),
                       ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
S += [k, Spacer(1, 3 * mm)]
if os.path.exists(os.path.join(IMG, "cover_3d.png")):
    from PIL import Image as _PI
    _w, _h = _PI.open(os.path.join(IMG, "cover_3d.png")).size
    _W = 70 * mm; _ci = Image(os.path.join(IMG, "cover_3d.png"), _W, _W * _h / _w)
    _ct = Table([[_ci]], colWidths=[174 * mm]); _ct.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    S += [_ct, Paragraph("Vista 3D JLCPCB della scheda rev. 8", cap)]
S.append(P("<b>In sintesi.</b> Questa scheda misura la tensione di un alimentatore da 10 kV con un partitore a due soli "
           "resistori (200 MΩ 5 W 15 kV e 200 kΩ 2 W, rapporto 1001 : 1) e la porta a un livello 0–10 V adatto al modulo ADC "
           "DFRobot DFR1184. Un buffer OPA197 rende la lettura indipendente dall'impedenza dell'ADC e permette di scegliere la "
           "scala con due resistori saldati a mano: G = 1 (10 V = 10 kV) oppure G = 2 (10 V = 5 kV). Il nodo del partitore è "
           "protetto da uno spinterometro a gas, da una resistenza serie e da un clamp a bassa perdita. Dalla stessa "
           "alimentazione 12 V un modulo DC-DC genera un'uscita <b>9 V 3 A</b> (non isolata, 0 V = GND) per alimentare un'altra scheda."))
S.append(NextPageTemplate("normal")); S.append(PageBreak())
# ------------------------------------------------------------------ TOC
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle("t0", fontName="DV", fontSize=9.5, leading=15, leftIndent=4),
                   ParagraphStyle("t1", fontName="DV", fontSize=8.3, leading=12, leftIndent=18, textColor=GREY)]
toc.dotsMinLevel = 0
S += [Paragraph("Indice", ParagraphStyle("ix", parent=h1, spaceAfter=10)), toc, PageBreak()]

# ------------------------------------------------------------------ 1 specs
S.append(Paragraph("1 · Specifiche tecniche", h1))
S.append(P("La scheda si collega ai morsetti di uscita di un alimentatore da 10 kV (HV+ e ritorno HV−) e fornisce una tensione "
           "0–10 V proporzionale, riferita al ritorno HV, al modulo ADC DFR1184. È interamente analogica: nessun firmware. "
           "Due schede identiche servono i due alimentatori."))
S.append(P("Le distanze di isolamento rispettano IPC-2221B per scheda <b>non verniciata</b> (≥ 50 mm a 10 kV), grazie a fessure "
           "fresate e a una disposizione che tiene la zona HV lontana da tutta l'elettronica. Il documento raccoglie le specifiche, "
           "lo schema, la storia delle scelte, la descrizione dei blocchi, l'isolamento, il montaggio, il collaudo, la taratura, "
           "il manuale d'uso, la distinta materiali e la bibliografia."))

S.append(T([["Parametro", "Valore", "Note"],
            ["Ingresso HV", "0…10 kV DC tra J1 (HV+) e J5 (HV−)", "Piazzole a saldare Ø 8 mm con foro 1,8 mm e fori per fascetta. HV− = massa GND della scheda."],
            ["Partitore", "R1 200 MΩ 5 W 15 kV + R2 200 kΩ 2 W", "Rapporto (R1+R2)/R2 = 1001 : 1. 10 kV → 9,99 V sul nodo DIV."],
            ["Corrente nel partitore", "50 µA a 10 kV", "Carico trascurabile per l'alimentatore."],
            ["Potenza su R1 / R2", "0,50 W / 0,5 mW a 10 kV", "R1 al 10 % della potenza e al 67 % della tensione nominale."],
            ["Uscita (J2)", "0–10 V, riferita a GND", "G = 1: 10 V = 10 kV. G = 2: 10 V = 5 kV. Serie 100 Ω (R5)."],
            ["Scelta della scala", "R6 / R7 0805 saldate a mano", "G = 1: R6 = 0 Ω, R7 non montata. G = 2: R6 = R7 = 10 kΩ 0,1 %."],
            ["Saturazione uscita", "≈ 11 V", "Oltre fondo scala l'uscita si ferma vicino alla tensione di alimentazione di U1."],
            ["Banda passante", "≈ 75 Hz (τ ≈ 2,1 ms)", "Filtro (R2 + R4) · C1 = 210 kΩ · 10 nF."],
            ["Precisione prima della taratura", "± 5–6 %", "Dominata dalle tolleranze di R1 e R2. Si annulla con la taratura (cap. 9)."],
            ["Alimentazione (J3)", "12 V DC (11–13 V), flottante", "Almeno 3 A se si usa l'uscita 9 V. Fusibile F2 4 A, D2 contro l'inversione."],
            ["Consumo", "≈ 5 mA senza carico su J6", "≈ 2,6 A a 11,5 V con 9 V × 3 A su J6 (rendimento 93 %)."],
            ["Uscita 9 V (J6)", "9 V ±2 %, 3 A max", "Regolatore switching TRACO TSR 3-2490N, non isolato (0 V = GND), protetto da corto circuito."],
            ["Isolamento HV", "≥ 50 mm superficiale, scheda non verniciata", "IPC-2221B tab. 6-1, colonna B2 (0,005 mm/V). Fessure fresate."],
            ["Circuito stampato", "130 × 130 mm, 2 strati, FR-4 1,6 mm, 1 oz", "4 fori Ø 4,3 mm agli angoli (interasse 121 × 121 mm) per torrette isolanti."],
            ["Tecnologia", "SMD (JLC) + THT a mano", "JLC monta solo gli SMD (PCBA Economic). A mano: modulo U2, resistori HV, GDT, R6/R7, morsetti."],
            ["Segnalazioni", "LED rosso PWR (D3)", "Acceso con 12 V presenti, ≈ 2 mA."]], [37, 52, 85]))
S.append(Paragraph("1.1 · Protezioni implementate", h2))
S.append(P("Ogni protezione agisce in modo passivo e automatico. La colonna «Verifica» rimanda alla prova del capitolo 9."))
S.append(T([["Protezione", "Soglia / condizione", "Come agisce", "Componenti", "Verifica"],
            ["Sovratensione sul nodo DIV", "≈ 90 V", "Se R1 cede o c'è una scarica, il GDT innesca e chiude il nodo DIV verso GND. La corrente la limita l'alimentatore HV.", "F1", "9.3"],
            ["Ingresso dell'operazionale", "> 12,3 V o < −0,3 V", "R4 limita la corrente; i diodi BAV199 (perdita dell'ordine dei pA) scaricano verso +12 V e GND.", "R4, D1", "9.2"],
            ["Disturbi e transitori veloci", "—", "C1 C0G filtra il nodo protetto.", "C1", "—"],
            ["Corto sull'uscita J2", "uscita a GND", "R5 100 Ω limita la corrente; l'OPA197 è protetto internamente.", "R5, U1", "9.2"],
            ["Inversione di polarità 12 V", "+ e − scambiati", "D2 SS54 in serie non conduce: la scheda resta spenta.", "D2", "9.1"],
            ["Sovracorrente / corto 12 V", "> 4 A (ritardato)", "Il fusibile F2 si apre.", "F2", "—"],
            ["Corto o sovraccarico su J6", "> 3 A", "U2 limita la corrente (≈ 240 %) e riparte da solo quando il corto è rimosso.", "U2", "9.1"],
            ["Esclusione del buffer", "U1 non montato", "Il ponticello JP1 (normalmente aperto) collega il nodo protetto direttamente all'uscita.", "JP1", "—"]],
           [30, 24, 76, 20, 24 - 0]))
S.append(box("Attenzione", ["Tutti i valori di questo documento sono <b>calcolati</b> dallo schema e dai datasheet. Le schede non sono ancora state provate: "
                            "le prime misure (capitolo 9) servono proprio a confermarli.",
                            "<b>Alta tensione: pericolo di morte.</b> Lavorare sempre ad alimentatore spento e scaricato. Collegare HV− a J5 prima di dare tensione."]))
S.append(CondPageBreak(150 * mm))
# ------------------------------------------------------------------ 2 schematic
S.append(Paragraph("2 · Schema elettrico", h1))
S.append(P("Lo schema è disegnato in KiCad 7 con tutte le connessioni come fili (nessuna etichetta di rete), su richiesta del progettista. "
           "In alto a sinistra la parte HV (J1, R1, R2, J5), al centro la protezione e il buffer, in basso l'alimentazione 12 V, "
           "a destra il convertitore 9 V."))
S.append(img("sch_full.png", 174, "Figura 2.1 — Schema elettrico completo HV_Divider_10kV rev. 8 (foglio unico A4)."))
S.append(PageBreak())
# ------------------------------------------------------------------ 3 history
S.append(Paragraph("3 · Come ci siamo arrivati: scelte e revisioni", h1))
S.append(P("Il progetto è nato il 7 dicembre 2026 e in una giornata è passato per diverse revisioni, ognuna guidata da un requisito "
           "preciso del progettista. Le scelte principali sono riassunte qui, con il motivo di ciascuna."))
S.append(Paragraph("3.1 · Requisiti iniziali", h2))
S.append(P("La richiesta iniziale era una famiglia di partitori per un alimentatore da 30 kV e tre da 10 kV, usando i resistori HV già "
           "in magazzino (vetro-glassa assiali, tipo HVR80A). Per i 10 kV il vincolo era usare <b>esattamente due resistori</b>, senza serie "
           "o paralleli. Con il magazzino disponibile solo due partitori da 10 kV erano realizzabili: 200 MΩ 5 W (15 kV) come ramo alto e "
           "200 kΩ come ramo basso. Il 30 kV e il terzo 10 kV sono stati rimandati a quando arriveranno i resistori nuovi (capitolo 10.3)."))
S.append(P("Si è scartato l'uso dei resistori vetro-glassa piccoli (2 W, 18 × 8 mm) come ramo alto: dalle tabelle dei produttori cinesi "
           "reggono solo 1,5–3 kV. Vanno bene come ramo basso, dove vedono al massimo pochi volt (90 V in caso di guasto)."))
S.append(Paragraph("3.2 · Interfaccia, alimentazione e protezione", h2))
S += (B(["<b>ADC:</b> l'uscita va al modulo DFRobot DFR1184 (ADS1115, ingresso 0–10 V, circa 1 MΩ). Collegato direttamente in parallelo a R2 "
            "ridurrebbe il rapporto di circa il 17 %, in modo diverso da modulo a modulo: da qui il <b>buffer OPA197</b> su ogni scheda.",
            "<b>Alimentazione:</b> la prima idea era un DC-DC isolato a bordo per alimentare il buffer. È stata sostituita da una 12 V esterna, "
            "la stessa del modulo ADC: l'isolamento verso l'utente lo dà già la fibra ottica tra ADC e display.",
            "<b>Protezione del nodo DIV:</b> il primo schema usava un TVS SMBJ12CA; è stato sostituito dal clamp BAV199, che ha perdite di pA invece "
            "di µA e quindi non altera il partitore. Restano il GDT 90 V e la resistenza serie 10 kΩ."]))
S.append(Paragraph("3.3 · Meccanica e sicurezza dei terminali HV", h2))
S += (B(["Prima versione con ingresso e uscita HV passante (HV IN / HV OUT); poi, su richiesta, <b>HV+ e ritorno HV−</b> sullo stesso lato.",
            "Gli occhielli M3 per capocorda sono stati sostituiti da <b>piazzole a saldare</b>: nessun bullone metallico passante vicino all'HV. "
            "Due fori accanto a ogni piazzola permettono di fissare il cavo con una fascetta.",
            "Fori di fissaggio a rettangolo ai 4 angoli, per torrette di plastica.",
            "<b>Nessuna vernice protettiva:</b> la scheda è stata ingrandita finché tutte le distanze HV hanno superato i 50 mm richiesti da "
            "IPC-2221B per circuiti non rivestiti a 10 kV."]))
S.append(Paragraph("3.4 · Scala dell'uscita: guadagno invece di cambiare R2", h2))
S.append(P("Il progettista voleva 10 V a fondo scala su ogni scheda. Invece di usare valori diversi di R2 (100 kΩ o 200 kΩ), che avrebbero "
           "dato rapporti diversi e due distinte, il partitore è <b>uguale su tutte le schede</b> (200 MΩ / 200 kΩ) e la scala si sceglie con il "
           "guadagno del buffer: ×1 per 10 V a 10 kV, ×2 per 10 V a 5 kV. R6 e R7 sono saldate a mano, così la stessa distinta JLC vale per tutte."))
S.append(Paragraph("3.5 · Uscita 9 V (rev. 7 e rev. 8)", h2))
S.append(P("In un secondo momento è stata aggiunta un'uscita a 9 V 2,5 A, galvanicamente isolata, per alimentare un'altra scheda dalla stessa "
           "12 V. Si è scelto un modulo pronto da LCSC che JLCPCB può montare (THT), invece di un alimentatore da progettare. La scheda è "
           "passata da 130 × 90 a 130 × 130 mm. In rev. 7b l'avviso «HIGH-VOLTAGE 10 kV» è stato ingrandito, con il simbolo del fulmine, tra i due terminali HV. "
           "In <b>rev. 8</b> il modulo isolato è stato sostituito da un <b>TRACO TSR 3-2490N</b> (9 V 3 A, non isolato) acquistato da TME e saldato a mano: "
           "per l'altra scheda l'isolamento non serve, il modulo è molto più piccolo ed economico, e JLC monta solo gli SMD (PCBA Economic)."))
S.append(Paragraph("3.6 · Tabella delle revisioni", h2))
S.append(T([["Rev.", "Modifica principale", "Motivo"],
            ["1–2", "Partitore 200 MΩ + 200 kΩ, buffer OPA197, GDT + clamp; HV IN / OUT passante; solo resistori ≤ 5 W", "Vincoli di magazzino e del DFR1184"],
            ["3", "Scala con il guadagno (×1 / ×2); scheda compattata, elettronica sotto la fila HV dietro una fessura", "10 V a fondo scala su ogni scheda"],
            ["4", "HV+ e HV− sullo stesso lato frontale", "Collegamento all'alimentatore"],
            ["5 / 5b", "Piazzole a saldare con fori per fascetta; 4 fori di fissaggio agli angoli; file JLC solo SMD", "Sicurezza: niente bulloni HV"],
            ["6", "Serigrafia in inglese; HV− speculare a HV+; passo resistori +5 mm; nessuna vernice → 130 × 90 mm; LED di accensione", "Distanze IPC-2221B B2"],
            ["6b", "R2 sempre 200 kΩ; tabelle R1/R2 e guadagno su serigrafia e schema", "Una sola distinta"],
            ["7", "Uscita 9 V 2,5 A isolata (U2), F2 4 A, D2 SS54; scheda 130 × 130 mm", "Alimentare un'altra scheda"],
            ["7b", "Avviso HV grande con fulmine tra HV+ e HV−", "Sicurezza"],
            ["7c / 7d", "Morsetti J2, J3, J6 montati da JLC (WJ500V-5.08-2P, C8465, a magazzino JLC)", "Montaggio completo da JLC"],
            ["7e", "Morsetti J2, J3, J6 tolti dal montaggio JLC: si saldano a mano (passo 5,08 mm, ingresso fili verso il bordo)", "JLC li orientava verso l'interno"],
            ["7f", "U2 tolto dal montaggio JLC; JLC monta solo SMD (Economic)", "Modulo da TME"],
            ["8", "U2 = TRACO TSR 3-2490N (SIP-3, 9 V 3 A, non isolato); uscita J6 riferita a GND, piano 0V_ISO eliminato", "Isolamento non necessario, modulo TRACO da TME"]], [14, 106, 54]))
S.append(CondPageBreak(120 * mm))
# ------------------------------------------------------------------ 4 architecture
S.append(Paragraph("4 · Architettura e schema a blocchi", h1))
S.append(P("Il segnale percorre la catena alimentatore HV → partitore → protezione → buffer → ADC → fibra → display. L'alimentazione 12 V "
           "arriva da un alimentatore esterno flottante e serve sia il buffer sia il convertitore 9 V. Tutta la parte a bassa tensione "
           "è riferita al ritorno HV− (GND della scheda), compresa l'uscita J6."))
S.append(block_diagram())
S.append(Paragraph("Figura 4.1 — Schema a blocchi. In rosso il lato ad alta tensione, in verde l'uscita 9 V.", cap))
S.append(Paragraph("Riferimenti di massa", h2))
S.append(T([["Rete", "Collegata a", "Note"],
            ["GND", "HV− (J5), J2 pin 2, J3 pin 1, U2 pin 2, J6 pin 2", "È il ritorno dell'alimentatore HV. <b>Non va collegata a terra</b>: si perderebbe l'isolamento galvanico dell'impianto."],
            ["+12 V", "dopo F2 e D2: U1, LED, ingresso U2", "Da alimentatore esterno flottante (lo stesso del DFR1184)."],
            ["+9V", "U2 pin 3, C5–C7, J6 pin 1", "Uscita del regolatore U2, riferita a GND."]],
           [30, 60, 84]))
# ------------------------------------------------------------------ 5 blocks
S.append(PageBreak())
S.append(Paragraph("5 · Descrizione dettagliata dei blocchi", h1))
S.append(P("Ogni blocco è mostrato con il ritaglio dello schema KiCad. I riferimenti (Rx, Cx, Ux) sono quelli dello schema; le tensioni sono calcolate."))
S.append(Paragraph("5.1 · Blocco A — Ingresso HV e partitore", h2))
S.append(img("blkA.png", 120, "Blocco A: J1, R1, R2, J5 (e F1 a destra)."))
S.append(P("L'alta tensione entra da <b>J1</b> e attraversa <b>R1</b> (200 MΩ) verso il nodo DIV; <b>R2</b> (200 kΩ) chiude verso il ritorno "
           "<b>J5</b>. Il rapporto è (R1 + R2) / R2 = 1001: 10 kV diventano 9,99 V. La corrente è 50 µA e la potenza su R1 0,5 W."))
S.append(T([["Resistore", "Tipo e corpo", "Valori nominali", "Uso a 10 kV", "Margine"],
            ["R1 (ramo alto)", "Vetro-glassa assiale tipo HVR80A, 51 × 9 mm, passo 63 mm", "200 MΩ, 5 W, 15 kV", "0,50 W, ≈ 9,99 kV", "10 % potenza, 67 % tensione"],
            ["R2 (ramo basso)", "Vetro-glassa assiale, 18 × 8 mm, passo 29 mm", "200 kΩ, 2 W", "0,5 mW, 9,99 V (90 V max in guasto)", "trascurabile"]],
           [24, 52, 32, 36, 30]))
S.append(P("R1 lavora freddo: il riscaldamento minimo limita la deriva termica del rapporto. Sotto il corpo di R1 c'è una fessura fresata "
           "(2 × 48,5 mm) che elimina il percorso superficiale dove si accumulano polvere e flussante. Il passo dei fori è 5 mm più lungo del "
           "corpo per piegare i reofori senza stressare le terminazioni. Sulla serigrafia sono indicati i valori: «R1: 200MΩ 5W 15kV», «R2: 200kΩ 2W»."))
S.append(box("Due schede, un solo magazzino", "In magazzino c'è un solo 200 kΩ 2 W: per la seconda scheda ne serve <b>un altro</b> (capitolo 10.3).", "note"))
S.append(Paragraph("5.2 · Blocco B — Protezione del nodo e buffer", h2))
S.append(img("blkB.png", 140, "Blocco B: R4, D1, C1, U1, R5, R6, R7, JP1."))
S += (B(["<b>F1 GDT 90 V</b> (SL1002A090, 2 elettrodi): se R1 si guasta o c'è una scarica, il nodo DIV non può superare circa 90 V. R2 regge "
            "comodamente 90 V (40 mW).",
            "<b>R4 10 kΩ + D1 BAV199</b>: limitano l'ingresso dell'operazionale tra −0,3 V e +12,3 V. Il BAV199 ha perdite di pochi pA, quindi non carica R2.",
            "<b>C1 10 nF C0G</b>: con R2 + R4 forma un filtro con τ ≈ 2,1 ms (≈ 75 Hz), sufficiente per una misura di tensione continua.",
            "<b>U1 OPA197</b>: rail-to-rail ingresso e uscita, corrente di polarizzazione ≈ 5 pA, alimentazione fino a 36 V. Montato non invertente: "
            "G = 1 + R6/R7.",
            "<b>R5 100 Ω</b> disaccoppia l'uscita dal cavo e dall'ingresso dell'ADC.",
            "<b>JP1</b> (aperto): collega il nodo protetto direttamente a J2, solo se si decide di non montare U1."]))
S.append(T([["Guadagno", "R6 (Rf)", "R7 (Rg)", "Fondo scala", "Uso"],
            ["G = 1", "0 Ω (o ponticello)", "non montata", "10 V = 10 kV", "Alimentatore da 10 kV a piena scala"],
            ["G = 2", "10 kΩ 0,1 %", "10 kΩ 0,1 %", "10 V = 5 kV", "Più risoluzione fino a 5 kV"]], [22, 32, 28, 30, 62]))
S.append(box("R6 va SEMPRE montata", "Per G = 1 R6 = 0 Ω. Se R6 resta vuota l'operazionale non ha retroazione e l'uscita va in saturazione (≈ 11 V "
             "fissi, qualunque sia la tensione HV). R7 invece si monta solo per G = 2. Promemoria sulla serigrafia accanto a R6: «R6 ALWAYS FITTED, 0Ω G=1, 10kΩ G=2»."))
S.append(Paragraph("5.3 · Blocco C — Ingresso 12 V e segnalazione", h2))
S.append(img("blkC.png", 130, "Blocco C: J3, F2, D2, C2, C3, R8, D3."))
S.append(P("I 12 V entrano da <b>J3</b> (pin 1 GND, pin 2 +12 V), passano per il fusibile <b>F2</b> (4 A ritardato, 1206) e per il diodo "
           "Schottky <b>D2 SS54</b> (5 A), che protegge dall'inversione di polarità. Con 2,6 A la caduta su D2 è circa 0,5 V (≈ 1,3 W, contenitore SMC "
           "su rame). C2 e C3 filtrano l'alimentazione di U1; R8 e il LED rosso D3 segnalano la presenza dei 12 V. A U1 arrivano circa 11,5 V: "
           "10 V in uscita ci stanno con margine."))
S.append(box("Alimentatore 12 V", "Deve essere <b>flottante</b> (non riferito a terra) e dare <b>almeno 3 A</b> se si usa l'uscita 9 V. "
             "La massa della scheda è il ritorno HV: non collegarla a terra.", "note"))
S.append(Paragraph("5.4 · Blocco D — Convertitore 9 V (U2)", h2))
S.append(img("blkD.png", 140, "Blocco D: U2, C4, C5, C6, C7, J6."))
S.append(P("<b>U2 TRACO TSR 3-2490N</b> [4] (acquisto: <link href='https://www.tme.eu/it/details/tsr3-2490n/convertitori-dc-dc/traco-power/tsr-3-2490n/' color='#1f3a5f'><u>TME</u></link> [5]) è un regolatore switching a 3 pin (SIP-3, 14 × 7,6 × 10,2 mm, compatibile TO-220), non isolato. "
           "Accetta 11–36 V e fornisce 9 V ±2 % fino a 3 A, con rendimento del 93 %, protezione continua da corto circuito con ripartenza automatica "
           "e limitazione di corrente al 240 % circa. Ha già il condensatore d'ingresso interno: C4 (100 µF) resta come serbatoio vicino al modulo. "
           "C5 + C6 (200 µF) e C7 (1 µF) filtrano l'uscita (il datasheet specifica il ripple con 10 µF) e restano sotto i 620 µF di carico capacitivo massimo."))
S.append(T([["Pin U2", "Funzione", "Collegamento"],
            ["1", "+Vin", "+12 V (dopo D2), C4"], ["2", "Ground", "GND della scheda, J6 pin 2"], ["3", "+Vout", "+9V → C5, C6, C7, J6 pin 1"]], [20, 30, 124]))
S.append(box("Tensione d'ingresso", ["Il TSR 3-2490N vuole almeno <b>11 V</b>. Con 12 V sul morsetto J3, D2 (SS54) fa cadere circa 0,45–0,5 V a 2,6 A, "
                                    "quindi al modulo arrivano circa 11,5 V: va bene ma con poco margine. Meglio un alimentatore da <b>12–13 V, almeno 3 A</b>, "
                                    "con cavi corti e non troppo sottili. Il buffer U1 funziona bene anche a 13 V (OPA197 fino a 36 V)."]))
S.append(P("Con 9 V × 3 A = 27 W in uscita il modulo assorbe circa 2,5–2,6 A da 11,5 V. Le piste di potenza sono larghe 1,2–1,5 mm e il "
           "passaggio tra gli strati usa due via da 0,6 mm. Il fusibile F2 (4 A ritardato) protegge cavi e scheda; il datasheet indica 7 A rapido "
           "solo come valore massimo per il modulo."))
S.append(Paragraph("5.5 · Interfacce e connettori", h2))
S.append(T([["Rif.", "Tipo", "Pin", "Funzione"],
            ["J1", "Piazzola HV Ø 8 mm, foro 1,8 mm", "1", "HV+ dall'alimentatore (max 10 kV)"],
            ["J5", "Piazzola HV Ø 8 mm, foro 1,8 mm", "1", "HV− (ritorno) = GND della scheda"],
            ["J2", "Morsetto a vite 5,08 mm, 2 poli", "1 OUT · 2 GND", "Uscita 0–10 V verso il DFR1184"],
            ["J3", "Morsetto a vite 5,08 mm, 2 poli", "1 GND · 2 +12 V", "Alimentazione 12 V flottante, ≥ 3 A"],
            ["J6", "Morsetto a vite 5,08 mm, 2 poli", "1 +9 V · 2 GND", "Uscita 9 V 3 A per un'altra scheda"]], [12, 52, 30, 80]))
S += (B(["<b>DFRobot DFR1184:</b> convertitore ADS1115 a 16 bit con ingresso 0–10 V. Il buffer lo pilota a bassa impedenza, quindi la lettura "
            "non dipende dal suo ingresso (circa 1 MΩ). OUT e GND di J2 vanno all'ingresso analogico e alla massa del modulo.",
            "<b>Display:</b> collegato all'ADC tramite fibra ottica, che separa galvanicamente l'utente dal potenziale del ritorno HV.",
            "<b>Altra scheda:</b> riceve i 9 V da J6; il suo 0 V coincide con GND, cioè con il ritorno HV−."]))
# ------------------------------------------------------------------ 6 insulation
S.append(PageBreak())
S.append(Paragraph("6 · Isolamento: distanze, fessure e zone di rame", h1))
S.append(P("Riferimento: IPC-2221B, tabella 6-1. Per conduttori esterni senza rivestimento (colonna B2) servono 0,005 mm/V oltre 500 V: "
           "<b>almeno 50 mm a 10 kV</b>. Con vernice protettiva (colonna A5) basterebbero circa 31 mm, ma il progettista ha scelto di non verniciare: "
           "tutte le distanze sono quindi dimensionate per la colonna B2."))
S.append(T([["Percorso", "In aria", "Sulla superficie", "Esito"],
            ["HV (J1, R1 pin 1) ↔ nodo DIV (R1 pin 2)", "≈ 54 mm", "≈ 55 mm (fessura sotto R1)", "OK B2"],
            ["HV ↔ zona di controllo (GND, elettronica)", "≥ 52 mm", "≥ 60 mm (attorno alla fessura S2)", "OK B2"],
            ["HV+ (J1) ↔ HV− (J5)", "≈ 90 mm", "≈ 90 mm", "OK B2"],
            ["HV+ (J1) ↔ modulo U2 / J6", "≥ 85 / 131 mm", "≥ 85 mm", "OK B2"],
            ["HV+ (J1) ↔ foro H1 (torretta di plastica)", "≈ 7,9 mm", "+ altezza della torretta", "nylon ≥ 20–25 mm"],
            ["Nodo DIV (R2/F1) ↔ zona di controllo", "≥ 9,5 mm", "≥ 29 mm", "OK (max 90 V)"]], [62, 26, 50, 36]))
S += (B(["<b>Fessura S2</b> (2 × 112 mm) per quasi tutta la larghezza: separa la fila HV e il partitore dall'elettronica. DIV e la GND di R2/F1 "
            "passano dal ponte a destra.",
            "<b>Fessura sotto R1</b> (2 × 48,5 mm): toglie il percorso superficiale sotto il corpo del resistore.",
            "<b>Rame GND solo nella zona di controllo</b>; sotto la zona HV non c'è rame (scritta «NO COPPER: HV ISOLATION ZONE»).",
            "<b>Piazzole HV grandi e rotonde</b> (Ø 8 mm per il filo, Ø 3,5 mm per R1) e piste da 2,5 mm: meno campo sui bordi e meno effetto corona.",
            "<b>Regole DRC nel progetto</b> (<i>.kicad_dru</i>): rete HV a ≥ 20 mm da qualunque altro rame, fori di fissaggio a ≥ 6 mm.",
            "<b>Avviso</b> «HIGH-VOLTAGE 10 kV» grande, con triangolo e fulmine (stile ISO 7010 W012), tra HV+ e HV−."]))
S.append(box("Messa a terra e ritorno HV", ["HV− (GND della scheda) <b>non</b> va collegato a terra: l'impianto deve restare galvanicamente isolato. Anche "
                                            "l'alimentatore 12 V deve essere flottante.",
                                            "Il filo di ritorno HV− va <b>saldato e fissato con la fascetta</b>: se si staccasse, la massa della scheda potrebbe "
                                            "salire verso l'alta tensione, e tutta l'elettronica (uscita 9 V e scheda collegata a J6 comprese) sarebbe a rischio."]))
# ------------------------------------------------------------------ 7 PCB
S.append(PageBreak())
S.append(Paragraph("7 · Circuito stampato", h1))
S.append(P("Scheda 130 × 130 mm a 2 strati. In alto la fila HV (J1, R1, R2, F1), poi la fessura S2. A destra l'elettronica di controllo con i "
           "morsetti J3 (12 V) e J2 (verso l'ADC) sul bordo opposto all'ingresso HV. In basso il regolatore 9 V U2 con il morsetto J6. A sinistra, "
           "tra i due terminali HV, l'avviso di alta tensione e i riquadri di serigrafia per annotare a pennarello i valori montati e il rapporto."))
S.append(img("pcb.png", 150, "Figura 7.1 — PCB rev. 8: rame top (rosso), rame bottom (blu), serigrafia e contorno. Non si vedono i fori non metallizzati."))
S.append(Paragraph("Serigrafia", h2))
S += (B(["Tabella <i>HV DIVIDER (1001 : 1)</i> con R1 e R2; tabella <i>OUTPUT RATIO SET BY R6/R7</i> con G = 1 e G = 2.",
            "Riquadro «THIS BOARD: R6 = ___ R7 = ___ G = ___» e «RATIO 1 : ___ 10 V = ___ kV» da compilare a pennarello.",
            "Nomi dei morsetti e polarità di ogni pin (J2, J3, J6), «3 A MIN» accanto ai 12 V, «9 V 3 A OUT» accanto a J6.",
            "Sul lato bottom: «IZ0JNY HV_Divider_10kV rev8»."]))
jl = sorted(glob.glob(os.path.join(IMG, "jlc_*.png")) + glob.glob(os.path.join(IMG, "jlc_*.jpg")))
S.append(CondPageBreak(110 * mm)); S.append(Paragraph("7.1 · Ordine JLCPCB: rendering e dettagli", h2))
if jl:
    for i, f in enumerate(jl, 1):
        cap_ = {"jlc_2_rev8_3d.png": "vista 3D in prospettiva della rev. 8 assemblata da JLCPCB", "jlc_1_rev8_assembly.png": "anteprima 3D del montaggio JLCPCB della rev. 8 (solo SMD, PCBA Economic): polarità di U1, D1, D2, D3 e C4–C6 verificate", "jlc_0_rev8_top.png": "rendering JLCPCB della rev. 8 (lato top): U2 TSR 3-2490N, morsetti e componenti HV si montano a mano", "jlc_1_top.png": "rendering del PCB nudo (lato top)", "jlc_2_top_hasl.png": "rendering con finitura HASL", "jlc_3_assembly.png": "dettaglio dell'anteprima 3D della rev. 7d, con il vecchio modulo isolato (in rev. 8 U2 è il TSR 3-2490N, morsetti e U2 si saldano a mano)", "jlc_0_assembly_full.png": "anteprima 3D della rev. 7d, con il vecchio modulo isolato URB (sostituito in rev. 8)"}
        S.append(img(os.path.basename(f), 160, "Figura 7.%d — Ordine JLCPCB, %s." % (i + 1, cap_.get(os.path.basename(f), "dettaglio")), maxh_mm=88))
else:
    S.append(placeholder("Rendering JLCPCB (lato top)", "Spazio riservato: immagine dall'ordine JLCPCB, in arrivo"))
    S.append(Spacer(1, 4))
    S.append(placeholder("Riepilogo ordine e anteprima montaggio", "Spazio riservato: snapshot dell'ordine JLCPCB, in arrivo", 45))
S.append(Paragraph("Opzioni d'ordine", h2))
S.append(T([["Voce", "Scelta"],
            ["PCB", "2 strati, FR-4, 1,6 mm, 130 × 130 mm, rame 1 oz, HASL senza piombo. Le fessure sono nel contorno e nella foratura NPTH: JLCPCB le fresa."],
            ["PCBA", "<b>Economic</b>, solo SMD, lato top. Il modulo U2 e tutti i componenti THT si saldano a mano."],
            ["File", "HV_Divider_10kV_rev8_gerber_JLCPCB.zip, _JLC_BOM.csv, _JLC_CPL.csv"],
            ["Da controllare nell'anteprima", "Pin 1 di U1, verso di D1, D2 e del LED D3; U2 non è nell'ordine (si salda a mano)."]], [40, 134]))
_ob = os.path.join(IMG, "JLC_ordine_bom_export.csv")
if os.path.exists(_ob):
    _ours = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "HV_Divider_10kV", "fab", "HV_Divider_10kV_JLC_BOM.csv"))):
        for d in r["Designator"].split(","):
            _ours[d.strip()] = r["LCSC Part #"].strip()
    _mpn = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "HV_Divider_10kV", "fab", "HV_Divider_10kV_BOM_completa.csv"))):
        for d in r["Designator"].split(","):
            _mpn[d.strip()] = r["MPN"]
    rows = [["Designator", "Commento JLC", "Codice JLC/LCSC", "Componente", "Q.tà/scheda", "Q.tà ×5", "Verifica"]]
    _seen, _bad = set(), 0
    _ord = list(csv.DictReader(open(_ob)))
    _key = lambda r: (r["Designator"][0] != "U", r["Designator"][0], int("".join(c for c in r["Designator"].split(",")[0] if c.isdigit()) or 0))
    for r in sorted(_ord, key=_key):
        ds = [d.strip() for d in r["Designator"].split(",")]
        code = r["JLCPCB Part #"].strip()
        ok = all(_ours.get(d) == code for d in ds)
        _bad += 0 if ok else 1
        _seen.update(ds)
        rows.append([", ".join(ds), r["Comment"], code, _mpn.get(ds[0], ""), str(len(ds)), str(5 * len(ds)),
                     "<font color='#1a7f37'><b>✓ OK</b></font>" if ok else "<font color='#c0392b'><b>✗ DIVERSO</b></font>"])
    _missing = sorted(set(_ours) - _seen); _extra = sorted(_seen - set(_ours))
    S.append(PageBreak())
    S.append(Paragraph("7.2 · Distinta di montaggio ordinata (export JLCPCB)", h2))
    S.append(P("Questa è la distinta che JLCPCB ha effettivamente selezionato per l'ordine della rev. 8 (elenco componenti del sito, "
               "trascritto in docs/JLC_ordine_bom_rev8.csv). Ogni riga è confrontata con la BOM JLC del progetto rev. 8: "
               "stesso componente, stesso codice JLC/LCSC, stessi designatori. Le quantità totali si riferiscono alle 5 schede assemblate ordinate."))
    S.append(T(rows, [24, 30, 21, 57, 13, 13, 16], font=7))
    S.append(Spacer(1, 3))
    _res = ("<b>Esito del confronto:</b> %d righe, %d componenti per scheda. " % (len(_ord), len(_seen)) +
            ("Nessuna sostituzione: tutti i codici coincidono con la BOM del progetto. " if not _bad else "<font color='#c0392b'>%d righe con codice diverso.</font> " % _bad) +
            ("Nessun componente mancante o in più. " if not (_missing or _extra) else "Mancanti: %s. In più: %s. " % (", ".join(_missing) or "nessuno", ", ".join(_extra) or "nessuno")) +
            "Non sono in distinta, e quindi si montano a mano: U2 (TRACO TSR 3-2490N), R1, R2, R6, R7, F1 (GDT) e i morsetti J2, J3, J6.")
    S.append(P(_res))
# ------------------------------------------------------------------ 8 assembly
S.append(PageBreak())
S.append(Paragraph("8 · Montaggio", h1))
S.append(T([["Montati da JLCPCB", "Da saldare a mano"],
            ["U1 OPA197, D1 BAV199, D2 SS54, D3 LED, F2 fusibile, R4, R5, R8, C1–C7 (solo SMD, PCBA Economic)",
             "<b>U2 TRACO TSR 3-2490N</b> (da TME), R1 200 MΩ 5 W, R2 200 kΩ 2 W, F1 GDT (su LCSC solo in versione SMD), fili HV su J1/J5, <b>R6/R7</b> (guadagno), <b>morsetti J2, J3, J6</b> (2 poli, passo 5,08 mm, fori 1,3 mm)"]], [87, 87]))
S.append(Paragraph("Ordine consigliato", h2))
S += (B(["Saldare R6 (0 Ω per G = 1, 10 kΩ per G = 2) ed eventualmente R7. Segnare i valori nel riquadro di serigrafia.",
            "Montare U2 (pin 1 = +Vin sulla piazzola quadrata a sinistra, scritte del modulo verso il bordo inferiore), il GDT F1 e i morsetti J2, J3, J6, con l'ingresso dei fili rivolto verso il bordo destro della scheda.",
            "Eseguire la fase 1 del collaudo (capitolo 9) <b>prima</b> di montare R1.",
            "Montare R1 e R2 sollevati di 2–3 mm dalla scheda, con i reofori piegati dolcemente.",
            "Saldare i fili HV su J1 e J5 e fissarli con le fascette. Saldature lisce e arrotondate, <b>senza punte</b>.",
            "Lavare bene il flussante con alcool isopropilico e asciugare. Nessuna vernice: le distanze bastano senza.",
            "Fissare la scheda su 4 torrette di nylon (M4, o M3 con rondella) alte almeno 20–25 mm, con viti di nylon."]))
# ------------------------------------------------------------------ 9 test
S.append(Paragraph("9 · Collaudo e taratura", h1))
S.append(Paragraph("9.1 · Fase 1 — Solo 12 V, senza R1", h2))
S.append(T([["#", "Prova", "Atteso"],
            ["1.1", "Alimentare J3 con 12 V da alimentatore con limite di corrente (100 mA), J6 senza carico", "LED acceso, consumo ≈ 10–20 mA"],
            ["1.2", "Tensione su U1 pin 7", "≈ 11,5 V"],
            ["1.3", "Tensione su J6 a vuoto", "9,0 V ± 1 %"],
            ["1.4", "J6 con carico 3 Ω 30 W (o carico elettronico 3 A), limite 3,5 A sull'alimentatore", "9 V, ≈ 2,6 A da 12 V, U2 tiepido"],
            ["1.5", "Inversione di polarità su J3 (limite 100 mA)", "Nessun consumo, LED spento"]], [12, 104, 58]))
S.append(Paragraph("9.2 · Fase 2 — Buffer con tensione iniettata", h2))
S.append(P("Senza R1 montato, iniettare 0–5 V sul nodo DIV (piazzola di R2) con un generatore da banco e misurare J2: con G = 1 l'uscita "
           "deve seguire l'ingresso, con G = 2 deve valere il doppio, fino a circa 11 V di saturazione. Con J2 in corto la corrente resta limitata da R5."))
S.append(Paragraph("9.3 · Fase 3 — Isolamento e prima accensione HV", h2))
S += (B(["Con R1 e R2 montati e la scheda pulita, misurare se possibile l'isolamento J1–GND con un megaohmmetro a 1–5 kV (deve dare circa 200 MΩ, cioè R1).",
            "Collegare prima HV− a J5, poi HV+ a J1. Salire per gradi (1, 2, 5, 10 kV) leggendo l'uscita: niente rumori di scarica, odori o riscaldamento.",
            "Con 1 kV in ingresso l'uscita vale circa 1,0 V (G = 1) o 2,0 V (G = 2)."]))
S.append(CondPageBreak(75 * mm)); S.append(Paragraph("9.4 · Fase 4 — Taratura", h2))
S.append(P("Con una tensione nota (sonda HV di riferimento) si calcola per ogni scheda il fattore k = V<sub>HV</sub> / V<sub>OUT</sub> e lo si salva nel "
           "firmware del display. Il valore teorico è 1001 (G = 1) o 500,5 (G = 2); la tolleranza attesa prima della taratura è ± 5–6 %."))
S.append(T([["Grandezza", "Atteso", "Scheda 1", "Scheda 2"],
            ["Guadagno montato (G)", "1 o 2", "", ""], ["V su U1 pin 7", "≈ 11,5 V", "", ""], ["V su J6 a vuoto / a 3 A", "9,0 V / 8,8–9,0 V", "", ""],
            ["V<sub>OUT</sub> a 1 kV", "1,0 / 2,0 V", "", ""], ["V<sub>OUT</sub> a 5 kV", "5,0 / 10,0 V", "", ""], ["V<sub>OUT</sub> a 10 kV (solo G = 1)", "9,99 V", "", ""],
            ["Fattore k misurato", "1001 / 500,5", "", ""]], [62, 40, 36, 36]))
# ------------------------------------------------------------------ 10 user manual
S.append(PageBreak())
S.append(Paragraph("10 · Manuale d'uso e avvertenze", h1))
S.append(Paragraph("10.1 · Collegamenti", h2))
S += (B(["<b>J5</b>: ritorno HV− dell'alimentatore (collegare per primo). <b>J1</b>: HV+ (collegare per ultimo, ad alimentatore spento e scarico).",
            "<b>J3</b>: 12 V flottanti, pin 1 GND, pin 2 +12 V, almeno 3 A se si usa J6.",
            "<b>J2</b>: OUT e GND verso l'ingresso del DFR1184.",
            "<b>J6</b>: 9 V verso l'altra scheda, pin 1 +9 V, pin 2 GND (non isolata). Massimo 3 A."]))
S.append(Paragraph("10.2 · Avvertenze", h2))
S += (B(["Alta tensione: <b>pericolo di morte</b>. Non toccare la scheda con l'alimentatore acceso o non scaricato.",
            "Non collegare GND/HV− a terra e non usare un alimentatore 12 V riferito a terra.",
            "Non superare 10 kV: oltre, R1 lavora oltre il 67 % della tensione nominale e i margini di isolamento si riducono.",
            "Tenere la scheda pulita e asciutta: non è verniciata, e polvere o umidità riducono l'isolamento superficiale.",
            "Se l'uscita resta fissa a circa 11 V, controllare che R6 sia montata (capitolo 5.2)."]))
S.append(Paragraph("10.3 · Sviluppi e acquisti futuri", h2))
S.append(T([["Per", "Comprare", "Risultato"],
            ["Seconda scheda 10 kV (subito)", "1 × 200 kΩ 2 W", "R2 = 200 kΩ su entrambe le schede"],
            ["Terzo partitore 10 kV (stesso PCB)", "1 × 200 MΩ 5 W 15 kV + 1 × 200 kΩ 2 W", "1001 : 1"],
            ["Partitore 30 kV (scheda nuova)", "2 × RI80 10 W 500 MΩ in serie + 300 kΩ 10 W già in magazzino", "3334 : 1, 30 kV → 9,0 V; tensione nominale da confermare (≥ 20 kV per resistore)"]],
           [48, 66, 60]))
# ------------------------------------------------------------------ 11 BOM
S.append(PageBreak())
S.append(Paragraph("11 · Distinta materiali (BOM)", h1))
S.append(P("Distinta per una scheda. «JLC» = montato da JLCPCB; «a mano» = da saldare. I codici LCSC sono quelli usati nei file di montaggio."))
def _mpnlink(m):
    if " - TME: " in m:
        t, u = m.split(" - TME: ", 1)
        return t + " — <link href='%s' color='#1f3a5f'><u>link TME</u></link>" % u
    return m
rows = [["Rif.", "Valore", "Package", "LCSC", "Codice / note", "Q.tà", "Montaggio"]]
bom = os.path.join(ROOT, "HV_Divider_10kV", "fab", "HV_Divider_10kV_BOM_completa.csv")
for r in csv.DictReader(open(bom)):
    rows.append([r["Designator"].replace(",", ", "), r["Comment"], r["Footprint"].replace("_", " "), r["LCSC Part #"], _mpnlink(r["MPN"]), r["Qty"], r["Montaggio"]])
S.append(T(rows, [17, 26, 34, 18, 46, 9, 24]))
S.append(P("<br/>Totale: %d componenti più 4 fori di fissaggio." % sum(int(r[5]) for r in rows[1:]) + " Più, a parte: 4 torrette e viti di nylon, fascette, filo HV (isolato almeno 15–20 kV)."))
# ------------------------------------------------------------------ 12 bibliography
S.append(Paragraph("12 · Bibliografia e documenti di riferimento", h1))
refs = ["Texas Instruments, <i>OPA197 — 36-V, precision, rail-to-rail input/output, low offset voltage operational amplifier</i>, datasheet SBOS737.",
        "Texas Instruments, <i>ADS1115 — 16-bit, 860-SPS, 4-channel ADC with PGA</i>, datasheet SBAS444.",
        "DFRobot, <i>DFR1184 — modulo ADC 0–10 V (ADS1115)</i>, wiki e documentazione del prodotto.",
        "TRACO POWER, <i>TSR 3N Series, 3 A — non-isolated DC/DC converter</i>, datasheet rev. 18 dicembre 2024 (TSR 3-2490N: 11–36 V, 9 V 3 A, pinout e dimensioni SIP-3).",
        "TME, <i>TSR 3-2490N</i>, scheda prodotto (acquisto di U2): <link href='https://www.tme.eu/it/details/tsr3-2490n/convertitori-dc-dc/traco-power/tsr-3-2490n/' color='#1f3a5f'>https://www.tme.eu/it/details/tsr3-2490n/convertitori-dc-dc/traco-power/tsr-3-2490n/</link>",
        "Littelfuse, <i>SL1002A series gas discharge tubes</i>, datasheet (SL1002A090).",
        "Nexperia, <i>BAV199 — low-leakage double diode</i>, datasheet.",
        "IPC-2221B, <i>Generic Standard on Printed Board Design</i>, tabella 6-1 (distanze tra conduttori).",
        "ISO 7010, segnale W012 «Pericolo di elettricità».",
        "JLCPCB, <i>PCB capabilities</i> e <i>PCB assembly (Standard/Economic)</i>, documentazione online.",
        "Progetto KiCad 7: repository IZ0JNY/HV-divider, branch claude/project-thread-9350za; file HV_Divider_10kV_rev8_* (gerber, BOM, CPL, schema, KiCad)."]
for i, r in enumerate(refs, 1):
    S.append(Paragraph("[%d] %s" % (i, r), ParagraphStyle("ref", parent=bodyL, fontSize=8.4, leading=11, leftIndent=16, firstLineIndent=-16, spaceAfter=3)))

doc = Doc(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
          title="HV_Divider_10kV rev. 8 — documentazione tecnica", author="Ivan IZ0JNY · DC-Lab", subject="Partitore HV 10 kV")
fr = Frame(18 * mm, 18 * mm, A4[0] - 36 * mm, A4[1] - 36 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", [fr], onPage=on_cover), PageTemplate("normal", [fr], onPage=on_page)])
doc.multiBuild(S)
print("ok", OUT)
