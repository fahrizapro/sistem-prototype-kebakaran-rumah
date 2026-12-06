# Fuzzy Mamdani Sederhana (MATLAB)

Satu file, satu figure. Isinya hanya:

1. **Fungsi keanggotaan**
2. **Perhitungan 27 rule**
3. **Agregasi**
4. **Defuzzifikasi**
5. **Hasil**

Logikanya sama dengan firmware/web, tetapi dibuat sesederhana mungkin.

## File yang perlu dibuka

| File | Fungsi |
|------|--------|
| `fuzzy_sederhana.m` | **Program utama** — semua perhitungan ada di sini |
| `jalankan_semua.m` | Pintu masuk: cukup jalankan ini |
| `LANJUTAN.md` | Versi lanjutan (tabel CSV/XLSX, banyak grafik) — **opsional** |

File `.m` lain di folder ini adalah versi lanjutan. Untuk versi sederhana,
**tidak perlu dibuka**.

## Cara menjalankan

1. Buka MATLAB (**R2016b atau lebih baru**). Tidak perlu Fuzzy Logic Toolbox.
2. Ubah **Current Folder** ke folder `docs/matlab`, atau ketik:

```matlab
cd('D:\FAHRIZA\JOKI\Kebakaran\WEB\project\docs\matlab')
```

3. Jalankan:

```matlab
jalankan_semua
```

atau langsung:

```matlab
fuzzy_sederhana
```

## Yang muncul

**1 figure** — kurva fungsi keanggotaan:

- Suhu: AMAN / WASPADA / BAHAYA
- Asap MQ-2: RENDAH / SEDANG / TINGGI
- Gas MQ-6: RENDAH / SEDANG / TINGGI
- Garis putus-putus = nilai input yang dihitung

**Command Window**:

```text
1) FUNGSI KEANGGOTAAN
2) PERHITUNGAN 27 RULE (alpha = MIN)
3) AGREGASI (wFlow, wBoost)
4) DEFUZZIFIKASI (crisp)
5) HASIL (kipas + sprinkler)
```

## Contoh hasil

Untuk input **58 °C / 350 ppm / 700 ppm**:

| Tahap | Hasil |
|-------|-------|
| μ Suhu | AMAN 0,000 · WASPADA 0,000 · BAHAYA **1,000** |
| μ Asap | RENDAH **1,000** · SEDANG 0,000 · TINGGI 0,000 |
| μ Gas | RENDAH 0,467 · SEDANG 0,267 · TINGGI 0,000 |
| Rule aktif | No. 7 α=0,467 BOOST; No. 16 α=0,267 BOOST+SPR |
| Agregasi | wFlow = 0,000 · wBoost = 0,467 |
| Defuzzifikasi | crisp = (1·0 + 2·0,467) / 0,467 = **2,000** |
| Hasil | Kipas **BOOST** · Sprinkler **NYALA** |

## Mengubah input

Edit bagian `2) INPUT` di `fuzzy_sederhana.m`:

```matlab
temp  = 58;    % suhu (C)
smoke = 350;   % asap MQ-2 (ppm)
gas   = 700;   % gas MQ-6 (ppm)
```

Batas himpunan ada di bagian `1) PARAMETER`:

```matlab
temp_aman    = 35;    temp_bahaya  = 55;
smoke_rendah = 400;   smoke_tinggi = 600;
gas_rendah   = 500;   gas_tinggi   = 2000;
fan_idle_flow = true;
```

## Rumus singkat

- **Fungsi keanggotaan**: `M = (L+H)/2`, `d = (H−L)/4`
  - rendah: 1 sampai `L`, turun ke 0 di `L+d`
  - sedang: segitiga `L → M → H`
  - tinggi: 0 sampai `H−d`, naik ke 1 di `H`
- **Rule**: `α = MIN(μ_suhu, μ_asap, μ_gas)`
- **Agregasi**: `wFlow = MAX(α FLOW)`, `wBoost = MAX(α BOOST/BOOST+SPR)`
- **Defuzzifikasi**: `crisp = (1·wFlow + 2·wBoost) / (wFlow + wBoost)`
- **Keputusan**: `BOOST` jika `wBoost > wFlow`; `FLOW` jika `wFlow > 0`;
  selain itu `OFF`. Sprinkler menyala jika ada rule `BOOST+SPR` yang aktif.

## Troubleshooting

| Gejala | Solusi |
|--------|--------|
| `Undefined function 'fuzzy_sederhana'` | Current Folder belum di `docs/matlab`. Jalankan `cd` ke folder itu. |
| `Undefined function 'jalankan_semua'` | Sama — folder `docs/matlab` belum aktif. |
| `Local function ... not supported` | MATLAB terlalu lama (< R2016b). Upgrade. |
| Grafik tidak muncul | Jalankan `fuzzy_sederhana` lagi. |

> Ingin versi lengkap (tabel CSV/XLSX, peta keputusan, permukaan bobot)?
> Lihat [`LANJUTAN.md`](LANJUTAN.md).
