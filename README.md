# HV Divider – partitore resistivo per alta tensione

Progetto KiCad (schema + PCB) di un partitore resistivo per alimentatori fino a **10 kV**,
con buffer a operazionale e uscita **0–10 V** verso il modulo ADC DFRobot DFR1184
(ADS1115, 0–10 V, 15 bit). La lettura poi va al display su fibra ottica.

> ⚠️ **Alta tensione: pericolo di morte.** Lavorare sempre ad alimentatore spento e
> scaricato. Il ritorno dell'alimentatore HV va collegato a J4 (GND) prima di dare tensione.

## Contenuto

| Cartella / file | Cosa contiene |
|---|---|
| `HV_Divider_10kV/` | Progetto KiCad 7: `.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, regole DRC HV (`.kicad_dru`) |
| `HV_Divider_10kV/fab/` | File per **JLCPCB**: zip Gerber+forature, BOM, CPL (pick&place) |
| `HV_Divider.pretty/` | Footprint custom: resistori HV assiali, GDT, capocorda HV |
| `docs/` | Schema in PDF/PNG e anteprima del PCB |
| `tools/` | Script Python che generano footprint, schema, PCB e file di produzione |

Il progetto si apre con KiCad 7 o successivi (KiCad 8/9 lo convertono all'apertura).

## Dimensionamento (2 divisori da 10 kV, con i resistori in magazzino)

| | Ramo alto (R1) | Ramo basso | Rapporto | 10 kV in ingresso |
|---|---|---|---|---|
| Divisore n.1 | 200 MΩ 5 W, 15 kV (9×50 mm) | R2 = 200 kΩ 2 W (18×8 mm) | 1001 : 1 | 9,99 V (1 V = 1 kV) |
| Divisore n.2 | 200 MΩ 5 W, 15 kV (9×50 mm) | R3 = 200 kΩ 10 W (9×100 mm) | 1001 : 1 | 9,99 V |

- Corrente a 10 kV: 50 µA. Potenza su R1: 0,5 W (10% della nominale). R1 lavora al 67% della sua tensione massima.
- Lo stesso PCB vale per entrambi: **montare R2 oppure R3**, mai tutti e due.
- La taratura finale si fa in software, con una tensione nota (tolleranza dei resistori ±5%).

## Elettronica (lato bassa tensione)

- **F1**: GDT 90 V tra il nodo del partitore e GND. Se R1 cede o c'è una scarica, il nodo resta limitato a circa 90 V.
- **R4** 10 kΩ + **D1** BAV199 (clamp verso +12 V e GND, perdite di pA) + **C1** 10 nF C0G come filtro.
- **U1** OPA197: buffer rail-to-rail, corrente di polarizzazione di circa 5 pA. Il DFR1184 ha circa 1 MΩ d'ingresso: senza buffer falserebbe il rapporto del 17%.
- **R5** 100 Ω in uscita, **JP1** ponticello a saldare (aperto) per escludere il buffer.
- **Alimentazione: 12 V esterna su J3**, la stessa che alimenta la scheda ADC. **D2** SS14 protegge dall'inversione di polarità. L'isolamento verso il lettore è garantito dalla fibra ottica.
- **J2**: due fili verso l'ADC (OUT, GND). **J4**: capocorda M3 per il ritorno dell'alimentatore HV.

## Isolamento: distanze (creepage e clearance)

Riferimento: **IPC-2221B, tabella 6-1, colonna B2** (conduttori esterni senza rivestimento, fino a 3050 m):
oltre 500 V si usano 0,005 mm/V, quindi **≥ 50 mm a 10 kV**.
Con una vernice protettiva (conformal coating, colonna A5) basterebbero circa 31 mm.

| Percorso | Distanza in aria | Distanza superficiale (creepage) |
|---|---|---|
| Rame HV (J1, R1 pin 1) ↔ nodo DIV (R1 pin 2) | 54,5 mm | ~55 mm (fessura sotto R1) |
| Rame HV ↔ piazzola DIV di R3 (lato basso) | ~51 mm | ~83 mm (attorno alla fessura S2) |
| Rame HV ↔ piano di massa (GND) | ≥ 69 mm | ≥ 69 mm |
| Rame HV ↔ fori di fissaggio H1/H2 | ≥ 33 mm | ≥ 34 mm (usare viti di **nylon**) |

Accorgimenti adottati:
- **Fessura fresata sotto il corpo di R1** (2 mm × 48,5 mm): niente percorso superficiale sotto il resistore, dove si accumulano sporco e flussante.
- **Fessura S2** (2 × 73 mm) tra la fila HV e la parte bassa della scheda (fori, coda di R3).
- **Nessun piano di massa** nella zona HV: il rame GND inizia oltre x = 96 mm, solo nella zona dell'elettronica.
- Piazzole HV grandi e rotonde (capocorda Ø10 mm, piazzole di R1 Ø3,5 mm) e piste larghe 2,5 mm: meno campo sui bordi, meno effetto corona.
- Una regola DRC nel progetto (`.kicad_dru`) vieta qualsiasi rame a meno di **20 mm** dalla rete HV.

Raccomandazioni di montaggio:
- Saldature HV lisce e "a goccia", **senza punte**. Pulire bene il flussante con alcool isopropilico.
- Dopo la pulizia, una vernice protettiva per alta tensione aumenta molto il margine (es. Plastik 70, vernice per HV).
- Fissare la scheda con distanziali e viti di **nylon**, a ≥ 30 mm da qualunque parte metallica.

## Ordine su JLCPCB

1. Caricare `HV_Divider_10kV/fab/HV_Divider_10kV_gerber_JLCPCB.zip`.
2. Opzioni: 2 strati, FR-4, 1,6 mm, rame 1 oz, HASL senza piombo. Le fessure sono già nel file del contorno (Edge.Cuts) e nella foratura NPTH: JLCPCB le fresa senza costi extra.
3. Assemblaggio SMD (facoltativo): caricare `_BOM.csv` e `_CPL.csv`. I componenti THT (resistori HV, GDT, morsetti) si saldano a mano.
4. Dimensioni scheda: 182 × 60 mm.

## Acquisti futuri (AliExpress)

- **Terzo divisore 10 kV** (stesso PCB): 1× resistore HV 200 MΩ 5 W 15 kV (tipo RI80 / HVR80A, 9×50 mm), 1× 200 kΩ 2 W.
- **Divisore 30 kV** (scheda da fare): 2× RI80 10 W 500 MΩ (9×100 mm, 30 kV ciascuno) in serie, più il 300 kΩ 10 W già in magazzino → 3334:1, 30 kV = 9,0 V.
- Per ogni scheda: OPA197 (SOIC-8), BAV199 (SOT-23), GDT 90 V a 2 elettrodi, SS14, morsetti a vite passo 5,08 mm.

## Rigenerare i file

```bash
sudo apt-get install kicad kicad-footprints kicad-symbols   # KiCad 7 (Ubuntu 24.04)
/usr/bin/python3 tools/fpgen.py HV_Divider.pretty             # footprint custom
/usr/bin/python3 tools/build_10kv.py                          # schema + PCB
/usr/bin/python3 tools/fab.py HV_Divider_10kV HV_Divider_10kV build_10kv   # Gerber, BOM, CPL
```

Se modifichi il PCB a mano in KiCad, non rilanciare `build_10kv.py`: sovrascriverebbe le modifiche.
