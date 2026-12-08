# HV Divider – partitore resistivo per alta tensione

Progetto KiCad (schema + PCB) di un partitore resistivo per alimentatori fino a **10 kV**,
con buffer a operazionale e uscita **0–10 V** verso il modulo ADC DFRobot DFR1184
(ADS1115, 0–10 V, 15 bit). La lettura poi va al display su fibra ottica.

> ⚠️ **Alta tensione: pericolo di morte.** Lavorare sempre ad alimentatore spento e
> scaricato. Il ritorno (−) dell'alimentatore HV va collegato a J5 prima di dare tensione.

## Contenuto

| Cartella / file | Cosa contiene |
|---|---|
| `HV_Divider_10kV/` | Progetto KiCad 7: `.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, regole DRC HV (`.kicad_dru`) |
| `HV_Divider_10kV/fab/` | File per **JLCPCB**: zip Gerber+forature, BOM e CPL per l'assemblaggio SMD JLC (`_JLC_BOM.csv`, `_JLC_CPL.csv`, uguali per i due divisori) e BOM completa per divisore (`_BOM_completa.csv`) |
| `HV_Divider.pretty/` | Footprint custom: resistori HV assiali, GDT, piazzole a saldare per filo HV |
| `docs/` | Schema in PDF/PNG e anteprima del PCB |
| `tools/` | Script Python che generano footprint, schema, PCB e file di produzione |

Il progetto si apre con KiCad 7 o successivi (KiCad 8/9 lo convertono all'apertura).

## Dimensionamento (2 divisori da 10 kV, resistori ≤ 5 W dal magazzino)

Il partitore è sempre **R1 = 200 MΩ 5 W + R2 = 200 kΩ 2 W (1001 : 1)** su tutte le schede.
La scala si sceglie solo con il guadagno dell'operazionale (R6/R7, saldate a mano):

| Guadagno | R6 | R7 | Uscita |
|---|---|---|---|
| G=1 | 0 Ω | non montata | 10 V = 10 kV |
| G=2 | 10 kΩ 0,1 % | 10 kΩ 0,1 % | 10 V = 5 kV |

Sulla serigrafia ci sono le tabelle HV DIVIDER (R1/R2) e OUTPUT RATIO SET BY R6/R7, e un riquadro per scrivere a pennarello R6, R7, G e il rapporto della scheda.

**Margini di potenza e tensione** (a 10 kV, 50 µA):

| Resistore | Potenza dissipata | Nominale | Utilizzo | Tensione ai capi | Utilizzo tensione |
|---|---|---|---|---|---|
| R1 200 MΩ 5 W | 0,50 W | 5 W | 10 % | 9,99 kV | 67 % di 15 kV |
| R2 200 kΩ 2 W | 0,5 mW | 2 W | 0,025 % | 9,99 V | trascurabile |

Guasto (scarica o cortocircuito di R1): il GDT F1 innesca a circa 90 V. R2 vede al massimo 90 V,
cioè 40–80 mW, sempre molto sotto i 2 W. La corrente di guasto la limita l'alimentatore HV.
La taratura finale si fa in software, con una tensione nota (tolleranza dei resistori ±5%).

## Elettronica (lato bassa tensione)

- **F1**: GDT 90 V tra il nodo del partitore e GND. Se R1 cede o c'è una scarica, il nodo resta limitato a circa 90 V.
- **R4** 10 kΩ + **D1** BAV199 (clamp verso +12 V e GND, perdite di pA) + **C1** 10 nF C0G come filtro.
- **U1** OPA197: rail-to-rail, corrente di polarizzazione di circa 5 pA, montato non invertente. Con R6 = 0 Ω e R7 non montata fa da buffer (×1); con R6 = R7 = 10 kΩ 0,1 % ha guadagno ×2. Il DFR1184 ha circa 1 MΩ d'ingresso: senza buffer falserebbe il rapporto del 17%. Alimentato a 12 V, arriva comodamente a 10 V in uscita.
- **R5** 100 Ω in uscita, **JP1** ponticello a saldare (aperto) per escludere il buffer.
- **Alimentazione: 12 V esterna su J3**, la stessa che alimenta la scheda ADC. **F2** (4 A ritardato) e **D2** SS54 proteggono da corto e inversione di polarità. J3 deve dare almeno 3 A perché alimenta anche il DC-DC isolato U2 (uscita 9 V 2,5 A su J6). L'isolamento verso il lettore è garantito dalla fibra ottica.
- **J2**: due fili verso l'ADC (OUT, GND).
- **J1 = HV+** e **J5 = HV− (ritorno, = GND)** sul fronte della scheda: **piazzole a saldare** per il filo HV (piazzola Ø8 mm, foro metallizzato Ø1,8 mm: il filo passa dal foro e si salda, senza viti o bulloni passanti) con due fori Ø2,6 mm accanto per la **fascetta fermacavo** (scarico di trazione). I morsetti a vite normali non sono adatti a 10 kV. J1 e J5 sono speculari sul lato sinistro, a 50 mm l'uno dall'altro (piazzola-piazzola), ~54 mm in superficie attorno alla fessura S2: IPC-2221B B2 senza vernice. J2/J3 sono sul lato destro, opposto all'ingresso HV. LED rosso D3 (con R8 4,7 kΩ) di accensione sui 12 V.

## Isolamento: distanze (creepage e clearance)

Riferimento: **IPC-2221B, tabella 6-1, colonna B2** (conduttori esterni senza rivestimento, fino a 3050 m):
oltre 500 V si usano 0,005 mm/V, quindi **≥ 50 mm a 10 kV**.
Con una vernice protettiva (conformal coating, colonna A5) basterebbero circa 31 mm.

| Percorso | Distanza in aria | Distanza superficiale (creepage) |
|---|---|---|
| Rame HV (J1, R1 pin 1) ↔ nodo DIV (R1 pin 2), passo R1 63 mm (R2 29 mm) | 59,5 mm | ~55 mm (fessura sotto R1) |
| HV+ (J1) ↔ HV− (J5) e pista di ritorno | 50 mm | ~54 mm (attorno alla fessura S2): OK B2 senza vernice |
| Rame HV ↔ zona di controllo (massa, elettronica) | ≥ 52 mm | ≥ 65 mm (attorno alla fessura S2) |
| Rame HV ↔ foro di fissaggio H1 (torretta di plastica) | ≥ 7,9 mm | — |
| Punto centrale DIV (R2/F1) ↔ zona di controllo | ≥ 9,5 mm | ≥ 29 mm (attorno alla fessura S2) |

Il punto centrale in funzionamento normale sta sotto i 10 V. Se R1 cede, il GDT lo limita a circa 90 V,
quindi la distanza dal controllo è ampiamente sufficiente.

Accorgimenti adottati:
- **Fessura fresata sotto il corpo di R1** (2 × 48,5 mm): niente percorso superficiale sotto il resistore, dove si accumulano sporco e flussante.
- **Fessura S2** (2 × 112 mm) per quasi tutta la larghezza: separa la fila HV + partitore (in alto) dall'elettronica di controllo (in basso). Il segnale DIV e il ritorno GND passano dal ponte a destra.
- **Nessun piano di massa** nelle zone HV e partitore: il rame GND c'è solo nella zona di controllo (in basso a destra).
- Piazzole HV grandi e rotonde (piazzole filo Ø8 mm, piazzole di R1 Ø3,5 mm) e piste larghe 2,5 mm: meno campo sui bordi, meno effetto corona.
- Una regola DRC nel progetto (`.kicad_dru`) vieta rame a meno di **20 mm** dalla rete HV e i fori di fissaggio a meno di 6 mm.

Raccomandazioni di montaggio:
- Saldature HV lisce e "a goccia", **senza punte**. Pulire bene il flussante con alcool isopropilico.
- Le distanze rispettano IPC B2 per scheda **non verniciata**: la vernice non serve.
- Fissare la scheda con le **torrette isolanti** (nylon, M4 o M3) nei 4 fori Ø4,3 mm agli angoli (rettangolo 121 × 81 mm, interasse), con viti di nylon e torrette alte almeno 20-25 mm: la torretta vicino a HV+ (H1) fa parte del percorso di isolamento verso il telaio.

## Ordine su JLCPCB

1. Caricare `HV_Divider_10kV/fab/HV_Divider_10kV_gerber_JLCPCB.zip`.
2. Opzioni: 2 strati, FR-4, 1,6 mm, rame 1 oz, HASL senza piombo. Le fessure sono già nel file del contorno (Edge.Cuts) e nella foratura NPTH: JLCPCB le fresa senza costi extra.
3. Assemblaggio SMD (solo la parte op-amp, lato TOP): caricare `HV_Divider_10kV_JLC_BOM.csv` + `HV_Divider_10kV_JLC_CPL.csv`, uguali per entrambe le schede (codici LCSC già inseriti). **R6 va sempre montata** (0 Ω per ×1, altrimenti l'op-amp è ad anello aperto e satura). R6/R7 (guadagno) **non** sono nell'assemblaggio JLC: si saldano a mano secondo il divisore (G=1: R6 = 0 Ω, R7 vuota; G=2: R6 = R7 = 10 kΩ 0,1%). Le rotazioni hanno la correzione KiCad→JLC per SOT-23 (+180°) e SOIC (+270°): controllare comunque nell'anteprima JLC il pin 1 di U1, l'orientamento di D1 e la banda del catodo di D2. I componenti THT (R1, R2, F1, J1, J2, J3, J5) si saldano a mano: vedi `_BOM_completa.csv`.
4. Dimensioni scheda: **130 × 130 mm** (rev7), 4 fori di fissaggio Ø4,3 mm agli angoli (non metallizzati, interasse 121 × 121 mm) per torrette isolanti M4, o M3 con rondella.

## Acquisti futuri (AliExpress)

- **Terzo divisore 10 kV** (stesso PCB): 1× resistore HV 200 MΩ 5 W 15 kV (tipo RI80 / HVR80A, 9×50 mm) e 1× 200 kΩ 2 W.
- **Seconda scheda 10 kV (subito)**: 1× 200 kΩ 2 W (a magazzino ce n'è uno solo; R2 = 200 kΩ su tutte le schede).
- **Divisore 30 kV** (scheda da fare): 2× RI80 10 W 500 MΩ (9×100 mm, 30 kV ciascuno) in serie, più il 300 kΩ 10 W già in magazzino → 3334:1, 30 kV = 9,0 V.
- Saldare il filo HV con una bella goccia di stagno arrotondata (niente punte), poi fissarlo con la fascetta.
- Per ogni scheda: OPA197 (SOIC-8), BAV199 (SOT-23), GDT 90 V a 2 elettrodi, SS54, DC-DC URB2409LD-30WR3, morsetti a vite passo 5,08 mm.

## Rigenerare i file

```bash
sudo apt-get install kicad kicad-footprints kicad-symbols   # KiCad 7 (Ubuntu 24.04)
/usr/bin/python3 tools/fpgen.py HV_Divider.pretty             # footprint custom
/usr/bin/python3 tools/build_10kv.py                          # schema + PCB
/usr/bin/python3 tools/fab.py HV_Divider_10kV HV_Divider_10kV build_10kv   # Gerber, BOM, CPL
```

Se modifichi il PCB a mano in KiCad, non rilanciare `build_10kv.py`: sovrascriverebbe le modifiche.

## Schema

Nello schema tutti i collegamenti sono disegnati con fili (nessuna net label). I nomi delle net nel PCB sono quindi quelli automatici di KiCad (es. `Net-(J1-Pin_1)` = HV, `Net-(D3-K)` = GND), usati anche nelle regole `.kicad_dru`.

## Partitore 30 kV (rev3)

- Ramo alto: un solo R1 = 1 GΩ 50 kV 6 W (Ohmite MOX-5N-131007JE, 130,6 mm, passo 145 mm; rev2 usava MOX-4N 40 kV, introvabile), ramo basso R2 = 100 kΩ 2 W: 10001:1, 30 kV = 3,0 V (G = 1) o 9,78 V con R6 = 22,6 kΩ / R7 = 10 kΩ (G = 3,26; 10 V = 30,7 kV; il 23,2 kΩ 0,1 % non si trova).
- Scheda 222 × 130 mm: HV+ (J1) in alto a sinistra, HV− (J5) in basso a ≥ 150 mm (IPC-2221B B2 senza vernice a 30 kV). Elettronica identica alla 10 kV rev8 (stessa BOM JLC).
- Rigenerare: `/usr/bin/python3 tools/build_30kv.py` poi `/usr/bin/python3 tools/fab.py HV_Divider_30kV HV_Divider_30kV build_30kv`.
