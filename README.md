<div align="center">

# 🔥 Sistem Prototype Kebakaran Rumah

**Sistem Pemantau & Pemadam Kebakaran Griya**  
dengan Deteksi Api 4 Titik, Fuzzy Mamdani, dan Notifikasi Telegram Berbasis IoT

<br>

| | |
|---|---|
| **👤 Developer** |  |
| **📡 Perangkat** | ESP32-S3 · FreeRTOS Dual-Core · Multi-Device |
| **🌐 Web** | React + TypeScript + Tailwind · Firebase Hosting |
| **📊 Database** | Firebase Realtime Database *(region Asia-Southeast1)* |
| **📅 Tahun** | 2026 |

<br>

[![ESP32-S3](https://img.shields.io/badge/Hardware-ESP32--S3--DevKit-E7352C?logo=espressif&logoColor=white)](https://www.espressif.com/)
[![FreeRTOS](https://img.shields.io/badge/RTOS-FreeRTOS_Dual--Core-00979D?logo=freebsd&logoColor=white)](https://www.freertos.org/)
[![React](https://img.shields.io/badge/Web-React_18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Firebase](https://img.shields.io/badge/Backend-Firebase_RTDB-FFCA28?logo=firebase&logoColor=black)](https://firebase.google.com/)
[![GitHub last commit](https://img.shields.io/github/last-commit/fahrizapro/sistem-prototype-kebakaran-rumah)](https://github.com/fahrizapro/sistem-prototype-kebakaran-rumah/commits/main)

**🔗 Demo Live:** https://monitoringkebakaranrumah.web.app

</div>

---

## 📋 Daftar Isi

- [✨ Fitur](#-fitur)
- [🏗️ Arsitektur Sistem](#️-arsitektur-sistem)
- [🔌 Perangkat Keras](#-perangkat-keras)
- [📡 Alur Data](#-alur-data)
- [🗄️ Struktur Database](#️-struktur-database)
- [📁 Struktur Proyek](#-struktur-proyek)
- [💻 Perangkat Lunak](#-perangkat-lunak)
- [🚀 Cara Pakai](#-cara-pakai)
- [⚙️ Logika Kontrol](#️-logika-kontrol)
- [🧯 Troubleshooting](#-troubleshooting)
- [📄 Catatan Lisensi](#-catatan-lisensi)

---

## ✨ Fitur

### Dashboard Web

| # | Fitur | Detail |
|---|-------|--------|
| 1 | 🌡️ **Monitoring Realtime** | Suhu (DS18B20, 1 desimal), asap MQ-2 (ppm), gas MQ-6 (ppm), deteksi api di **4 titik ruangan** |
| 2 | 🚦 **Status Otomatis** | Badge **AMAN / WASPADA / BAHAYA** — dihitung identik di web & firmware, lengkap dengan alasan (reason) |
| 3 | 🎛️ **Kontrol Aktuator** | 4 sprinkler (Auto / Manual ON / Manual OFF) + kipas blower (Auto / Manual **FLOW** / Manual **BOOST**) |
| 4 | 🟢 **Indikator Online/Offline** | Deteksi *heartbeat* per device dari aliran `updated_at` (ambang 15 detik) + keterangan "update N dtk lalu" |
| 5 | 📊 **Grafik Fuzzy** | Visualisasi himpunan keanggotaan Mamdani (suhu/asap/gas) di modal **Informasi** — tanpa label bertumpuk |
| 6 | 📜 **Log Kejadian** | Riwayat event per device dengan severity (info/warning/danger) & timestamp |
| 7 | 📱 **Notifikasi Telegram** | Konfigurasi bot token + hingga beberapa penerima langsung dari web, tombol **Kirim Uji** |
| 8 | 🏠 **Multi-Device** | Manajemen device dinamis (tambah/hapus/ganti nama) — semua ESP32 memakai firmware yang sama, hanya beda `DEVICE_ID` |
| 9 | ⚙️ **Pengaturan Terpandu** | Slider ambang sensor & parameter fuzzy dengan hint singkat (mobile-friendly, tidak overflow) |
| 10 | 🌓 **Dark Mode UI** | Tailwind tokens, responsif Android & desktop |

### Firmware ESP32-S3 (FreeRTOS Dual-Core)

| # | Fitur | Detail |
|---|-------|--------|
| 1 | 🧵 **3 Task FreeRTOS** | `taskKontrol` (core 1/APP — sensor + fuzzy + aktuator), `taskKomunikasi` (core 0/PRO — WiFi + RTDB + Telegram), `taskLayar` (core 0, prioritas 1 — OLED SSD1306), sinkronisasi via mutex + antrean |
| 2 | 🔥 **Deteksi Api 4 Titik** | Sensor api analog via **ADS1115** 16-bit (±4.096V, 250 SPS) — channel 0–3 |
| 3 | 🧮 **Fuzzy Mamdani** | 3 input × 3 himpunan × 27 rule, MIN–MAX, defuzzifikasi diskrit → kipas FLOW/BOOST — **identik dengan `evalFuzzy()` web** |
| 4 | ⏱️ **Trigger Keras Api & Gas** | Api di titik i → sprinkler i & kipas BOOST **langsung aktif**; gas ≥ threshold → kipas BOOST **langsung** (tanpa delay); slider delay hanya jalur fuzzy asap; bertahan `fan_duration` setelah pemicu hilang |
| 5 | 🎚️ **Auto-Baseline Sensor Api** | Threshold otomatis dari udara bersih saat boot (`FIRE_THRESHOLD_AUTO`), margin ±2000 counts |
| 6 | 🧪 **Kalibrasi MQ Otomatis** | Kurva datasheet LPG + auto-R0 saat boot (timeout 90 dtk, fallback R0 = 10 kΩ) |
| 7 | 🔔 **Buzzer Denyut** | Buzzer berdenyut 500 ms on/off saat BAHAYA (driver BC548, active-HIGH) |
| 8 | ✉️ **Telegram** | Alert perubahan level ke semua penerima (HTML), kirim pertama tanpa cooldown, cooldown 10 dtk |
| 9 | 🛡️ **Safety Auto-Switch** | Saat **BAHAYA**, semua aktuator mode manual dipaksa kembali ke **AUTO** (PATCH RTDB + reset perintah lokal) — manual tidak boleh memblokir pemadam |
| 10 | 💓 **Heartbeat 1 Detik** | Status dikirim tiap 1 dtk → web menandai device Online/Offline |
| 11 | 📺 **Layar OLED SSD1306 128x64** | Animasi koneksi WiFi → splash "Sistem Prototype Kebakaran Rumah" + IP (3 dtk) → layar utama 2 baris: **"Rumah A Aman"** / **BAHAYA** + jenis & letak ("API TITIK 2") dengan animasi api berkedip / asap naik; nama ikut meta RTDB; bus I2C kedua (SDA 6, SCL 7) |

---

## 🏗️ Arsitektur Sistem

```mermaid
graph TB
    subgraph "🏠 Lingkungan Rumah"
        F1["🔥 Sensor Api 1<br><i>ADS CH0</i>"]
        F2["🔥 Sensor Api 2<br><i>ADS CH1</i>"]
        F3["🔥 Sensor Api 3<br><i>ADS CH2</i>"]
        F4["🔥 Sensor Api 4<br><i>ADS CH3</i>"]
        DS["🌡️ DS18B20<br><i>Suhu · OneWire</i>"]
        MQ2["💨 MQ-2<br><i>Asap</i>"]
        MQ6["🧪 MQ-6<br><i>Gas LPG</i>"]
    end

    subgraph "⚡ ESP32-S3 (FreeRTOS Dual-Core)"
        TK["🧠 taskKontrol<br><i>Core 1 · Prio 3 · 8KB</i><br>Sensor → Fuzzy → Aktuator"]
        TC["🌐 taskKomunikasi<br><i>Core 0 · Prio 2 · 16KB</i><br>WiFi + RTDB + Telegram"]
        TL["📺 taskLayar<br><i>Core 0 · Prio 1 · 8KB</i><br>OLED SSD1306 128x64"]
        Q["📬 outQueue<br><i>event → log/Telegram</i>"]
        MX["🔒 dataMx mutex<br><i>S · cmd · snap bersama</i>"]
        LMX["🔒 lcdMx mutex<br><i>info tampilan OLED</i>"]
    end

    subgraph "☁️ Firebase (Asia-Southeast1)"
        RTDB["🗄️ Realtime Database<br><i>status · actuators · settings · events</i>"]
    end

    subgraph "🔌 Aktuator"
        SP1["💧 Relay IN1<br>Sprinkler 1"]
        SP2["💧 Relay IN2<br>Sprinkler 2"]
        SP3["💧 Relay IN3<br>Sprinkler 3"]
        SP4["💧 Relay IN4<br>Sprinkler 4"]
        FAN["🌀 Relay IN5<br>Kipas Blower"]
        BZ["🔔 Buzzer<br><i>via BC548</i>"]
    end

    subgraph "📱 Pengguna"
        BR["🖥️ / 📱 Browser<br><i>Dashboard React</i>"]
        TG["✉️ Telegram<br><i>Notifikasi</i>"]
    end

    F1 & F2 & F3 & F4 --> ADS["🔌 ADS1115<br><i>ADC 16-bit · I2C 0x48</i>"]
    ADS -- "I2C SDA/SCL<br>(GPIO 8/9)" --> TK
    DS -- OneWire (GPIO 4) --> TK
    MQ2 -- ADC GPIO 1 --> TK
    MQ6 -- ADC GPIO 2 --> TK

    TK <--> MX
    TK --> Q
    Q --> TC
    TC <--> RTDB
    RTDB -- onValue (<100 ms) --> BR
    BR -- PATCH actuators/settings --> RTDB
    TC -- sendMessage (alert) --> TG
    BR -- setup Telegram --> TG

    TK -- "GPIO 10–13" --> SP1 & SP2 & SP3 & SP4
    TK -- "GPIO 14" --> FAN
    TK -- "GPIO 5 (BC548)" --> BZ

    style TK fill:#1b5e20,color:#fff
    style TC fill:#e65100,color:#fff
    style RTDB fill:#f9a825,color:#000
    style Q fill:#2e7d32,color:#fff
    style MX fill:#455a64,color:#fff
```

> Diagram di atas disederhanakan; 4 sensor api semua berasal dari satu ADS1115. Versi interaktif & wiring penuh per luasnya ada di [Perangkat Keras](#-perangkat-keras) & [Alur Data](#-alur-data).

---

## 🔌 Perangkat Keras

### 🧩 Komponen Utama

| # | Komponen | Fungsi | Koneksi |
|---|----------|--------|---------|
| 1 | **ESP32-S3 DevKit** | Mikrokontroler utama (WiFi BLE, dual-core, FreeRTOS) | — |
| 2 | **ADS1115 (16-bit ADC)** | Pembacaan 4 sensor api analog dengan presisi | I2C (SDA=8, SCL=9, ADDR→GND = 0x48) |
| 3 | **Sensor Api @ 4 titik** | Deteksi api per ruangan (keluaran analog) | ADS CH0–CH3 |
| 4 | **DS18B20** | Suhu ruangan digital (bus OneWire, resolusi 12-bit) | GPIO 4 (pull-up 4,7 kΩ ke 3,3V) |
| 5 | **MQ-2** | Deteksi asap (kurva LPG datasheet) | GPIO 1 (ADC1_CH0) via divider 10k/10k |
| 6 | **MQ-6** | Deteksi gas LPG | GPIO 2 (ADC1_CH1) via divider 10k/10k |
| 7 | **Relay 6-Channel 5V** | Penggerak sprinkler 1–4, kipas blower, lampu | GPIO 10–15 (IN1–IN6) |
| 8 | **Buzzer + Transistor BC548** | Alarm denyut saat BAHAYA | GPIO 5 (buzzer aktif-HIGH) |
| 9 | **Catu Daya 5V** | ESP32, relay, modul MQ (heater) | — |

### 📊 Tabel Pin Lengkap (ESP32-S3)

| Fungsi | GPIO | Jenis | Catatan |
|--------|------|-------|---------|
| 🖥️ I2C SDA (ADS1115) | **GPIO 8** | I2C Data | pin default S3 |
| 🖥️ I2C SCL (ADS1115) | **GPIO 9** | I2C Clock | ADDR→GND → addr 0x48 |
| 🔥 Sensor Api 1–4 | **ADS CH0–CH3** | Analog (±4.096V) | via ADS1115, 250 SPS |
| 🌡️ DS18B20 DATA | **GPIO 4** | OneWire | pull-up 4.7 kΩ ke 3.3V |
| 🔔 Buzzer | **GPIO 5** | Digital Output | driver BC548, **aktif-HIGH** |
| 💨 MQ-2 AO | **GPIO 1** | ADC1_CH0 | hasil dibagi 10k/10k → ×2 |
| 🧪 MQ-6 AO | **GPIO 2** | ADC1_CH1 | hasil dibagi 10k/10k → ×2 |
| 💧 Relay Sprinkler 1 | **GPIO 10** | Digital Output | relay IN1 |
| 💧 Relay Sprinkler 2 | **GPIO 11** | Digital Output | relay IN2 |
| 💧 Relay Sprinkler 3 | **GPIO 12** | Digital Output | relay IN3 |
| 💧 Relay Sprinkler 4 | **GPIO 13** | Digital Output | relay IN4 |
| 🌀 Relay Kipas (fan1) | **GPIO 14** | Digital Output | relay IN5 |
| 💡 Relay Lampu | **GPIO 15** | Digital Output | relay IN6 — lampu di kontak **NC** |
| 📺 OLED SDA (SSD1306) | **GPIO 8** | I2C Data (Wire) | satu bus dengan ADS1115 — alamat beda (0x3C vs 0x48) |
| 📺 OLED SCL (SSD1306) | **GPIO 9** | I2C Clock (Wire) | akses dibagi mutex `i2cMx` antar FreeRTOS task |

### ⚡ Logika Output

| Perangkat | Pin | Logika | ON | OFF |
|-----------|-----|--------|----|-----|
| 💧 Relay sprinkler 1–4 | 10–13 | **Active-LOW** | `LOW` (0V) | `HIGH` (3.3V) |
| 🌀 Relay kipas | 14 | **Active-LOW** | `LOW` (0V) | `HIGH` (3.3V) |
| 💡 Relay lampu | 15 | **Active-LOW** | `LOW` (0V) | `HIGH` (3.3V) |
| 🔔 Buzzer (BC548) | 5 | **Active-HIGH** | `HIGH` (3.3V) | `LOW` (0V) |

> Modul relay umum dilengkapi optocoupler dengan logika aktif-LOW (IN = GND → relay ON). Di firmware ini diatur dengan `RELAY_ACTIVE_LOW 1`. Kipas **hanya ON saat BOOST** — saat FLOW relay tetap OFF.
>
> 💡 **Lampu di kontak NC:** kondisi normal relay **OFF** → kontak NC tertutup → **lampu ON**. Saat api terdeteksi di titik mana pun → relay **AKTIF** → NC terbuka → **lampu MATI** (`relayWrite(PIN_RELAY_LAMP, fireAny)`).

---

## 📡 Alur Data

```mermaid
sequenceDiagram
    participant A as 🔥 ADS1115 (api ×4)
    participant DS as 🌡️ DS18B20
    participant MQ as 💨 MQ-2 / MQ-6
    participant K as ⚙️ taskKontrol (core 1)
    participant C as 🌐 taskKomunikasi (core 0)
    participant R as ☁️ RTDB
    participant W as 🖥️ Dashboard
    participant T as ✉️ Telegram

    loop Setiap 1 detik
        A-->>K: ADC channel 0–3 (raw counts)
        DS-->>K: suhu °C (konversi 800 ms)
        MQ-->>K: asap & gas (ppm, kurva datasheet)
        K->>K: hitung fuzzy Mamdani + level hazard
        K->>K: gerakkan relay + buzzer sesuai mode
    end

    Note over K,R: Setiap 1 detik → pushStatus()

    K-->>C: snap (via mutex)
    C->>R: PATCH devices/{ID}/status<br/>{temp, smoke, gas, fire1–4, fuzzy, updated_at}
    W-->>R: onValue() realtime Δ < 100 ms
    W->>W: evalFuzzy() + evalDanger()<br/>→ badge & UI

    Note over C,R: Setiap 1 detik → pollActuators()

    W->>R: PATCH devices/{ID}/actuators<br/>{mode, manual_active, manual_level}
    C->>R: GET actuators → update `cmd`
    C-->>K: cmd baru (via mutex)

    Note over C,R: Setiap 30 dtk → pollSettings() & 60 dtk → pollMeta()

    W->>R: set settings (threshold/fuzzy/telegram)
    C->>R: GET settings → terapkan

    K-->>C: outQueue (event perubahan level)
    C->>R: POST events {type, severity, message}
    C->>T: sendMessage → semua penerima

    Note over C,W: Safety — level BAHAYA

    W->>R: PATCH actuators → semua mode AUTO
    C->>R: PATCH actuators → reset manual + reset cmd lokal
```

### 🧭 Diagram State Mode Aktuator

```mermaid
stateDiagram-v2
    [*] --> AUTO

    state AUTO {
        [*] --> Fuzzy
        Fuzzy --> Kipas_FLOW : hasil fuzzy = FLOW<br/> (relay OFF)
        Fuzzy --> Kipas_BOOST : hasil fuzzy = BOOST<br/> (relay ON)
        Fuzzy --> Spr_ON : hasil fuzzy BAHAYA<br/>+ delay terpenuhi
        Fuzzy --> Spr_OFF : tak ada pemicu
    }

    state MANUAL {
        [*] --> Web
        Web --> Kipas_FLOW : user pilih FLOW<br/>manual_level = "flow"
        Web --> Kipas_BOOST : user pilih BOOST<br/>manual_level = "boost"
        Web --> Spr_ON : manual_active = true
        Web --> Spr_OFF : manual_active = false
    }

    AUTO --> MANUAL : user ubah mode dari web
    MANUAL --> AUTO : user kembalikan mode

    MANUAL --> AUTO : ⚠️ level BAHAYA<br/>(resetActuatorsAuto — paksa)
    note right of MANUAL
      Safety: saat BAHAYA semua node
      actuators di-PATCH ke AUTO,
      perintah manual lokal di-reset.
    end note
```

### 💓 Deteksi Online/Offline (Heartbeat)

| Kondisi | Yang Terjadi |
|---------|-------------|
| ESP32 hidup & WiFi OK | `updated_at` berubah tiap detik → 🟢 **Online** |
| Offline / listrik mati | tidak ada paket baru → setelah **15 dtk** 🔴 **Offline** |
| Sensor rusak (nilai stuck) | `updated_at` tetap berubah → tetap 🟢 Online (device hidup, sensor bermasalah) |

> Web membandingkan **nilai string `updated_at`** antar snapshot — bukan nilai sensor — sehingga deteksi tidak terpengaruh data sensor yang stabil, dan re-render "umur data" tiap 5 detik.

---

## 🗄️ Struktur Database

Realtime Database (region `asia-southeast1`) — JSON tree:

```
fireguard-ff7c1-default-rtdb/
├── settings/                     # pengaturan global (web → firmware)
│   ├── temp_threshold: 50
│   ├── smoke_threshold: 1000
│   ├── gas_threshold: 2000
│   ├── sprinkler_delay: 3        # detik, jeda jalur fuzzy (api keras → langsung)
│   ├── fan_delay: 2              # detik, jeda jalur fuzzy (api keras → langsung)
│   ├── fan_duration: 30          # detik, durasi BOOST setelah pemicu hilang
│   ├── fuzzy_temp_aman / fuzzy_temp_bahaya: 35 / 55
│   ├── fuzzy_smoke_rendah / fuzzy_smoke_tinggi: 400 / 600
│   ├── fuzzy_gas_rendah / fuzzy_gas_tinggi: 500 / 2000
│   ├── fuzzy_fan_flow: 50
│   └── telegram/
│       ├── enabled: true
│       ├── bot_token: "..."      # token bot (tidak tampil di UI web)
│       └── recipients/           # chatId → {label}
│
├── devices/
│   ├── ESP32-A/
│   │   ├── meta/name: "Rumah A"
│   │   ├── status/               # firmware → web (PATCH tiap 1 dtk)
│   │   │   ├── temperature: 28.3
│   │   │   ├── smoke_mq2: 0
│   │   │   ├── gas_mq6: 0
│   │   │   ├── fire1 .. fire4: false
│   │   │   ├── fuzzy_fan: "flow"
│   │   │   ├── fuzzy_sprinkler: false
│   │   │   └── updated_at: "2026-11-02T…"
│   │   └── actuators/            # web ⇄ firmware (poll tiap 1 dtk)
│   │       ├── sprinkler1..4 { mode: "auto"|"manual", manual_active: bool }
│   │       └── fan1        { mode, manual_active, manual_level: "flow"|"boost" }
│   └── ESP32-B/ …
│
└── events/                       # log kejadian (POST dari firmware)
    └── {device_id, device_name, event_type,
         severity: "info"|"warning"|"danger", message, created_at}
```

> 🛡️ Rules DB saat ini **terbuka** (mode demo/tugas). Panduan pengunciannya ada di `docs/FIREBASE_SETUP.md` dan README firmware.

---

## 📁 Struktur Proyek

```
📂 sistem-prototype-kebakaran-rumah/
├── 📄 README.md                     # Dokumentasi ini
├── 📄 firebase.json                 # Config Hosting (situs: monitoringkebakaranrumah)
├── 📄 .firebaserc                   # Aliases target hosting
├── 📄 database.rules.json           # Rules RTDB (terbuka — mode demo)
│
├── 📂 docs/
│   ├── 📄 FIREBASE_SETUP.md         # Panduan setup project Firebase
│   ├── 📂 matlab/                   # Simulasi fuzzy Mamdani + tabel (tanpa toolbox)
│   └── 📂 legacy/                   # Arsip (tidak dipakai runtime)
│       ├── 📂 supabase/             # Skema database versi lama (pra-Firebase)
│       └── 📂 bolt-scaffold/        # Sisa template generator awal
│
├── 📂 src/                          # Dashboard web
│   ├── 📄 App.tsx                   # Entry: device selection, tracking online/offline
│   ├── 📄 main.tsx                  # Bootstrap React
│   ├── 📂 components/
│   │   ├── 📄 HousePanel.tsx        # Dashboard per device (header + badge online)
│   │   ├── 📄 SensorCard.tsx        # Kartu sensor (suhu 1 desimal, asap, gas)
│   │   ├── 📄 SprinklerControl.tsx  # Kontrol sprinkler 1–4 (auto/manual)
│   │   ├── 📄 FanControl.tsx        # Kontrol kipas (AUTO / FLOW / BOOST)
│   │   ├── 📄 SettingsModal.tsx     # Slider pengaturan + hint
│   │   ├── 📄 TelegramModal.tsx     # Config bot & penerima + kirim uji
│   │   ├── 📄 InfoModal.tsx         # Grafik keanggotaan fuzzy
│   │   ├── 📄 EventLogModal.tsx     # Log kejadian
│   │   ├── 📄 DeviceManagerModal.tsx# Tambah/hapus/rename device
│   │   ├── 📄 icons.tsx             # Ikon SVG custom (3D flame, dsb.)
│   │   └── 📄 SetupScreen.tsx       # Layar panduan saat .env kosong
│   └── 📂 lib/
│       ├── 📄 firebase.ts           # Init Firebase dari .env
│       ├── 📄 db.ts                 # evalFuzzy, evalDanger, helpers RTDB
│       └── 📄 telegram.ts           # Kirim pesan uji Telegram
│
├── 📂 firmware/
│   ├── 📄 README.md                 # Wiring, kalibrasi, troubleshooting firmware
│   └── 📂 fireguard_esp32/
│       └── 📄 fireguard_esp32.ino   # Firmware utama ESP32-S3 (FreeRTOS dual-core)
│
└── 📄 (file tooling di root: package.json, vite.config.ts, tsconfig*, eslint, tailwind, postcss, index.html)
```

### 📄 Deskripsi File

| File | Bahasa | Baris | Fungsi |
|------|--------|-------|--------|
| `firmware/fireguard_esp32.ino` | C++ (Arduino) | ~850 | Firmware ESP32-S3: sensor, fuzzy, aktuator, RTDB, Telegram |
| `src/App.tsx` | TypeScript+TSX | 670 | entry web: pemilihan device, tracking online, routing modals |
| `src/lib/db.ts` | TypeScript | 507 | fuzzy & hazard calc, kontrak RTDB, listeners realtime |
| `src/components/TelegramModal.tsx` | TSX | 349 | konfigurasi Telegram & kirim uji |
| `src/components/SettingsModal.tsx` | TSX | 339 | slider pengaturan threshold & fuzzy |
| `src/components/HousePanel.tsx` | TSX | 268 | dashboard per-device + status online |
| `src/components/InfoModal.tsx` | TSX | 231 | grafik keanggotaan fuzzy Mamdani |
| `src/components/FanControl.tsx` | TSX | 134 | card kipas AUTO/FLOW/BOOST |
| `src/components/SprinklerControl.tsx` | TSX | 115 | card sprinkler 1–4 |
| `src/lib/telegram.ts` | TypeScript | 120 | kirim pesan uji via Telegram Bot API |

---

## 💻 Perangkat Lunak

### 🛠️ Tools

| Tool | Fungsi |
|------|--------|
| [Arduino IDE 2.x](https://www.arduino.cc/en/software) | Kompilasi & upload firmware |
| [ESP32 Board Package](https://github.com/espressif/arduino-esp32) (3.x) | Board support ESP32-S3 |
| [Node.js ≥ 18 + npm](https://nodejs.org/) | Build dashboard web |
| [Firebase CLI](https://firebase.google.com/docs/cli) | Deploy hosting & rules |

### 📚 Library Firmware (Library Manager)

| Library | Fungsi |
|---------|--------|
| [ArduinoJson 7.x](https://arduinojson.org/) | Parsing & serialisasi JSON untuk RTDB |
| [Adafruit ADS1X15](https://github.com/adafruit/Adafruit_ADS1X15) | Driver ADS1115 (sensor api ×4) |
| [Adafruit BusIO](https://github.com/adafruit/Adafruit_BusIO) | Dependensi I2C/SPI Adafruit |
| [Adafruit GFX Library](https://github.com/adafruit/Adafruit-GFX-Library) | Core grafis OLED |
| [Adafruit SSD1306](https://github.com/adafruit/Adafruit_SSD1306) | Driver OLED 128×32 |
| [OneWire + DallasTemperature](https://github.com/milesburton/Arduino-Temperature-Control-Library) | DS18B20 |
| HTTPClient (bawaan core) | PATCH/GET/POST ke RTDB + Telegram Bot API (TLS `setInsecure`, keep-alive) |
| FreeRTOS (bawaan core) | 2 task pinned-to-core, antree, mutex |

> 📦 **Semua library di atas sudah dibundel** dalam satu file: [`firmware/libraries.zip`](firmware/libraries.zip). Ekstrak ke folder library Arduino (`Documents/Arduino/libraries`) sehingga strukturnya menjadi `.../libraries/ArduinoJson/`, `.../libraries/Adafruit_SSD1306/`, dan seterusnya.

### 🌐 Stack Web

| Library | Versi | Fungsi |
|---------|-------|--------|
| [React](https://react.dev/) | 18.x | UI framework |
| [Vite](https://vitejs.dev/) | 7.x | Build tool + dev server |
| [TypeScript](https://www.typescript.org/) | 5.x | Type safety |
| [Tailwind CSS](https://tailwindcss.com/) | 3.x | Styling (dark theme tokens) |
| [firebase-js-sdk](https://firebase.google.com/docs/web/setup) | 11.x | Realtime listeners (`onValue`) + REST helpers |

---

## 🚀 Cara Pakai

### ✅ Prasyarat

- Node.js ≥ 18, npm
- Firebase project + Realtime Database aktif (panduan: [docs/FIREBASE_SETUP.md](docs/FIREBASE_SETUP.md))
- Arduino IDE 2.x + board ESP32-S3 (+ kabel data)

### 🌐 Menjalankan Dashboard Web

```bash
# 1. Clone repositori
git clone https://github.com/fahrizapro/sistem-prototype-kebakaran-rumah.git
cd sistem-prototype-kebakaran-rumah

# 2. Install dependencies
npm install

# 3. Salin .env.example → .env lalu isi config dari Firebase Console
cp .env.example .env

# 4. Development server
npm run dev      # http://localhost:5173

# 5. Build + deploy ke Firebase Hosting
npm run deploy   # → https://monitoringkebakaranrumah.web.app
```

### ⚡ Menyiapkan Firmware ESP32

**1. Konfigurasi wajib** — edit bagian atas `firmware/fireguard_esp32/fireguard_esp32.ino`:

```cpp
#define DEVICE_ID        "ESP32-A"     // ← bedakan di tiap perangkat (ESP32-B, …)
#define WIFI_SSID        "NamaWiFi"    // ← nama hotspot/router (2.4 GHz)
#define WIFI_PASSWORD    "..."         // ← password
#define FIREBASE_DB_URL  "https://xxx-default-rtdb.asia-southeast1.firebasedatabase.app"
```

**2. Library**: cara cepat — ekstrak [`firmware/libraries.zip`](firmware/libraries.zip) ke folder `Documents/Arduino/libraries`. Atau instal manual via Library Manager: `ArduinoJson`, `Adafruit ADS1X15`, `Adafruit BusIO`, `Adafruit GFX Library`, `Adafruit SSD1306`, `OneWire`, `DallasTemperature`.

**3. Wiring**: ikuti [tabel pin](#-tabel-pin-lengkap-esp32-s3) di atas (detail lengkap + diagram ada di `firmware/README.md`).

**4. Upload**: Board = **ESP32S3 Dev Module** → pilih Port → **Upload**.

**5. Verifikasi** via Serial Monitor **115200**:

```
=== Sistem Prototype Kebakaran Rumah (FreeRTOS) | ESP32-A ===
[ADS] ADS1115 siap…
[WiFi] Terhubung…
[KOM] Pengaturan diperbarui dari web
Task Kontrol & Komunikasi berjalan ✔
```

**6. Uji end-to-end**: buka dashboard → device Online → nilai sensor bergerak → coba kontrol sprinkler/kipas → uji tombol **Kirim Uji** Telegram.

> ⚠️ Sensor MQ butuh **warm-up** beberapa menit saat pertama. Kalibrasi `R0` otomatis berjalan 90 detik sejak boot di udara bersih — nilai optimal tampak di Serial `[CAL] MQ2 R0 = …`. Sensor api meng-*baseline* otomatis saat boot: pastikan **udara bersih** saat menyalakan perangkat.

---

## 🖥️ Monitor Serial (perintah `GAS` / `SUHU` / `API`)

Firmware punya task khusus yang membaca perintah teks dari Serial **115200 baud**.
Perintah dikirim tanpa parameter, diakhiri Enter (case-insensitive):

| Perintah | Keluaran |
|----------|----------|
| `GAS` | ADC mentah + tegangan pin/AO + `R0` + **ppm** MQ-2 (asap) & MQ-6 (gas) |
| `SUHU` | nilai **raw 16-bit** DS18B20 + suhu °C |
| `API` | ADC ADS1115 4 titik + baseline + threshold + status api per titik |

Semua respons diberi tag `[CMD]`, contoh:

```
[CMD] ===== GAS: ADC & ppm =====
[CMD] MQ-2 (asap) ADC=1450 | 0.151 V di pin | 0.302 V di AO | R0=1379 ohm | 4.6 ppm
[CMD] MQ-6 (gas ) ADC=1449 | 0.151 V di pin | 0.302 V di AO | R0=1481 ohm | 4.6 ppm
[CMD] ===== SUHU: DS18B20 =====
[CMD] raw=401 (0x0191) | suhu=25.06 C
[CMD] ===== API: ADS1115 4 titik =====
[CMD] api1 ADC=28171 | baseline=28171 | threshold=26171 | aman
```

Cara mengirim — **Serial Monitor Arduino IDE**:

1. Buka **Arduino IDE** → **Tools → Serial Monitor**.
2. Set baud rate **115200** dan line ending **Newline** (atau "Both NL & CR").
3. Ketik `GAS`, `SUHU`, atau `API` lalu tekan **Enter** — laporan `[CMD]` muncul langsung.

> Tidak perlu menu tambahan di web. Pastikan hanya Arduino IDE yang membuka port COM saat mengirim perintah.

---

## ⚙️ Logika Kontrol

### 🚦 Level Hazard (`evalLevel` firmware = `evalDanger` web)

| Level | Kondisi (salah satu) | Respons |
|-------|----------------------|---------|
| 🟢 **AMAN** (0) | semua di bawah ambang | kipas FLOW (idle), sprinkler OFF |
| 🟡 **WASPADA** (1) | suhu ≥ **0.75 ×** ambang, asap ≥ **0.5 ×** ambang, gas ≥ **0.5 ×** ambang | kipas mengikuti fuzzy, buzzer beep kilat |
| 🔴 **BAHAYA** (2) | api terdeteksi di titik mana pun, suhu ≥ ambang, asap ≥ ambang, gas ≥ ambang | sprinkler titik terkait **langsung ON**, kipas **BOOST langsung**, buzzer denyut, Telegram + event log, **aktuator manual dipaksa AUTO** |

### 🎯 Ambang Default

| Parameter | Nilai | Dipakai |
|-----------|-------|---------|
| 🌡️ Suhu BAHAYA | **50 °C** | trigger keras + WASPADA pada 37.5 °C |
| 💨 Asap BAHAYA (MQ-2) | **1000 ppm** | trigger keras + WASPADA pada 500 ppm |
| 🧪 Gas BAHAYA (MQ-6) | **2000 ppm** | trigger keras + WASPADA pada 1000 ppm |
| ⏱️ Delay sprinkler | **3 s** (per titik) | hanya jalur fuzzy (asap/gas); api keras → **langsung ON** |
| ⏱️ Delay kipas | **2 s** | hanya jalur fuzzy asap; api/gas keras → **BOOST langsung** |
| ⏱️ Durasi kipas | **30 s** | durasi BOOST setelah pemicu hilang |

### 🧮 Fuzzy Mamdani (kipas & sprinkler)

**Input & himpunan** (nilai default, bisa diubah di Pengaturan):

| Input | Himpunan | Nilai (μ = 1 penuh) | Daerah transisi |
|-------|----------|---------------------|-----------------|
| 🌡️ Suhu | AMAN | ≤ **35 °C** | 35 → 40 °C turun |
| | WASPADA | puncak **45 °C** | 35 → 45 naik, 45 → 55 turun |
| | BAHAYA | ≥ **55 °C** | 50 → 55 naik |
| 💨 Asap (MQ-2) | RENDAH | ≤ **400 ppm** | 400 → 450 turun |
| | SEDANG | puncak **500 ppm** | 400 → 500 naik, 500 → 600 turun |
| | TINGGI | ≥ **600 ppm** | 550 → 600 naik |
| 🧪 Gas (MQ-6) | RENDAH | ≤ **500 ppm** | 500 → 875 turun |
| | SEDANG | puncak **1.250 ppm** | 500 → 1.250 naik, 1.250 → 2.000 turun |
| | TINGGI | ≥ **2.000 ppm** | 1.625 → 2.000 naik |

Setiap input punya 3 himpunan dengan overlap ¼ rentang (`d = (H−L)/4`). Nilai
keanggotaan dihitung dengan kurva trapesium/segitiga, lalu tiap rule memakai
**MIN** (AND) antar-input dan **MAX** antar-rule.

**27 rule** (baris = suhu & gas, kolom = asap). `F` = FLOW, `B` = BOOST,
`B+S` = BOOST + sprinkler:

| Suhu | Gas | Asap RENDAH | Asap SEDANG | Asap TINGGI |
|------|-----|-------------|-------------|-------------|
| 🟢 AMAN | RENDAH | F | F | B |
| 🟢 AMAN | SEDANG | F | B | B |
| 🟢 AMAN | TINGGI | B | B | B |
| 🟡 WASPADA | RENDAH | F | F | B |
| 🟡 WASPADA | SEDANG | B | B | B |
| 🟡 WASPADA | TINGGI | B | B | B |
| 🔴 BAHAYA | RENDAH | B | B | **B+S** |
| 🔴 BAHAYA | SEDANG | **B+S** | **B+S** | **B+S** |
| 🔴 BAHAYA | TINGGI | **B+S** | **B+S** | **B+S** |

- **Output kipas**: `BOOST` jika bobot BOOST > bobot FLOW; `FLOW` jika bobot FLOW > 0 dan mode idle = flow; selain itu `OFF`.
- **Sprinkler** ikut menyala bila ada rule `B+S` yang aktif (tetap menunggu `sprinkler_delay`).
- **Bedakan dari level BAHAYA:** tabel fuzzy ini mengatur **modulasi** kipas/sprinkler. Level BAHAYA (buzzer, Telegram, auto-switch) memakai ambang keras: asap **1.000 ppm**, gas **2.000 ppm**, suhu **50 °C**, atau api terdeteksi.

> 📄 **Versi cetak (PDF):** [`public/tabel-fuzzy.pdf`](public/tabel-fuzzy.pdf) — juga tersedia di https://monitoringkebakaranrumah.web.app/tabel-fuzzy.pdf

> 🧪 **Simulasi MATLAB:** folder [`docs/matlab/`](docs/matlab/) berisi mesin fuzzy yang identik dengan firmware/web, lengkap dengan **perhitungan langkah demi langkah** (fuzzifikasi → 27 rule → agregasi → defuzzifikasi) dan **tabel CSV/XLSX**. Cukup jalankan `jalankan_semua` (atau `print_fuzzy_detail(58,350,700)` / `tabel_fuzzy_mamdani`) — **tanpa Fuzzy Logic Toolbox**. Panduan lengkap: [`docs/matlab/README.md`](docs/matlab/README.md).

### 📈 Ringkasan Pembacaan Sensor MQ (ADC → ppm)

MQ-2 dan MQ-6 memakai **rantai rumus yang sama**, hanya beda konstanta.

| Langkah | Rumus | Arti sederhana |
|---------|-------|----------------|
| 1 | `Vadc = mV ÷ 1000` | Tegangan di pin ADC (hasil `analogReadMilliVolts`) |
| 2 | `Vout = Vadc × 2` | Tegangan asli modul MQ (pembagi 10k+10k membagi 2) |
| 3 | `Rs = RL × (5 − Vout) ÷ Vout` | Resistansi sensor — makin banyak gas, Rs makin kecil |
| 4 | `ratio = Rs ÷ R0` | Perbandingan terhadap udara bersih (≈10 saat bersih) |
| 5 | `ppm = A × ratio^B` | Konversi ke ppm, lalu di-clamp 0–10.000 ppm |

| Konstanta | 💨 MQ-2 (asap) | 🧪 MQ-6 (gas LPG) | Keterangan |
|-----------|----------------|-------------------|------------|
| `RL` efektif | **1.818 Ω** | **952 Ω** | RL modul (2k / 1k) ∥ pembagi 20k |
| `R0` | **1.379 Ω** | **1.481 Ω** | Rs saat udara bersih (hasil kalibrasi) |
| `A` | **116,6** | **1.009,13** | Skala kurva LPG datasheet |
| `B` | **−2,769** | **−2,35** | Kemiringan kurva (negatif) |
| Rentang | 0–10.000 ppm | 0–10.000 ppm | Hasil akhir di-clamp |

**Contoh saat udara bersih** (angka kalibrasi perangkat Anda):

| Sensor | Vadc | Vout | Rs | Rs/R0 | ppm |
|--------|------|------|----|-------|-----|
| MQ-2 | 295,7 mV | 0,591 V | 13,55 kΩ | 9,83 | ≈ 0,2 ppm |
| MQ-6 | 151,0 mV | 0,302 V | 14,81 kΩ | 10,0 | ≈ 4,5 ppm |

**Cara membaca cepat:**

| Kondisi | Vout | Rs | Rs/R0 | ppm |
|---------|------|----|-------|-----|
| Udara bersih | rendah | tinggi | ≈ 10 | ≈ 0 |
| Ada asap/gas | **naik** | **turun** | **< 1** | **naik cepat** |

| Rs/R0 | MQ-2 (ppm) | MQ-6 (ppm) |
|-------|-----------|-----------|
| 10 | ≈ 0 | ≈ 5 |
| 1 | ≈ 117 | ≈ 1.009 |
| 0,5 | ≈ 792 | ≈ 5.136 |
| 0,25 | ≈ 5.400 | > 10.000 (clamp) |

> Intinya: **gas/asap naik → Vout naik → Rs turun → Rs/R0 mengecil → ppm membesar**.
> Nilai `R0` hanya perlu dikalibrasi ulang bila modul diganti atau sudah sangat lama.

> 📄 **Dokumen lengkap (PDF, 6 halaman):** [`public/perhitungan-sensor-mq.pdf`](public/perhitungan-sensor-mq.pdf) — juga tersedia di https://monitoringkebakaranrumah.web.app/perhitungan-sensor-mq.pdf
>
> Isinya: prinsip sensor &amp; rangkaian pembagi, kurva sensitivitas asli dari datasheet MQ-2/MQ-6,
> grafik log-log hasil persamaan firmware, contoh perhitungan langkah demi langkah, tabel
> ADC → ppm, peta status, serta perbandingan dan panduan kalibrasi `R0`.
> Sumber HTML + generator: [`docs/build_mq_pdf.py`](docs/build_mq_pdf.py) → `docs/mq-calculation.html`.

### 🛡️ Aturan Mode Manual

| Mode | Perilaku | Relay |
|------|----------|-------|
| Sprinkler **Auto** | ikut trigger api + fuzzy, dengan delay | IN yang terkait |
| Sprinkler **Manual-ON** | ON terus (`manual_active = true`) | IN ON |
| Sprinkler **Manual-OFF** | OFF — **kecuali** BAHAYA (lihat bawah) | IN OFF |
| Kipas **Auto** | ikut fuzzy: FLOW (relay off) / BOOST (relay on) | IN sesuai pwm |
| Kipas **FLOW** | manual pelan | IN OFF |
| Kipas **BOOST** | manual kencang | IN ON |

> 🛡️ **Safety auto-switch:** saat level masuk **BAHAYA**, firmware mem-patch semua node `actuators` ke `mode:auto` & `manual_active:false` dan mereset perintah lokal (`resetActuatorsAuto()`). Dengan itu mode manual **tidak bisa memblokir** pemadam — semua aktuator merespons api/fuzzy lagi, dan setting manual harus di-set ulang setelah kondisi aman.

---

## 🧯 Troubleshooting

| Gejala | Kemungkinan penyebab | Solusi |
|--------|---------------------|--------|
| Device **Offline** di web | WiFi 2.4 GHz / listrik / kredensial | cek hotspot + SSID/password, lihat log `[WiFi]` Serial |
| Suhu **0°C** / `-127` | wiring DS18B20 terbalik, pull-up lemah | cek polaritas + pull-up 4.7 kΩ, re-scan jalan tiap 5 dtk |
| Relai tidak klik | logika relay beda modul | sesuaikan `RELAY_ACTIVE_LOW (0/1)` |
| Buzzer tidak bunyi | transistor / logika aktif salah | `BUZZER_ACTIVE_HIGH 1` + driver BC548 (bukan buzzer pasif ke GPIO) |
| Asap/gas selalu 0 | divider AO atau MQ belum panas | tunggu ±2 mnt warm-up, cek rangkaian divider 10k/10k |
| Kalibrasi MQ gagal | R0 tak terbaca saat boot | catat `[CAL] MQ2 R0 = …` lalu hard-code → `MQ2_R0` |
| Telegram tidak masuk | token/cal chat-id salah | cek log `[TG] GAGAL … HTTP <code>`, kirim uji dari web |

Dokumentasi lebih dalam (wiring penuh, kalibrasi FIRE/MQ, log `[DBG]/[CAL]/[DS]/[TG]`) → **[firmware/README.md](firmware/README.md)**.

---

## 📄 Catatan Lisensi

© 2026 — **Sistem Prototype Kebakaran Rumah**  
Proyek demo / tugas pembelajaran IoT — bebas dipakai dengan tetap mencantumkan atribusi.

> 🔥 Live: https://monitoringkebakaranrumah.web.app · 🛠️ Repo: [fahrizapro/sistem-prototype-kebakaran-rumah](https://github.com/fahrizapro/sistem-prototype-kebakaran-rumah)

</div>
