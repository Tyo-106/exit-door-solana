# Putaran kedua: validasi silang sampel baru

Tanggal cek: 11 Des 2026, 10:36 UTC. Script: `qa/validate_exit.py` dengan
10 alamat di bawah. Sampel purposive dari snapshot baru, tidak overlap dengan
10 token validasi pertama: pass $100 (LIWO, SUZY, TRIED, ICEBOX), pass $10
saja (Bunda, SMIRKCAT, Pear), alive gagal exit (TIE), kurva non-pump
(ABR meteora-dbc, STARKCHY raydium-launchlab).

| Token | Top DEX | Real counter $ | Effective depth $ (method) | Size | Old impact | New impact | Proceeds vs real cap | Jupiter impact / route |
|---|---|---:|---|---:|---:|---:|---|---|
| LIWO | pumpswap | 5,097.30 | 5,097 (counter_liquidity) | $10 | 0.20% | 0.20% | $9.98 fits | 0.46% (Pump.fun Amm) |
| LIWO | pumpswap | 5,097.30 | 5,097 (counter_liquidity) | $100 | 1.92% | 1.92% | $98.08 fits | 1.88% (Pump.fun Amm) |
| LIWO | pumpswap | 5,097.30 | 5,097 (counter_liquidity) | $1,000 | 16.40% | 16.40% | $835.99 fits | 14.27% (Pump.fun Amm) |
| SUZY | pump-fun | 332.77 | 2,079 (pump_virtual_reserve) | $10 | 2.92% | 0.48% | $9.95 fits | 3.12% (Pump.fun) |
| SUZY | pump-fun | 332.77 | 2,079 (pump_virtual_reserve) | $100 | 23.11% | 4.59% | $95.41 fits | 7.11% (Pump.fun) |
| SUZY | pump-fun | 332.77 | 2,079 (pump_virtual_reserve) | $1,000 | 75.03% | 32.48% | $675.25 EXCEEDS real reserves | 34.26% (Pump.fun) |
| TRIED | pump-fun | 353.64 | 2,117 (pump_virtual_reserve) | $10 | 2.75% | 0.47% | $9.95 fits | TOKEN_NOT_TRADABLE |
| TRIED | pump-fun | 353.64 | 2,117 (pump_virtual_reserve) | $100 | 22.04% | 4.51% | $95.49 fits | TOKEN_NOT_TRADABLE |
| TRIED | pump-fun | 353.64 | 2,117 (pump_virtual_reserve) | $1,000 | 73.87% | 32.08% | $679.23 EXCEEDS real reserves | TOKEN_NOT_TRADABLE |
| ICEBOX | raydium-launchlab | 872.17 | 1,689 (token_side_proxy) | $10 | 1.13% | 0.59% | $9.94 fits | 6.72% (Raydium Launchlab) |
| ICEBOX | raydium-launchlab | 872.17 | 1,689 (token_side_proxy) | $100 | 10.29% | 5.59% | $94.41 fits | 11.20% (Raydium Launchlab) |
| ICEBOX | raydium-launchlab | 872.17 | 1,689 (token_side_proxy) | $1,000 | 53.41% | 37.20% | $628.05 fits | 40.11% (Raydium Launchlab) |
| Bunda | pumpswap | 269.65 | 270 (counter_liquidity) | $10 | 3.58% | 3.58% | $9.64 fits | 1.47% (Pump.fun Amm) |
| Bunda | pumpswap | 269.65 | 270 (counter_liquidity) | $100 | 27.05% | 27.05% | $72.95 fits | 7.97% (Pump.fun Amm) |
| Bunda | pumpswap | 269.65 | 270 (counter_liquidity) | $1,000 | 78.76% | 78.76% | $212.38 fits | NO_ROUTES_FOUND |
| SMIRKCAT | pump-fun | 89.79 | 1,840 (pump_virtual_reserve) | $10 | 10.02% | 0.54% | $9.95 fits | 3.71% (Pump.fun) |
| SMIRKCAT | pump-fun | 89.79 | 1,840 (pump_virtual_reserve) | $100 | 52.69% | 5.16% | $94.84 EXCEEDS real reserves | 8.17% (Pump.fun) |
| SMIRKCAT | pump-fun | 89.79 | 1,840 (pump_virtual_reserve) | $1,000 | 91.76% | 35.21% | $647.87 EXCEEDS real reserves | 37.28% (Pump.fun) |
| Pear | pump-fun | 44.17 | 1,778 (pump_virtual_reserve) | $10 | 18.46% | 0.56% | $9.94 fits | 2.53% (Pump.fun) |
| Pear | pump-fun | 44.17 | 1,778 (pump_virtual_reserve) | $100 | 69.36% | 5.32% | $94.68 EXCEEDS real reserves | 7.21% (Pump.fun) |
| Pear | pump-fun | 44.17 | 1,778 (pump_virtual_reserve) | $1,000 | 95.77% | 35.99% | $640.08 EXCEEDS real reserves | 37.27% (Pump.fun) |
| TIE | pump-fun | 34.82 | 1,819 (pump_virtual_reserve) | $10 | 22.31% | 0.55% | $9.95 fits | 5.23% (Pump.fun) |
| TIE | pump-fun | 34.82 | 1,819 (pump_virtual_reserve) | $100 | 74.17% | 5.21% | $94.79 EXCEEDS real reserves | 9.67% (Pump.fun) |
| TIE | pump-fun | 34.82 | 1,819 (pump_virtual_reserve) | $1,000 | 96.64% | 35.47% | $645.29 EXCEEDS real reserves | 38.51% (Pump.fun) |
| ABR | meteora-dbc | 80.04 | 1,014,507 (token_side_proxy) | $10 | 11.11% | 0.00% | $10.00 fits | 0.76% (Dynamic Bonding Curve) |
| ABR | meteora-dbc | 80.04 | 1,014,507 (token_side_proxy) | $100 | 55.54% | 0.01% | $99.99 EXCEEDS real reserves | 24.69% (Dynamic Bonding Curve) |
| ABR | meteora-dbc | 80.04 | 1,014,507 (token_side_proxy) | $1,000 | 92.59% | 0.10% | $999.02 EXCEEDS real reserves | 92.23% (Dynamic Bonding Curve) |
| STARKCHY | raydium-launchlab | 629.55 | 3,111 (token_side_proxy) | $10 | 1.56% | 0.32% | $9.97 fits | 3.65% (Raydium Launchlab+Raydium CLMM+WhaleStreet) |
| STARKCHY | raydium-launchlab | 629.55 | 3,111 (token_side_proxy) | $100 | 13.71% | 3.11% | $96.89 fits | 6.12% (Raydium Launchlab+Raydium CLMM+WhaleStreet) |
| STARKCHY | raydium-launchlab | 629.55 | 3,111 (token_side_proxy) | $1,000 | 61.37% | 24.32% | $756.78 EXCEEDS real reserves | ROUTE_PLAN_DOES_NOT_CONSUME_ALL_THE_AMOUNT |

## Temuan

- pump.fun curve: impact baru tetap di bawah quote Jupiter di $100
  (SUZY 4,59% vs 7,11%; SMIRKCAT 5,16% vs 8,17%; Pear 5,32% vs 7,21%;
  TIE 5,21% vs 9,67%). Fee kurva ~1% tidak menjelaskan seluruh selisih.
  Verdict $100 tidak berubah untuk sampel ini karena gate real-cap dan
  trader yang mengikat, tapi impact model pump adalah estimasi optimistis
  beberapa poin, bukan angka eksak.
- Proxy token-side untuk kurva non-pump understates impact: ICEBOX
  (LaunchLab) lolos model $100 di 5,59% tapi quote Jupiter 11,20%, di atas
  ambang 10%. Itu false positive satu-satunya token raydium-launchlab 7d
  yang lolos $100 di snapshot. ABR (Meteora DBC) token-side $1,01 juta
  menghasilkan impact model ~0% vs quote 24,69% di $100; verdict tetap
  gagal karena real-cap dan trader, tapi angka impact-nya tidak bermakna.
  Kedalaman virtual DBC/LaunchLab tidak bisa diturunkan dari saldo yang
  diekspos CoinGecko. Opsi jujur sebelum submit: tandai exit kurva non-pump
  sebagai unknown, atau pertahankan proxy dengan label eksplisit bahwa
  rate non-pump adalah batas atas. Headline pump.fun tidak terpengaruh.
- Bunda (PumpSwap, top pool counter $270): model impact $100 27,05% vs
  quote Jupiter 7,97%. Rute aggregator memakai likuiditas di luar top pool
  yang tidak dilihat model. False negative arah sebaliknya untuk AMM tipis.
- LIWO (PumpSwap dalam) akurat: 1,92% vs 1,88% di $100.
- TRIED lolos model $100 tapi TOKEN_NOT_TRADABLE di Jupiter, pola yang sama
  dengan PJ.2.1/BBC putaran pertama: tidak ada rute aggregator bukan bukti
  tidak bisa dijual di kurva.
