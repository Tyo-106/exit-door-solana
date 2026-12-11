# Revalidasi Exit Door setelah perbaikan virtual reserve

Tanggal cek: 11 Des 2026, 10:31 UTC. Script: `qa/validate_exit.py`
(bisa diulang; auth CG_API_KEY atau connector Muse). Sampel: 10 token yang
sama dengan `exit-door-validation.md`. Quote Jupiter lite API publik, jual ke
wSOL, tanpa wallet/tanda tangan.

## Rumus baru

- Impact = S/(L+S), L = kedalaman efektif (virtual), bukan real counter.
  pump.fun standar: L = price_usd x (real_token_balance + 279.900.000).
  Offset 279,9M = virtual token reserves awal 1.073.000.000 dikurangi real
  token reserves awal 793.100.000 (konstanta kurva pump.fun yang
  dipublikasikan). Jadi L adalah virtual quote reserve dalam USD.
  Kurva launchpad lain: L = nilai sisi token (proxy, batas bawah kedalaman
  virtual). AMM hasil graduasi: L = likuiditas sisi lawan riil.
- Gate kedua, baru: proceeds kotor S x L/(L+S) harus muat di real other-side
  reserves. Kurva bonding tidak bisa membayar sell melebihi real reserves
  (program revert), walaupun aggregator meng-quote-nya. Dicek on-chain:
  saldo lamport akun kurva notch 0,689 SOL dan rope 0,065 SOL, cocok dengan
  real counter CoinGecko (0,687 dan 0,064 SOL), sedangkan quote Jupiter
  $100 untuk keduanya membayar ~1,62-1,64 SOL. Quote itu tidak executable
  sebagai satu sell di kurva.

| Token | Top DEX | Real counter $ | Effective depth $ (method) | Size | Old impact | New impact | Proceeds vs real cap | Jupiter impact / route |
|---|---|---:|---|---:|---:|---:|---|---|
| cncbunni | pumpswap | 3,849.92 | 3,850 (counter_liquidity) | $10 | 0.26% | 0.26% | $9.97 fits | 0.88% (Pump.fun Amm) |
| cncbunni | pumpswap | 3,849.92 | 3,850 (counter_liquidity) | $100 | 2.53% | 2.53% | $97.47 fits | 2.69% (Pump.fun Amm) |
| cncbunni | pumpswap | 3,849.92 | 3,850 (counter_liquidity) | $1,000 | 20.62% | 20.62% | $793.81 fits | 17.76% (Pump.fun Amm) |
| HONE | pump-fun | 0.00 | 3,482 (pump_virtual_reserve) | $10 | 99.98% | 0.29% | $9.97 EXCEEDS real reserves | 7.98% (Pump.fun+GoonFi V2+BisonFi) |
| HONE | pump-fun | 0.00 | 3,482 (pump_virtual_reserve) | $100 | 100.00% | 2.79% | $97.21 EXCEEDS real reserves | 10.30% (Pump.fun+Archer+BisonFi) |
| HONE | pump-fun | 0.00 | 3,482 (pump_virtual_reserve) | $1,000 | 100.00% | 22.31% | $776.87 EXCEEDS real reserves | 28.32% (Pump.fun+GoonFi V2+BisonFi) |
| notch | pump-fun | 39.41 | 1,766 (pump_virtual_reserve) | $10 | 20.24% | 0.56% | $9.94 fits | 2.32% (Pump.fun) |
| notch | pump-fun | 39.41 | 1,766 (pump_virtual_reserve) | $100 | 71.73% | 5.36% | $94.64 EXCEEDS real reserves | 7.02% (Pump.fun) |
| notch | pump-fun | 39.41 | 1,766 (pump_virtual_reserve) | $1,000 | 96.21% | 36.15% | $638.47 EXCEEDS real reserves | 37.28% (Pump.fun) |
| rope | pump-fun | 3.62 | 1,728 (pump_virtual_reserve) | $10 | 73.42% | 0.58% | $9.94 EXCEEDS real reserves | 3.01% (Pump.fun) |
| rope | pump-fun | 3.62 | 1,728 (pump_virtual_reserve) | $100 | 96.51% | 5.47% | $94.53 EXCEEDS real reserves | 7.78% (Pump.fun) |
| rope | pump-fun | 3.62 | 1,728 (pump_virtual_reserve) | $1,000 | 99.64% | 36.66% | $633.40 EXCEEDS real reserves | 38.22% (Pump.fun) |
| ALON | pump-fun | 0.00 | 956 (token_side_proxy) | $10 | 100.00% | 1.04% | $9.90 EXCEEDS real reserves | NO_ROUTES_FOUND |
| ALON | pump-fun | 0.00 | 956 (token_side_proxy) | $100 | 100.00% | 9.47% | $90.53 EXCEEDS real reserves | NO_ROUTES_FOUND |
| ALON | pump-fun | 0.00 | 956 (token_side_proxy) | $1,000 | 100.00% | 51.13% | $488.67 EXCEEDS real reserves | NO_ROUTES_FOUND |
| PJ.2.1 | pump-fun | 1,339.26 | 3,075 (pump_virtual_reserve) | $10 | 0.74% | 0.32% | $9.97 fits | TOKEN_NOT_TRADABLE |
| PJ.2.1 | pump-fun | 1,339.26 | 3,075 (pump_virtual_reserve) | $100 | 6.95% | 3.15% | $96.85 fits | TOKEN_NOT_TRADABLE |
| PJ.2.1 | pump-fun | 1,339.26 | 3,075 (pump_virtual_reserve) | $1,000 | 42.75% | 24.54% | $754.62 fits | TOKEN_NOT_TRADABLE |
| BBC | pump-fun | 127.77 | 1,833 (pump_virtual_reserve) | $10 | 7.26% | 0.54% | $9.95 fits | TOKEN_NOT_TRADABLE |
| BBC | pump-fun | 127.77 | 1,833 (pump_virtual_reserve) | $100 | 43.90% | 5.17% | $94.83 fits | TOKEN_NOT_TRADABLE |
| BBC | pump-fun | 127.77 | 1,833 (pump_virtual_reserve) | $1,000 | 88.67% | 35.30% | $646.98 EXCEEDS real reserves | TOKEN_NOT_TRADABLE |
| PINK | pump-fun | 985.30 | 5,037 (pump_virtual_reserve) | $10 | 1.00% | 0.20% | $9.98 fits | TOKEN_NOT_TRADABLE |
| PINK | pump-fun | 985.30 | 5,037 (pump_virtual_reserve) | $100 | 9.21% | 1.95% | $98.05 fits | TOKEN_NOT_TRADABLE |
| PINK | pump-fun | 985.30 | 5,037 (pump_virtual_reserve) | $1,000 | 50.37% | 16.56% | $834.36 fits | TOKEN_NOT_TRADABLE |
| Rock☆ | pump-fun | 22.98 | 119,046 (pump_virtual_reserve) | $10 | 30.32% | 0.01% | $10.00 fits | TOKEN_NOT_TRADABLE |
| Rock☆ | pump-fun | 22.98 | 119,046 (pump_virtual_reserve) | $100 | 81.32% | 0.08% | $99.92 EXCEEDS real reserves | TOKEN_NOT_TRADABLE |
| Rock☆ | pump-fun | 22.98 | 119,046 (pump_virtual_reserve) | $1,000 | 97.75% | 0.83% | $991.67 EXCEEDS real reserves | TOKEN_NOT_TRADABLE |
| duneussy | pump-fun | 204.83 | 949 (pump_virtual_reserve) | $10 | 4.65% | 1.04% | $9.90 fits | TOKEN_NOT_TRADABLE |
| duneussy | pump-fun | 204.83 | 949 (pump_virtual_reserve) | $100 | 32.80% | 9.54% | $90.46 fits | TOKEN_NOT_TRADABLE |
| duneussy | pump-fun | 204.83 | 949 (pump_virtual_reserve) | $1,000 | 83.00% | 51.32% | $486.81 EXCEEDS real reserves | TOKEN_NOT_TRADABLE |

## Bacaan hasil

- Impact baru dekat quote Jupiter di kurva pump.fun ber-quote SOL:
  notch $100 5,36% vs 7,02%, rope 5,47% vs 7,78%, $1.000 selisih ~1-1,6 poin.
  Sisa selisih searah fee kurva (~1%) yang tidak dimodelkan. Bandingkan
  model lama: 71,73% dan 96,51% di $100. Perbaikan impact terbukti.
- HONE ber-quote ANT dan rute Jupiter multi-hop: impact baru 2,79% vs quote
  10,30% di $100. Model satu kurva tidak melihat hop berikutnya; tapi gate
  real-cap tetap memvonis gagal karena real counter ~$0.
- cncbunni (PumpSwap AMM) tidak berubah: 2,53% vs quote 2,69% di $100.
- 6 token TOKEN_NOT_TRADABLE / NO_ROUTES_FOUND di Jupiter. Itu ketiadaan
  rute aggregator, bukan bukti tidak bisa dijual di kurva asalnya. PJ.2.1
  dan BBC lolos model baru di $100 (proceeds muat di real reserves) tapi
  tidak punya rute Jupiter saat cek; label exit kita berarti "bisa keluar
  di pool teratas menurut model", bukan "ada rute aggregator".
- Kesimpulan lama "false negative notch/rope di $100" gugur setelah gate
  real-cap: impact-nya memang lolos, payout-nya tidak bisa dibayar kurva.
  Yang berubah nyata: notch sekarang lolos $10, dan token dengan real
  reserves cukup tapi impact lama kegedean (BBC, PJ.2.1) sekarang lolos $100.
