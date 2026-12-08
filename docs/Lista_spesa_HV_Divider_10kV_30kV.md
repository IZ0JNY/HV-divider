# Lista della spesa: partitori HV 10 kV (rev8) e 30 kV (rev2, un solo resistore HV)

Quantità calcolate per **2 schede da 10 kV + 1 scheda da 30 kV**. Gli SMD (U1, D1–D3, C1–C7, F2, R4, R5, R8) li monta JLC e non sono in lista.

I link TME aprono la ricerca del codice: il sito di TME non si lascia leggere in automatico, quindi prezzi e disponibilità vanno controllati lì.

| # | Cosa | Codice consigliato | Q.tà 10 kV (×2) | Q.tà 30 kV (×1) | Totale | Dove |
|---|------|--------------------|:---:|:---:|:---:|------|
| 1 | DC-DC 12 V → 9 V 3 A (U2) | TRACO TSR 3-2490N | 2 | 1 | **3** | [TME](https://www.tme.eu/it/details/tsr3-2490n/convertitori-dc-dc/traco-power/tsr-3-2490n/) |
| 2 | Resistore HV, ramo alto 30 kV (R1, **uno solo**) | **Ohmite MOX-4N-131007FE** (1 GΩ 1 %, 40 kV, 5 W, 105 × 8,8 mm); va bene anche MOX-4N-131007JE (5 %) | – | 1 | **1** | [Farnell/element14](https://my.element14.com/ohmite/mox-4n-131007je/res-1g-5-5w-axial-thick-film/dp/2364047), Mouser, Digi-Key |
| 3 | Resistore HV in vetro, 10 kV (R1) | 200 MΩ 5 W 15 kV | 2 | – | 0 | già in magazzino (2 pz) |
| 4 | Resistore in vetro, ramo basso 10 kV (R2) | 200 kΩ 2 W | 2 | – | **1** | ne hai 1 in magazzino, ne manca 1 |
| 5 | Resistore ramo basso 30 kV (R2) | 100 kΩ 2 W (18 × 8 mm) | – | 1 | 0 | già in magazzino |
| 6 | R6 per G = 1 (10 kV, 10 V a 10 kV) | 0 Ω **0805** (o un ponticello di stagno) | 2 | – | **2** | qualsiasi 0805 0 Ω |
| 7 | R6 per G = 3,32 (30 kV, 10 V a 30 kV) | 23,2 kΩ 0,1 % **0805**, Vishay TNPW080523K2BEEA | – | 1 | **1** | [TME](https://www.tme.eu/it/katalog/?queryPhrase=TNPW080523K2BEEA) |
| 8 | R7 per G = 3,32 (30 kV) | 10 kΩ 0,1 % **0805**, Vishay TNPW080510K0BEEA | – | 1 | **1** | [TME](https://www.tme.eu/it/katalog/?queryPhrase=TNPW080510K0BEEA) |
| 9 | Scaricatore a gas F1, 90 V, 2 elettrodi, assiale con reofori (Ø 8 × 6 mm) | Bourns 2027-09-BLF (o equivalente con fili) | 2 | 1 | **3** | [TME](https://www.tme.eu/it/katalog/?queryPhrase=2027-09-B) |
| 10 | Morsetti a vite 2 poli, passo 5,08 mm (J2, J3, J6) | Phoenix MKDS 1,5/2-5,08 (1715721) o Kangnex WJ500V-5.08-2P | 6 | 3 | **9** | [TME](https://www.tme.eu/it/katalog/?queryPhrase=1715721) |
| 11 | Torrette esagonali in **nylon** M4, femmina-femmina, alte 25 mm | qualsiasi in poliammide PA66 | 8 | 5 | **13** | TME o AliExpress |
| 12 | Viti in nylon M4 × 8 mm (2 per torretta) | poliammide | 16 | 10 | **26** | TME o AliExpress |
| 13 | Filo HV in silicone (HV+ e HV−) | isolato almeno 20 kV per la 10 kV, **40 kV** per la 30 kV | ~1 m | ~1 m | ~2 m | AliExpress, cerca "silicone high voltage wire 40kV" |
| 14 | Fascette piccole (fissaggio fili HV) | 2,5 mm | 4 | 2 | 6 | qualsiasi |

## Note

- R6 e R7 sono **0805**, non 1206: il footprint sulla scheda è 0805.
- Sulle schede da 10 kV, con R2 = 200 kΩ, serve solo R6 = 0 Ω (G = 1) e R7 resta vuota.
- Sulla 30 kV (R1 1 GΩ + R2 100 kΩ = 10001:1): con R6 = 0 Ω e R7 vuota escono 3,0 V a 30 kV; con R6 = 23,2 kΩ e R7 = 10 kΩ (G = 3,32) escono 10 V a 30 kV.
- Alimentatore 12–13 V, almeno 3 A, flottante (non a terra), uno per scheda o condiviso.
