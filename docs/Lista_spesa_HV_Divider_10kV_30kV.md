# Lista della spesa: partitori HV 10 kV (rev8) e 30 kV (rev3, un solo resistore HV)

Quantità per **2 schede da 10 kV + 1 scheda da 30 kV**. Gli SMD (U1, D1–D3, C1–C7, F2, R4, R5, R8) li monta JLC e non sono in lista.

**Ivan compra tutto da Mouser.** Il file `Mouser_BOM_HV_Divider.csv` si carica direttamente nel **BOM Tool di Mouser** (mouser.it → BOM Tool → carica file): legge codice Mouser e quantità (due colonne: "Mouser Part Number" e "Quantity"; se nella schermata di mappatura le colonne non sono assegnate, scegli tu "Mouser Part Number" e "Quantity"). C'è anche `Mouser_BOM_HV_Divider.xlsx`, e `Mouser_ordine_rapido.txt` da incollare in "Ordine rapido" (una riga per pezzo: codice, quantità). Prezzi e disponibilità ricontrollali sul carrello Mouser.

| # | Cosa | Codice costruttore | 10 kV (×2) | 30 kV (×1) | Totale | Mouser |
|---|------|--------------------|:---:|:---:|:---:|------|
| 1 | Resistore HV 30 kV (R1, uno solo): 1 GΩ 5 %, **50 kV**, 6 W, 130,6 × 8,8 mm (scheda rev3) | Ohmite **MOX-5N-131007JE**, Mouser **588-MOX-5N-131007JE** (~37 $, 98 pz a stock l'8/12) | – | 1 | **1** | [cerca](https://www.mouser.it/c/?q=MOX-5N-131007JE) |
| 2 | DC-DC 12 V → 9 V 3 A (U2) | TRACO **TSR 3-2490N**, Mouser **495-TSR3-2490N** | 2 | 1 | **3** | [cerca](https://www.mouser.it/c/?q=TSR%203-2490N) · anche [TME](https://www.tme.eu/it/details/tsr3-2490n/convertitori-dc-dc/traco-power/tsr-3-2490n/) |
| 3 | R6 30 kV (G = 3,32 → 10,0 V a 30 kV): 23,2 kΩ 0,1 % 0805 | Panasonic **ERA-6AEB2322V**, Mouser **667-ERA-6AEB2322V** (scelto da Ivan sul BOM Tool) | – | 1 | **1** | [cerca](https://www.mouser.it/c/?q=ERA-6AEB2322V) |
| 4 | R7 30 kV (G = 3,32): 10 kΩ 0,1 % 0805 | TE **CPF0805B10KE**, Mouser **279-CPF0805B10KE** (~0,24 $, 15.848 pz a stock l'8/12) | – | 1 | **1** | [cerca](https://www.mouser.it/c/?q=CPF0805B10KE) |
| 5 | R6 10 kV (G = 1): 0 Ω 0805 | Vishay **CRCW08050000Z0EA** (o un ponticello di stagno) | 2 | – | **2** | [cerca](https://www.mouser.it/c/?q=CRCW08050000Z0EA) |
| 6 | Scaricatore a gas F1: 90 V, 2 elettrodi, reofori assiali | Bourns **2027-09-BLF** | 2 | 1 | **3** | [cerca](https://www.mouser.it/c/?q=2027-09-BLF) |
| 7 | Morsetti a vite 2 poli passo 5,08 mm (J2, J3, J6) | Phoenix Contact **1715721** (MKDS 1,5/2-5,08) | 6 | 3 | **9** | [cerca](https://www.mouser.it/c/?q=1715721) |
| 8 | Resistore ramo basso 10 kV (R2): 200 kΩ 2 W 5 % ossido metallico, 16 × 5,5 mm (entra nel footprint R2: passo 29 mm, foro 1,2 mm) | TE **ROX2SJ200K**, Mouser **279-ROX2SJ200K** (~0,34 $, 7.339 pz a stock l'8/12); ne hai 1, ne manca 1 | 2 | – | **1** | [cerca](https://www.mouser.it/c/?q=ROX2SJ200K) |
| 9 | Torrette esagonali in nylon M4 F-F 25 mm + viti nylon M4 × 8 | qualsiasi in PA66 | 8 + 16 | 5 + 10 | **13 + 26** | [cerca](https://www.mouser.it/c/?q=nylon%20standoff%20M4%2025mm) (o AliExpress, costano meno) |
| 10 | Filo HV in silicone | 20 kV per le 10 kV, **40 kV** per la 30 kV | ~1 m | ~1 m | ~2 m | non su Mouser: AliExpress "silicone high voltage wire 40kV" |
| 11 | Fascette piccole 2,5 mm | – | 4 | 2 | 6 | qualsiasi |

## Già in magazzino (non comprare)
- 2× 200 MΩ 5 W 15 kV (R1 delle due 10 kV).
- 1× 200 kΩ 2 W (R2 di una 10 kV).
- 1× 100 kΩ 2 W (R2 della 30 kV).

## Note
- R6 e R7 sono **0805**, non 1206.
- 10 kV: R2 = 200 kΩ, R6 = 0 Ω, R7 vuota → 10 V a 10 kV.
- 30 kV (R1 1 GΩ + R2 100 kΩ = 10001:1): R6 = 0 Ω e R7 vuota → 3,0 V a 30 kV; R6 = 23,2 kΩ e R7 = 10 kΩ (G = 3,32) → 10,0 V a 30 kV.
- Alimentatore 12–13 V, almeno 3 A, flottante (non a terra).
