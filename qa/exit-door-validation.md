# Validasi Exit Door — 10 token sampel

Tanggal cek: 11 Des 2026, 10:22–10:25 UTC. Snapshot yang divalidasi:
`data/snapshot.json` generated 11 Des 2026 10:16 UTC, jadi selisih waktu
hanya sekitar 6–9 menit. Data snapshot tidak diubah.

## Cara memilih sampel

Purposive, bukan acak: semua pump.fun, campuran alive/zombie/dead dari
kohort 7d dan 30d, sengaja memasukkan kasus tepi (alive yang lolos exit,
alive dengan likuiditas sisi lawan nyaris nol, zombie yang lolos exit $10,
dead dengan likuiditas sisi lawan masih ada). Hasilnya menguji model,
bukan mengestimasi ulang rate populasi.

## Sumber pembanding

1. GeckoTerminal API publik, tanpa login:
   `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/{address}?include=top_pools`
   (dan `.../tokens/{address}/pools` untuk ALON).
2. CoinGecko connector:
   `python3 ~/workspace/custom-connectors/custom.coingecko/bin/coingecko_get.py '/api/v3/onchain/networks/solana/tokens/{address}?include=top_pools&include_composition=true'`
   (ALON perlu tambahan `include_inactive_source=true`, sama seperti pipeline).
3. Quote publik tanpa wallet: Jupiter lite API (keyless)
   `GET https://lite-api.jup.ag/swap/v1/quote` — jual token senilai
   $10/$100/$1.000 (ukuran dari harga CoinGecko saat cek) ke wSOL,
   `slippageBps=1000`. Tidak ada wallet, tidak ada tanda tangan transaksi.

Catatan kejujuran sumber: GeckoTerminal adalah produk CoinGecko, jadi
angka GT dan CG identik di semua token sampel. Itu cek konsistensi dan
kesegaran, bukan indexer independen. Pemeriksaan yang benar-benar
independen di sini adalah quote Jupiter. GT publik juga tidak memberi
komposisi likuiditas sisi lawan maupun `last_trade_timestamp`; sisi lawan
diambil dari CG `include_composition=true`.

Model kita (snapshot.py): lolos exit $S bila traded 24 jam, unique
traders 24 jam ≥ 10, dan impact konstan-produk S/(L+S) ≤ 10%, dengan
L = likuiditas sisi lawan top pool.

## Tabel 1 — Snapshot vs cek ulang (GT/CG, ~6–9 menit kemudian)

| Token | Kohort/status | Alamat | Reserve snapshot → cek | Volume 24h snapshot → cek | Traders | Sisi lawan (L) snapshot → cek |
|---|---|---|---|---|---|---|
| cncbunni | 7d alive | `8nH58gG6D4UXWdEtjp9Vt58y8MQPzSyafYnVPEC3ADBK` | $8,896.56 → $8,908.94 (+0.14%) | $9,995.07 → $9,925.87 (−0.69%) | 96 → 96 | $3,872.12 → $3,960.01 (+2.27%) |
| HONE | 7d alive | `8MAVpMV5C6eVwXH2xLZk6TuG5M9ioE3L3PZL8L8cpump` | $2,500.81 → $2,500.81 (0.00%) | $164.66 → $164.66 (0.00%) | 1 → 1 | $0.0017 → $0.0017 (0.00%) |
| notch | 7d alive | `HVfi7UgahU4aGQMZ3BFN5t2WnwVyFWYoSpAkV37Wpump` | $1,335.01 → $1,335.62 (+0.05%) | $176.03 → $176.03 (0.00%) | 52 → 52 | $39.55 → $39.57 (+0.05%) |
| rope | 7d zombie | `B1uaxXjipMbxvfrpiAM6nmUXF61yixHjiKA8gbTKpump` | $1,282.23 → $1,282.23 (0.00%) | $9.74 → $9.74 (0.00%) | 34 → 34 | $3.69 → $3.69 (0.00%) |
| ALON | 7d dead | `BhkAm9wRssa6C8fCkJBMy9m7zTi7rWdb8HpYY1Kcpump` | $955.69 → $955.69 (0.00%) | $0 → $0 | 0 → 0 | ~$0.00000006 → sama |
| PJ.2.1 | 30d alive | `8N7tywcjWmgt6wvPBinEdnQbNo2t9psgqNprkMNQpump` | $2,986.29 → $2,991.31 (+0.17%) | $5,170.39 → $5,170.39 (0.00%) | 58 → 58 | $1,342.13 → $1,344.38 (+0.17%) |
| BBC | 30d zombie | `UyfkHsHiqr3UnJ2kFvzuTRMBdeSAi1TisXdFgz5pump` | $1,461.38 → $1,461.38 (0.00%) | $1.67 → $1.67 (0.00%) | 10 → 10 | $127.77 → $127.77 (0.00%) |
| PINK | 30d zombie | `BQpasyeVfg9893867A1uor57kYxZmTuPfsJ15mEzboob` | $4,288.62 → $4,288.62 (0.00%) | $0.46 → $0.46 (0.00%) | 2 → 2 | $985.30 → $985.30 (0.00%) |
| Rock☆ | 30d zombie | `HHw6DwCSjgUPUHvTAVeWUUbua7ap7FRG8h7HA6sqpump` | $91,273.65 → $91,273.65 (0.00%) | $0 → $0 | 0 → 0 | $22.98 → $22.98 (0.00%) |
| duneussy | 30d dead | `6tuUKyZzf72LfwSDSzuCuf1845vcNwCzmVuEnCkCpump` | $836.36 → $837.76 (+0.17%) | $73.45 → $73.45 (0.00%) | 3 → 3 | $205.16 → $205.51 (+0.17%) |

Status alive/zombie/dead tidak berubah untuk 10/10 token bila aturan
yang sama diterapkan ke angka cek ulang. Selisih terbesar: sisi lawan
cncbunni +2.27% (token aktif, harga bergerak), volume cncbunni −0.69%.
Sisanya ≤0.17% atau persis sama. ALON sempat terlihat "tidak ada top
pool" di endpoint token biasa; dengan `include_inactive_source=true`
pool-nya muncul dan angkanya persis sama dengan snapshot, jadi itu
perilaku endpoint, bukan data hilang.

## Tabel 2 — Estimasi model vs quote Jupiter

Impact model = S/(L+S) dari L snapshot. Impact Jupiter =
`priceImpactPct` quote jual ke wSOL. "Lolos model" sudah termasuk gate
traded + ≥10 traders.

| Token | Lolos model $10/$100/$1k | Impact model $10/$100/$1k | Impact Jupiter $10/$100/$1k | Hasil quote Jupiter |
|---|---|---|---|---|
| cncbunni (alive, lulus ke PumpSwap) | ya/ya/tidak | 0.26% / 2.52% / 20.52% | 0.82% / 2.62% / 17.71% | rute Pump.fun Amm; $100 → $97.24 |
| HONE (alive, bonding curve) | tidak/tidak/tidak | 99.98% / ~100% / ~100% | 7.74% / 10.09% / 28.11% | rute multi-hop; $100 → $89.68 |
| notch (alive, bonding curve) | tidak/tidak/tidak | 20.18% / 71.66% / 96.20% | 2.22% / 6.94% / 37.21% | rute Pump.fun; $100 → $93.07 |
| rope (zombie, bonding curve) | tidak/tidak/tidak | 73.05% / 96.44% / 99.63% | 2.93% / 7.78% / 38.44% | rute Pump.fun; $100 → $94.10 |
| ALON (dead) | tidak/tidak/tidak | ~100% / ~100% / ~100% | — | `NO_ROUTES_FOUND` di semua ukuran |
| PJ.2.1 (alive, bonding curve) | ya/ya/tidak | 0.74% / 6.93% / 42.70% | 1.56% / 4.36% / 25.48% | rute Pump.fun; $100 → $95.06 |
| BBC (zombie, bonding curve) | ya/tidak/tidak | 7.26% / 43.90% / 88.67% | — | `TOKEN_NOT_TRADABLE` di semua ukuran |
| PINK (zombie, bonding curve) | tidak/tidak/tidak | 1.00% / 9.21% / 50.37% | — | `TOKEN_NOT_TRADABLE` di semua ukuran |
| Rock☆ (zombie, bonding curve) | tidak/tidak/tidak | 30.32% / 81.32% / 97.75% | — | `TOKEN_NOT_TRADABLE` di semua ukuran |
| duneussy (dead, bonding curve) | tidak/tidak/tidak | 4.65% / 32.77% / 82.98% | — | `TOKEN_NOT_TRADABLE` di semua ukuran |

## Temuan

1. **Angka dasar snapshot akurat.** Reserve, volume, traders, dan status
   cocok dengan cek ulang menit yang sama (selisih terbesar di atas).
   Masalahnya bukan di data, tapi di rumus impact.
2. **Rumus S/(L+S) meleset jauh di bonding curve pump.fun.** L di sana
   adalah SOL riil di kurva, sedangkan kedalaman efektif kurva memakai
   virtual reserve, jadi impact sebenarnya jauh lebih kecil. Contoh
   $100: rope model 96.44% vs Jupiter 7.78%; notch 71.66% vs 6.94%;
   HONE ~100% vs 10.09%. Selisih terbesar sekitar 90 poin persentase.
   Aggregator juga bisa merutekan lewat pool lain di luar top pool
   (HONE multi-hop), yang tidak dilihat model.
3. **Di AMM hasil graduasi rumus masuk akal.** cncbunni (PumpSwap)
   $100: model 2.52% vs Jupiter 2.62%. PJ.2.1 yang masih di bonding
   curve tapi L-nya besar juga searah, walau model tetap lebih pesimis
   (6.93% vs 4.36% di $100; 42.70% vs 25.48% di $1,000).
4. **Ada false negative yang nyata.** notch (52 traders) dan rope
   (34 traders) gagal exit $100 di model, padahal quote Jupiter
   menunjukkan impact 6.94% dan 7.78% — di bawah ambang 10% dan gate
   traders lolos. HONE juga bisa exit $10 secara impact (7.74%) tapi
   tetap gagal gate traders (1 trader), jadi label tidak-lolosnya
   bertahan karena alasan lain.
5. **Ada false positive terhadap aggregator.** BBC adalah satu-satunya
   token non-alive yang lolos exit $10 di snapshot, tapi Jupiter
   menolaknya sebagai `TOKEN_NOT_TRADABLE`. Itu bukan bukti token tidak
   bisa dijual langsung di pump.fun; itu bukti tidak ada rute
   aggregator. PINK dan duneussy sebaliknya: impact matematis $10
   kecil (1.00% dan 4.65%) tapi gate traders/traded gagal dan Jupiter
   juga tidak memberi rute, jadi kesimpulan "tidak bisa exit" konsisten
   untuk keduanya. ALON dan Rock☆ konsisten tidak bisa exit.
6. **Reserve bukan likuiditas yang bisa dijual.** Reserve top pool
   didominasi sisi token: Rock☆ reserve $91,273.65 tapi sisi lawan
   hanya $22.98 (0.03%); HONE reserve $2,500.81 tapi sisi lawan
   $0.0017. Label alive/zombie memakai reserve total, jadi "alive"
   tidak berarti ada uang lawan, dan sebaliknya sisi lawan nyaris nol
   di bonding curve tidak berarti tidak bisa dijual (poin 2).

## Kesimpulan model

Rate exit yang diterbitkan adalah **batas bawah (lower bound)**,
terutama untuk token yang masih di bonding curve: rumus impact terlalu
pesimis di sana, jadi sebagian token yang sebenarnya bisa exit $10/$100
terhitung gagal. Untuk token yang sudah lulus ke AMM biasa, estimasi
dekat dengan quote aggregator pada sampel ini. Arah temuan utama
("masih trading ≠ bisa keluar") tidak terbalik oleh validasi ini, tapi
angka exit absolutnya tidak boleh dibaca sebagai peluang exit
sebenarnya.

Perbaikan yang dilakukan dari validasi ini (label/limit saja, data
snapshot dan pipeline tidak diubah):

- `index.html` dan `README.md`: definisi dead diperbaiki sesuai kode
  (`reserve < $1,000`, berapa pun volumenya; sebelumnya tertulis
  "below both" yang tidak sama dengan `snapshot.py`).
- `index.html` dan `README.md`: exit disebut estimasi konservatif /
  batas bawah, dengan alasan virtual reserve bonding curve dan contoh
  angka validasi ini; reserve dijelaskan mencakup sisi token.

Rekomendasi sebelum submit, di luar cakupan perbaikan label ini:
ganti L dengan kedalaman efektif (virtual reserve kurva) atau validasi
berbasis quote, lalu jalankan ulang snapshot. Selama belum, jangan
klaim rate exit sebagai angka pasti di video/post.
