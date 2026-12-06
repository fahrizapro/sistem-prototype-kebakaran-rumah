# Versi Lanjutan — Simulasi Fuzzy Mamdani di MATLAB

> **Untuk versi sederhana, buka [`README.md`](README.md).**
> Dokumen ini untuk versi lanjutan: banyak file, tabel CSV/XLSX, dan grafik
> peta keputusan/permukaan.

Folder ini berisi simulasi **Fuzzy Mamdani 27 rule** untuk kipas & sprinkler
pada *Sistem Prototype Kebakaran Rumah*. Logikanya **sama persis** dengan:

- [`src/lib/db.ts`](../../src/lib/db.ts) → `membership()`, `RULES`, `evalFuzzy()`
- [`firmware/fireguard_esp32/fireguard_esp32.ino`](../../firmware/fireguard_esp32/fireguard_esp32.ino) → `membership()`, `RULES`, `evalFuzzy()`

Tidak memerlukan **Fuzzy Logic Toolbox** — cukup MATLAB dasar.

## Isi folder

| File | Fungsi |
|------|--------|
| `fuzzy_params.m` | Parameter default (batas himpunan, mode idle) |
| `fuzzy_rules.m` | Rule base 3×3×3 (27 rule) + nama himpunan |
| `mq_membership.m` | Fuzzifikasi: 1 nilai → `[rendah sedang tinggi]` |
| `fuzzy_fireguard.m` | Mesin Mamdani: MIN → MAX → keputusan kipas & sprinkler |
| `fuzzy_mamdani_detail.m` | Semua hasil antara: μ, α tiap rule, agregasi, centroid |
| `print_fuzzy_detail.m` | Cetak perhitungan lengkap satu kasus, langkah demi langkah |
| `demo_fuzzy_fireguard.m` | Demo: contoh keputusan, tabel 27 rule, kurva, peta keputusan |
| `tabel_fuzzy_mamdani.m` | Membuat 4 tabel + simpan CSV/XLSX |
| `fuzzy_sederhana.m` | **Versi sederhana** (lihat [`README.md`](README.md)) |
| `jalankan_semua.m` | Pintu masuk versi sederhana |

## Cara menjalankan lengkap

### 1) Siapkan MATLAB

- MATLAB **R2016b atau lebih baru** (agar local function di script didukung).
- **Tidak perlu Fuzzy Logic Toolbox** — cukup MATLAB dasar.
- Bisa juga memakai **MATLAB Online** (lihat bagian bawah).

### 2) Buka folder `docs/matlab`

Di MATLAB, ubah **Current Folder** ke folder `docs/matlab`, atau ketik di
Command Window:

```matlab
cd('D:\FAHRIZA\JOKI\Kebakaran\WEB\project\docs\matlab')
```

Sesuaikan path dengan lokasi proyek Anda. Cek bahwa file sudah terbaca:

```matlab
pwd
dir *.m
```

Pastikan file versi lanjutan ada.

### 3) Jalankan versi lanjutan

```matlab
demo_fuzzy_fireguard    % grafik + tabel 27 rule
tabel_fuzzy_mamdani     % 4 tabel + simpan CSV/XLSX
```

Hasil tabel ada di folder:

```text
docs/matlab/output/
├── tabel_27_rule.csv
├── tabel_perhitungan.csv
├── tabel_rule_aktif.csv
├── tabel_alpha_contoh.csv
└── tabel_fuzzy_mamdani.xlsx
```

### 4) Menjalankan bagian tertentu

```matlab
print_fuzzy_detail(58, 350, 700)   % perhitungan satu kasus
tabel_fuzzy_mamdani                % tabel + CSV/XLSX
demo_fuzzy_fireguard               % grafik + tabel 27 rule
```

Perhitungan dengan nilai lain:

```matlab
print_fuzzy_detail(30, 300, 400)   % udara bersih
print_fuzzy_detail(65, 1200, 4000) % kebakaran
```

Mengubah parameter:

```matlab
p = fuzzy_params();
p.temp_bahaya = 60;
p.gas_tinggi  = 2500;
print_fuzzy_detail(58, 350, 700, p);
```

Mengambil hasil antaranya:

```matlab
d = fuzzy_mamdani_detail(58, 350, 700);
disp(d.mu)          % derajat keanggotaan
disp(d.rules)       % 27 rule + alpha
disp(d.active)      % rule yang aktif saja
d.wFlow, d.wBoost, d.fan, d.sprinkler, d.crisp
```

### 5) Memakai MATLAB Online

1. Buka <https://matlab.mathworks.com> dan login.
2. Upload folder `docs/matlab` ke MATLAB Drive.
3. Buka folder tersebut di MATLAB Online (Current Folder).
4. Jalankan `demo_fuzzy_fireguard` lalu `tabel_fuzzy_mamdani`.

### 6) Troubleshooting

| Gejala | Penyebab & solusi |
|--------|-------------------|
| `Undefined function 'fuzzy_params'` | Current Folder belum di `docs/matlab`. Jalankan `cd` ke folder itu, atau `addpath(pwd)`. |
| `Undefined function 'jalankan_semua'` | Sama — folder `docs/matlab` belum aktif. |
| `Undefined function 'tabel_fuzzy_mamdani'` | File `.m` tidak ada / folder salah. Cek `dir *.m`. |
| Gagal menulis `.xlsx` | Excel tidak tersedia atau file sedang dibuka. CSV tetap tersimpan; tutup Excel lalu ulangi. |
| `Local function ... not supported` | MATLAB terlalu lama (< R2016b). Upgrade MATLAB. |
| Grafik tidak muncul | Jalankan `demo_fuzzy_fireguard` lagi; pastikan tidak ada `close all` setelahnya. |
| Angka berbeda dari web/firmware | Pastikan parameter `fuzzy_params` sama dengan Pengaturan di web. |

> Catatan: `jalankan_semua` menjalankan **versi sederhana**
> (`fuzzy_sederhana`). Untuk versi lanjutan, jalankan `demo_fuzzy_fireguard`
> lalu `tabel_fuzzy_mamdani`.

## Tahapan Mamdani yang dihitung

1. **Fuzzifikasi** — setiap input diubah menjadi derajat keanggotaan
   `[rendah sedang tinggi]`. Overlap `d = (H − L)/4`; puncak himpunan tengah
   `M = (L + H)/2`.
2. **Evaluasi rule** — untuk 27 rule:
   `α = MIN(μ_suhu, μ_asap, μ_gas)`.
3. **Agregasi** — `wFlow = MAX(α rule FLOW)`,
   `wBoost = MAX(α rule BOOST / BOOST+sprinkler)`.
   Sprinkler menyala bila ada rule `B+S` dengan `α > 0`.
4. **Defuzzifikasi** — sistem memakai **diskrit/argmax**:
   `BOOST` jika `wBoost > wFlow`; `FLOW` jika `wFlow > 0` dan mode idle `flow`;
   selain itu `OFF`.
   Sebagai cross-check, script juga menampilkan **centroid pada output singleton**
   `FLOW = 1`, `BOOST = 2`:
   `crisp = (1·wFlow + 2·wBoost) / (wFlow + wBoost)`.
   Hasilnya ekuivalen: `crisp > 1,5` ⇔ `wBoost > wFlow`.

## Contoh perhitungan lengkap

Kasus **suhu 58 °C, asap 350 ppm, gas 700 ppm**:

```text
1) FUZZIFIKASI
   Suhu x = 58.00 | L = 35.00 H = 55.00 M = 45.00 d = 5.00
        mu: AMAN = 0.000 | WASPADA = 0.000 | BAHAYA = 1.000
   Asap x = 350.00 | L = 400.00 H = 600.00 M = 500.00 d = 50.00
        mu: RENDAH = 1.000 | SEDANG = 0.000 | TINGGI = 0.000
   Gas  x = 700.00 | L = 500.00 H = 2000.00 M = 1250.00 d = 375.00
        mu: RENDAH = 0.467 | SEDANG = 0.267 | TINGGI = 0.000

2) EVALUASI RULE (alpha = MIN)
   No 7   Gas RENDAH  Suhu BAHAYA  Asap RENDAH  alpha = 0.467  BOOST
   No 16  Gas SEDANG  Suhu BAHAYA  Asap RENDAH  alpha = 0.267  BOOST + sprinkler

3) AGREGASI
   wFlow  = 0.000
   wBoost = 0.467
   Sprinkler = NYALA

4) DEFUZZIFIKASI
   centroid = (1*0.000 + 2*0.467) / (0.000 + 0.467) = 2.000
   Centroid 2.000 -> BOOST
   Kipas = BOOST | Sprinkler = NYALA
```

## Output tabel

`tabel_fuzzy_mamdani` menampilkan dan menyimpan:

| Tabel | Isi | File |
|-------|-----|------|
| Tabel 1 | 27 rule pada titik puncak himpunan | `output/tabel_27_rule.csv` |
| Tabel 2 | Ringkasan perhitungan 5 kasus (μ, wFlow, wBoost, centroid, keputusan) | `output/tabel_perhitungan.csv` |
| Tabel 3 | Rule aktif untuk setiap kasus (No, α, konsekuen) | `output/tabel_rule_aktif.csv` |
| Tabel 4 | α seluruh 27 rule untuk contoh 58 °C / 350 ppm / 700 ppm | `output/tabel_alpha_contoh.csv` |

Tabel 1–3 juga digabung ke `output/tabel_fuzzy_mamdani.xlsx` (3 sheet) bila
MATLAB mendukung penulisan XLSX.

### Tabel 1 — 27 rule

| Suhu | Gas | Asap RENDAH | Asap SEDANG | Asap TINGGI |
|------|-----|-------------|-------------|-------------|
| AMAN | RENDAH | F | F | B |
| AMAN | SEDANG | F | B | B |
| AMAN | TINGGI | B | B | B |
| WASPADA | RENDAH | F | F | B |
| WASPADA | SEDANG | B | B | B |
| WASPADA | TINGGI | B | B | B |
| BAHAYA | RENDAH | B | B | B+S |
| BAHAYA | SEDANG | B+S | B+S | B+S |
| BAHAYA | TINGGI | B+S | B+S | B+S |

`F` = FLOW, `B` = BOOST, `B+S` = BOOST + sprinkler.

### Tabel 2 — contoh ringkasan

| Kondisi | Suhu | Asap | Gas | wFlow | wBoost | Centroid | Kipas | Sprinkler |
|---------|-----:|-----:|----:|------:|-------:|---------:|-------|-----------|
| udara bersih | 30 | 300 | 400 | 1,000 | 0,000 | 1,000 | FLOW | mati |
| asap sedang | 32 | 550 | 600 | 0,500 | 0,133 | 1,211 | FLOW | mati |
| gas LPG tinggi | 33 | 400 | 2600 | 0,000 | 1,000 | 2,000 | BOOST | mati |
| suhu tinggi | 58 | 350 | 700 | 0,000 | 0,467 | 2,000 | BOOST | **nyala** |
| kebakaran | 65 | 1200 | 4000 | 0,000 | 1,000 | 2,000 | BOOST | **nyala** |

## Mengubah parameter

```matlab
p = fuzzy_params();
p.temp_bahaya  = 60;
p.gas_tinggi   = 2500;

[fan, wF, wB, spr, mu, crisp] = fuzzy_fireguard(58, 350, 700, p);
print_fuzzy_detail(58, 350, 700, p);
```

Nilai default sama dengan `DEFAULT_SETTINGS` di web. Bila `fan_idle_mode`
diubah ke `'off'`, kipas hanya menyala saat ada rule BOOST yang aktif
(FLOW tidak menyalakan kipas).

## Catatan

- `wFlow`/`wBoost` adalah hasil agregasi **MAX** dari bobot tiap rule.
- Sprinkler di firmware tetap menunggu `sprinkler_delay` sebelum relay menyala.
- Ingin tampilan interaktif `ruleview`, `plotmf`, atau `gensurf` dari Fuzzy Logic
  Toolbox? File `.fis` bisa dibuatkan terpisah — mesin di folder ini tetap
  menjadi acuan angka yang dipakai firmware.
