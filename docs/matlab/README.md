# Simulasi Fuzzy di MATLAB

Folder ini berisi simulasi **Fuzzy Mamdani 27 rule** untuk kipas & sprinkler
pada *Sistem Prototype Kebakaran Rumah*. Logikanya **sama persis** dengan:

- [`src/lib/db.ts`](../../src/lib/db.ts) → `membership()`, `RULES`, `evalFuzzy()`
- [`firmware/fireguard_esp32/fireguard_esp32.ino`](../../firmware/fireguard_esp32/fireguard_esp32.ino) → `membership()`, `RULES`, `evalFuzzy()`

Tidak memerlukan **Fuzzy Logic Toolbox** — cukup MATLAB dasar.

## Isi folder

| File | Fungsi |
|------|--------|
| `mq_membership.m` | Fuzzifikasi: 1 nilai → derajat keanggotaan `[rendah sedang tinggi]` |
| `fuzzy_fireguard.m` | Mesin Mamdani: MIN antar-input → MAX antar-rule → keputusan kipas & sprinkler |
| `demo_fuzzy_fireguard.m` | Demo: contoh keputusan, tabel 27 rule, kurva keanggotaan, peta keputusan, permukaan bobot |

## Cara menjalankan

Di MATLAB:

```matlab
cd docs/matlab
demo_fuzzy_fireguard
```

Atau panggil mesinnya langsung:

```matlab
[fan, wFlow, wBoost, sprinkler] = fuzzy_fireguard(30, 300, 400)
% fan = 'flow', wFlow = 1, wBoost = 0, sprinkler = false

[fan, wFlow, wBoost, sprinkler] = fuzzy_fireguard(65, 1200, 4000)
% fan = 'boost', wFlow = 0, wBoost = 1, sprinkler = true
```

## Output yang diharapkan

Contoh keputusan:

| Kondisi | Suhu | Asap | Gas | wFlow | wBoost | Kipas | Sprinkler |
|---------|-----:|-----:|----:|------:|-------:|-------|-----------|
| udara bersih | 30 | 300 | 400 | 1,00 | 0,00 | flow | mati |
| asap sedang | 32 | 550 | 600 | 0,50 | 0,13 | flow | mati |
| gas LPG tinggi | 33 | 400 | 2600 | 0,00 | 1,00 | boost | mati |
| suhu tinggi | 58 | 350 | 700 | 0,00 | 0,47 | boost | **nyala** |
| kebakaran | 65 | 1200 | 4000 | 0,00 | 1,00 | boost | **nyala** |

Tabel 27 rule (diuji tepat di puncak tiap himpunan):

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

## Mengubah parameter

Semua batas himpunan bisa diubah lewat struct `p`:

```matlab
p = struct( ...
    'temp_aman',    35, ...
    'temp_bahaya',  55, ...
    'smoke_rendah', 400, ...
    'smoke_tinggi', 600, ...
    'gas_rendah',   500, ...
    'gas_tinggi',   2000, ...
    'fan_idle_mode', 'flow');   % 'flow' atau 'off'

[fan, wF, wB, spr, mu] = fuzzy_fireguard(45, 500, 1250, p);
```

Nilai default di atas sama dengan `DEFAULT_SETTINGS` di web. Bila `fan_idle_mode`
diubah ke `'off'`, kipas hanya menyala saat ada rule BOOST/FLOW yang aktif.

## Catatan

- `wFlow` dan `wBoost` adalah hasil agregasi **MAX** dari bobot tiap rule.
- Kipas **BOOST** bila `wBoost > wFlow`; **FLOW** bila `wFlow > 0` dan mode idle
  `flow`; selain itu **OFF**.
- Sprinkler **nyala** bila ada rule `B+S` yang bobotnya > 0 (di firmware tetap
  menunggu `sprinkler_delay`).
- Ingin tampilan interaktif `ruleview`, `plotmf`, atau `gensurf` dari Fuzzy Logic
  Toolbox? File `.fis` bisa dibuatkan terpisah — mesin di folder ini tetap menjadi
  acuan angka yang dipakai firmware.
