# -*- coding: utf-8 -*-
"""
Generator dokumen "Perhitungan Sensor MQ-2 & MQ-6".
Menghasilkan docs/mq-calculation.html (lalu dirender ke PDF oleh Chrome).

Semua angka dihitung dari konstanta firmware:
  firmware/fireguard_esp32/fireguard_esp32.ino
"""
import math
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
#  Konstanta (identik dengan firmware)
# ----------------------------------------------------------------------------
VC = 5.0            # tegangan loop (V)
DIVIDER = 2.0       # pembagi 10k/10k -> Vout = 2 x Vadc

SENSORS = {
    "MQ-2": dict(
        tag="Asap", gas="Combustible gas &amp; smoke",
        rl=1818.0, r0=1379.0, a=116.60206982, b=-2.769034857,
        clean=9.83, warn=500, danger=1000,
        curve="datasheets/MQ-2-curve.png",
        struct="datasheets/MQ-2-struct.png",
        loop="datasheets/MQ-2-loop.png",
        adc_clean=295.7,
        p1_ppm=1000, p2_ppm=10000,
        color="#dc2626",
    ),
    "MQ-6": dict(
        tag="Gas LPG", gas="Isobutane, Butane, LPG",
        rl=952.0, r0=1481.0, a=1009.13, b=-2.35,
        clean=10.0, warn=1000, danger=2000,
        curve="datasheets/MQ-6-curve.png",
        struct="datasheets/MQ-6-struct.png",
        loop="datasheets/MQ-6-loop.png",
        adc_clean=151.0,
        p1_ppm=1000, p2_ppm=5000,
        color="#0d9488",
    ),
}


def rs_of(vout, rl):
    return rl * (VC - vout) / vout


def ppm_of(ratio, a, b):
    return a * ratio ** b


def ratio_at_ppm(ppm, a, b):
    return (ppm / a) ** (1.0 / b)


def vadc_at_ppm(ppm, s):
    r = ratio_at_ppm(ppm, s["a"], s["b"])
    vout = VC * s["rl"] / (r * s["r0"] + s["rl"])
    return vout / DIVIDER


def ppm_at_adc(s, mv):
    vout = min(mv / 1000.0 * DIVIDER, VC - 0.05)
    rs = rs_of(vout, s["rl"])
    return max(0.0, min(ppm_of(rs / s["r0"], s["a"], s["b"]), 10000.0))


def ceil10(x):
    return int(math.ceil(x / 10.0) * 10)


def idn(x, d=2):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# ----------------------------------------------------------------------------
#  Grafik log-log (SVG)
# ----------------------------------------------------------------------------
def chart(key, s):
    W, H = 560, 300
    L, R, T, B = 54, 14, 16, 42
    pw, ph = W - L - R, H - T - B
    xmin, xmax = 0.1, 10000.0
    ymin, ymax = 0.1, 20.0
    lx0, lx1 = math.log10(xmin), math.log10(xmax)
    ly0, ly1 = math.log10(ymin), math.log10(ymax)

    def X(p):
        return L + (math.log10(p) - lx0) / (lx1 - lx0) * pw

    def Y(r):
        return T + (ly1 - math.log10(r)) / (ly1 - ly0) * ph

    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" class="chart">',
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>']

    # zona status
    xd, xw = X(s["danger"]), X(s["warn"])
    out.append(f'<rect x="{xd:.1f}" y="{T}" width="{L+pw-xd:.1f}" height="{ph}" fill="#ef4444" opacity="0.09"/>')
    out.append(f'<rect x="{xw:.1f}" y="{T}" width="{xd-xw:.1f}" height="{ph}" fill="#f59e0b" opacity="0.12"/>')

    # grid minor
    for r in (0.2, 0.5, 2, 5):
        y = Y(r)
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L+pw}" y2="{y:.1f}" stroke="#eef2f7" stroke-width="1"/>')
    for p in (0.2, 0.5, 2, 5, 20, 50, 200, 500, 2000, 5000):
        x = X(p)
        out.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{T+ph}" stroke="#eef2f7" stroke-width="1"/>')

    # grid major
    for r, lab in ((0.1, "0,1"), (1, "1"), (10, "10")):
        y = Y(r)
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L+pw}" y2="{y:.1f}" stroke="#cbd5e1" stroke-width="1.1"/>')
        out.append(f'<text x="{L-7}" y="{y+3.5:.1f}" text-anchor="end" class="ax">{lab}</text>')
    for p, lab in ((0.1, "0,1"), (1, "1"), (10, "10"), (100, "100"), (1000, "1.000"), (10000, "10.000")):
        x = X(p)
        out.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{T+ph}" stroke="#cbd5e1" stroke-width="1.1"/>')
        out.append(f'<text x="{x:.1f}" y="{T+ph+15}" text-anchor="middle" class="ax">{lab}</text>')

    out.append(f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="#475569" stroke-width="1.4"/>')

    # kurva
    pts = []
    for i in range(0, 300):
        p = 10 ** (lx0 + (lx1 - lx0) * i / 299)
        r = ratio_at_ppm(p, s["a"], s["b"])
        if ymin <= r <= ymax:
            pts.append(f"{X(p):.1f},{Y(r):.1f}")
    out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{s["color"]}" stroke-width="2.6"/>')

    # dua titik acuan datasheet
    for ppm in (s["p1_ppm"], s["p2_ppm"]):
        rr = ratio_at_ppm(ppm, s["a"], s["b"])
        out.append(f'<circle cx="{X(ppm):.1f}" cy="{Y(rr):.1f}" r="4" fill="#fff" stroke="{s["color"]}" stroke-width="2"/>')

    # udara bersih
    pc = ppm_of(s["clean"], s["a"], s["b"])
    cx, cy = X(pc), Y(s["clean"])
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#16a34a" stroke="#fff" stroke-width="1.6"/>')
    out.append(f'<text x="{cx+12:.1f}" y="{cy-24:.1f}" class="lbl" fill="#15803d">udara bersih</text>')
    out.append(f'<text x="{cx+12:.1f}" y="{cy-13:.1f}" class="lbl2" fill="#15803d">Rs/R0 = {idn(s["clean"],2)} &#8594; {idn(pc,1)} ppm</text>')

    # ambang
    rw, rd = ratio_at_ppm(s["warn"], s["a"], s["b"]), ratio_at_ppm(s["danger"], s["a"], s["b"])
    out.append(f'<circle cx="{X(s["warn"]):.1f}" cy="{Y(rw):.1f}" r="5" fill="#d97706" stroke="#fff" stroke-width="1.6"/>')
    out.append(f'<text x="{X(s["warn"])-9:.1f}" y="{Y(rw)+4:.1f}" text-anchor="end" class="lbl" fill="#b45309">WASPADA {idn(s["warn"],0)}</text>')
    out.append(f'<circle cx="{X(s["danger"]):.1f}" cy="{Y(rd):.1f}" r="5" fill="#dc2626" stroke="#fff" stroke-width="1.6"/>')
    out.append(f'<text x="{X(s["danger"])+9:.1f}" y="{Y(rd)-9:.1f}" class="lbl" fill="#b91c1c">BAHAYA {idn(s["danger"],0)}</text>')

    out.append(f'<text x="{L+pw/2:.1f}" y="{H-5}" text-anchor="middle" class="axt">Konsentrasi (ppm) &#8212; skala log</text>')
    out.append(f'<text x="13" y="{T+ph/2:.1f}" text-anchor="middle" class="axt" transform="rotate(-90 13 {T+ph/2:.1f})">Rs / R0 &#8212; skala log</text>')
    out.append("</svg>")
    return "\n".join(out)


# ----------------------------------------------------------------------------
#  Peta status (SVG)
# ----------------------------------------------------------------------------
def status_map(s):
    W, H = 560, 62
    L, R = 16, 16
    pw = W - L - R
    xmin, xmax = 0.1, 10000.0
    lx0, lx1 = math.log10(xmin), math.log10(xmax)

    def X(p):
        return L + (math.log10(p) - lx0) / (lx1 - lx0) * pw

    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" class="chart" style="border:none">',
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>']
    y, h = 14, 28
    out.append(f'<rect x="{L}" y="{y}" width="{X(s["warn"])-L:.1f}" height="{h}" fill="#10b981"/>')
    out.append(f'<rect x="{X(s["warn"]):.1f}" y="{y}" width="{X(s["danger"])-X(s["warn"]):.1f}" height="{h}" fill="#f59e0b"/>')
    out.append(f'<rect x="{X(s["danger"]):.1f}" y="{y}" width="{L+pw-X(s["danger"]):.1f}" height="{h}" fill="#ef4444"/>')

    for p, lab in ((0.1, "0,1"), (1, "1"), (10, "10"), (100, "100"), (1000, "1.000"), (10000, "10.000")):
        x = X(p)
        out.append(f'<line x1="{x:.1f}" y1="{y+h}" x2="{x:.1f}" y2="{y+h+4}" stroke="#64748b" stroke-width="1"/>')
        out.append(f'<text x="{x:.1f}" y="{y+h+15}" text-anchor="middle" class="ax">{lab}</text>')

    for p, col in ((s["warn"], "#7c2d12"), (s["danger"], "#7f1d1d")):
        x = X(p)
        out.append(f'<line x1="{x:.1f}" y1="{y-3}" x2="{x:.1f}" y2="{y+h+2}" stroke="#fff" stroke-width="1.6"/>')
    out.append("</svg>")
    return "\n".join(out)


# ----------------------------------------------------------------------------
#  Skema rangkaian pembagi (SVG)
# ----------------------------------------------------------------------------
def schematic():
    return """
<svg viewBox="0 0 460 200" xmlns="http://www.w3.org/2000/svg" class="sch">
  <defs>
    <marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
      <path d="M0,0 L6,3 L0,6 z" fill="#1d4ed8"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="460" height="200" fill="#fff"/>

  <!-- modul sensor -->
  <rect x="8" y="34" width="118" height="112" rx="6" fill="#f1f5f9" stroke="#475569" stroke-width="1.6"/>
  <text x="67" y="58" text-anchor="middle" class="schb">Modul MQ</text>
  <text x="67" y="75" text-anchor="middle" class="schs">VCC &#183; GND &#183; AO</text>
  <circle cx="108" cy="108" r="4" fill="#dc2626"/>
  <text x="99" y="101" text-anchor="end" class="schs">AO</text>

  <!-- VCC -->
  <line x1="67" y1="34" x2="67" y2="16" stroke="#475569" stroke-width="1.6"/>
  <line x1="51" y1="16" x2="83" y2="16" stroke="#475569" stroke-width="2.4"/>
  <text x="67" y="11" text-anchor="middle" class="schs">5 V</text>
  <!-- GND modul -->
  <line x1="67" y1="146" x2="67" y2="164" stroke="#475569" stroke-width="1.6"/>
  <line x1="53" y1="164" x2="81" y2="164" stroke="#475569" stroke-width="2.4"/>
  <line x1="59" y1="169" x2="75" y2="169" stroke="#475569" stroke-width="2"/>
  <line x1="64" y1="174" x2="70" y2="174" stroke="#475569" stroke-width="2"/>

  <!-- AO -> node -->
  <line x1="108" y1="108" x2="196" y2="108" stroke="#dc2626" stroke-width="2"/>
  <circle cx="196" cy="108" r="4.5" fill="#dc2626"/>
  <text x="134" y="100" class="schs" fill="#dc2626">Vout</text>

  <!-- R1 -->
  <rect x="196" y="58" width="30" height="16" fill="#fff" stroke="#475569" stroke-width="1.6"/>
  <line x1="211" y1="108" x2="211" y2="74" stroke="#475569" stroke-width="1.6"/>
  <line x1="211" y1="58" x2="211" y2="42" stroke="#475569" stroke-width="1.6"/>
  <text x="232" y="69" class="schs">R1 = 10 k&#8486;</text>

  <!-- node GPIO -->
  <circle cx="211" cy="108" r="4.5" fill="#1d4ed8"/>
  <line x1="211" y1="108" x2="316" y2="108" stroke="#1d4ed8" stroke-width="2"/>
  <line x1="316" y1="108" x2="316" y2="140" stroke="#1d4ed8" stroke-width="2"/>
  <line x1="316" y1="140" x2="342" y2="140" stroke="#1d4ed8" stroke-width="2" marker-end="url(#ar)"/>
  <text x="220" y="99" class="schs" fill="#1d4ed8">Vpin = Vout / 2</text>

  <!-- R2 -->
  <rect x="196" y="126" width="30" height="16" fill="#fff" stroke="#475569" stroke-width="1.6"/>
  <line x1="211" y1="108" x2="211" y2="126" stroke="#475569" stroke-width="1.6"/>
  <line x1="211" y1="142" x2="211" y2="160" stroke="#475569" stroke-width="1.6"/>
  <text x="232" y="137" class="schs">R2 = 10 k&#8486;</text>

  <!-- GND pembagi -->
  <line x1="197" y1="160" x2="225" y2="160" stroke="#475569" stroke-width="2.4"/>
  <line x1="203" y1="165" x2="219" y2="165" stroke="#475569" stroke-width="2"/>
  <line x1="208" y1="170" x2="214" y2="170" stroke="#475569" stroke-width="2"/>

  <!-- ESP32 -->
  <rect x="344" y="104" width="108" height="66" rx="6" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
  <text x="398" y="126" text-anchor="middle" class="schb" fill="#1d4ed8">ESP32-S3</text>
  <text x="398" y="143" text-anchor="middle" class="schs" fill="#1d4ed8">GPIO 1 (MQ-2)</text>
  <text x="398" y="159" text-anchor="middle" class="schs" fill="#1d4ed8">GPIO 2 (MQ-6)</text>
</svg>
"""


# ----------------------------------------------------------------------------
#  Tabel ADC -> ppm
# ----------------------------------------------------------------------------
def sweep_rows(s):
    if s["danger"] == 2000:
        adc_list = [100, 200, 300, 400, 500, 700, 900, 980, 1160, 1300, 1500, 1700, 1900]
    else:
        adc_list = [100, 200, 300, 400, 500, 700, 900, 1100, 1300, 1500, 1730, 1860, 2000]
    rows = []
    for mv in adc_list:
        vadc = mv / 1000.0
        vout = min(vadc * DIVIDER, VC - 0.05)
        rs = rs_of(vout, s["rl"])
        ratio = rs / s["r0"]
        ppm = max(0.0, min(ppm_of(ratio, s["a"], s["b"]), 10000.0))
        if ppm >= s["danger"]:
            stat, cls = "BAHAYA", "st-bahaya"
        elif ppm >= s["warn"]:
            stat, cls = "WASPADA", "st-waspada"
        else:
            stat, cls = "AMAN", "st-aman"
        rows.append(
            f'<tr><td class="c">{idn(mv,0)}</td><td class="c">{idn(vout,2)}</td>'
            f'<td class="c">{idn(rs/1000.0,2)}</td><td class="c">{idn(ratio,2)}</td>'
            f'<td class="c b">{idn(ppm,1)}</td><td class="c {cls}">{stat}</td></tr>'
        )
    return "\n".join(rows)


def calc_card(title, vadc, vout, rs, ratio, ppm, tone):
    return f"""
      <div class="calc">
        <div class="calc-h {tone}">{title}</div>
        <div class="calc-row"><span>1. Vadc</span><code>{idn(vadc*1000,1)} mV</code></div>
        <div class="calc-row"><span>2. Vout = 2 &#215; Vadc</span><code>{idn(vout,3)} V</code></div>
        <div class="calc-row"><span>3. Rs = RL &#215; (5 &#8722; Vout) / Vout</span><code>{idn(rs,0)} &#8486;</code></div>
        <div class="calc-row"><span>4. Rs / R0</span><code>{idn(ratio,3)}</code></div>
        <div class="calc-row"><span>5. ppm = A &#215; (Rs/R0)<sup>B</sup></span><code class="big">{idn(ppm,1)} ppm</code></div>
      </div>"""


# ----------------------------------------------------------------------------
#  Halaman
# ----------------------------------------------------------------------------
def page1():
    return """
<section class="page">
  <div class="cover">
    <div class="cover-l">
      <p class="eyebrow">Sistem Prototype Kebakaran Rumah</p>
      <h1>Perhitungan Sensor<br/>MQ-2 &amp; MQ-6</h1>
      <p class="cover-sub">Dari tegangan ADC menjadi konsentrasi ppm &#8212;
      rumus, kurva datasheet, dan contoh angka untuk setiap sensor.</p>
      <p class="cover-meta">ESP32-S3 &#183; Vc = 5 V &#183; pembagi 10 k&#8486;/10 k&#8486;<br/>
      Sumber: datasheet Hanwei MQ-2 &amp; MQ-6 + firmware fireguard_esp32</p>
    </div>
    <div class="cover-r">
      <img src="datasheets/MQ-2-struct.png"/>
      <img src="datasheets/MQ-6-struct.png"/>
    </div>
  </div>

  <h3>1. Prinsip sensor</h3>
  <p>MQ-2 dan MQ-6 memakai lapisan <b>SnO<sub>2</sub></b> yang dipanaskan. Di udara bersih
  lapisan ini miskin elektron sehingga <b>resistansinya tinggi</b>. Saat ada gas/asap,
  molekul gas bereaksi di permukaan dan resistansi sensor (<b>Rs</b>) <b>turun</b>.
  Perubahan Rs inilah yang dibaca rangkaian, lalu diterjemahkan menjadi ppm.</p>

  <div class="two">
    <div class="col-img">
      <img src="datasheets/MQ-2-loop.png" class="img-loop"/>
      <p class="cap"><b>Gambar 1.</b> Rangkaian uji dasar dari datasheet. Sensor diberi
      dua tegangan: <b>VH</b> (heater) dan <b>Vc</b> (loop). Tegangan pada RL
      (<b>VRL</b>) dipakai menghitung Rs. Rangkaian MQ-6 identik.</p>
    </div>
    <div class="col-txt">
      <h3 style="margin-top:0">2. Rangkaian di perangkat ini</h3>
      <p class="kecil">Modul MQ memberi keluaran analog <b>AO</b> yang bisa mencapai 5 V,
      sedangkan ADC ESP32-S3 hanya menerima <b>3,3 V</b>. Karena itu AO dibagi dua
      dengan dua resistor 10 k&#8486;, lalu masuk ke GPIO.</p>
      """ + schematic() + """
      <p class="kecil" style="margin-top:4px">Karena dibagi dua, firmware mengalikan
      bacaan ADC dengan 2: <code>Vout = Vadc &#215; 2</code>.</p>
    </div>
  </div>

  <h3>3. Rantai perhitungan</h3>
  <div class="chain">
    <div class="cstep"><div class="cn">1</div><div class="ct">Baca ADC</div><code>Vadc = mV / 1000</code><div class="cnote">tegangan di pin</div></div>
    <div class="carrow">&#8594;</div>
    <div class="cstep"><div class="cn">2</div><div class="ct">Kembalikan</div><code>Vout = Vadc &#215; 2</code><div class="cnote">tegangan asli modul</div></div>
    <div class="carrow">&#8594;</div>
    <div class="cstep"><div class="cn">3</div><div class="ct">Hitung Rs</div><code>Rs = RL(5&#8722;Vout)/Vout</code><div class="cnote">gas naik &#8594; Rs turun</div></div>
    <div class="carrow">&#8594;</div>
    <div class="cstep"><div class="cn">4</div><div class="ct">Bandingkan</div><code>ratio = Rs / R0</code><div class="cnote">udara bersih &#8776; 10</div></div>
    <div class="carrow">&#8594;</div>
    <div class="cstep"><div class="cn">5</div><div class="ct">Konversi</div><code>ppm = A &#215; ratio<sup>B</sup></code><div class="cnote">kurva datasheet</div></div>
  </div>

  <div class="callout">
    <b>Inti yang mudah diingat:</b> gas/asap naik &#8594; Vout naik &#8594; Rs turun &#8594;
    Rs/R0 mengecil &#8594; <b>ppm membesar</b>. Nilai <b>R0</b> adalah Rs saat udara bersih,
    hasil kalibrasi satu kali per modul.
  </div>

  <h3>4. Konstanta kedua sensor</h3>
  <table class="data">
    <thead><tr><th>Parameter</th><th>MQ-2 (asap)</th><th>MQ-6 (gas LPG)</th><th>Keterangan</th></tr></thead>
    <tbody>
      <tr><td>RL efektif</td><td class="c">1.818 &#8486;</td><td class="c">952 &#8486;</td><td>resistor beban modul &#8741; pembagi</td></tr>
      <tr><td>R0 kalibrasi</td><td class="c">1.379 &#8486;</td><td class="c">1.481 &#8486;</td><td>Rs saat udara bersih</td></tr>
      <tr><td>A</td><td class="c">116,60</td><td class="c">1.009,13</td><td>skala kurva LPG</td></tr>
      <tr><td>B</td><td class="c">&#8722;2,769</td><td class="c">&#8722;2,35</td><td>kemiringan kurva</td></tr>
      <tr><td>Rs/R0 udara bersih</td><td class="c">9,83</td><td class="c">10,0</td><td>pembanding kalibrasi</td></tr>
      <tr><td>Ambang WASPADA / BAHAYA</td><td class="c">500 / 1.000 ppm</td><td class="c">1.000 / 2.000 ppm</td><td>level peringatan</td></tr>
    </tbody>
  </table>
  <div class="pfoot">Perhitungan Sensor MQ-2 &amp; MQ-6 &#183; halaman 1 / 6</div>
</section>
"""


def sensor_curve_page(key, s, num):
    a, b, rl = s["a"], s["b"], s["rl"]
    return f"""
<section class="page">
  <div class="phead">
    <div class="pnum">{num}</div>
    <div>
      <h2>{key} &#8212; Datasheet &amp; kurva</h2>
      <p class="psub">{s['gas']} &#183; kurva acuan Fig.1 (LPG) &#183; Vc = 5 V &#183; RL efektif = {idn(rl,0)} &#8486;</p>
    </div>
  </div>

  <div class="two">
    <div class="col-img">
      <img src="{s['curve']}" class="img-curve"/>
      <p class="cap"><b>Gambar {num}a.</b> Kurva sensitivitas asli dari datasheet {key} (Fig.1):
      sumbu tegak Rs/R0, sumbu datar konsentrasi gas (ppm), keduanya skala log.</p>
    </div>
    <div class="col-txt">
      <h3 style="margin-top:0">Spesifikasi datasheet</h3>
      <table class="spec">
        <tr><td>Gas deteksi</td><td>{s['gas']}</td></tr>
        <tr><td>Konsentrasi</td><td>300 &#8211; 10.000 ppm</td></tr>
        <tr><td>Tegangan loop Vc</td><td>&#8804; 24 V DC</td></tr>
        <tr><td>Tegangan heater VH</td><td>5,0 V &#177; 0,2 V</td></tr>
        <tr><td>Resistansi heater RH</td><td>31 &#8486; &#177; 3 &#8486;</td></tr>
        <tr><td>Daya heater PH</td><td>&#8804; 900 mW</td></tr>
        <tr><td>Resistansi sensor Rs</td><td>2 &#8211; 20 k&#8486;</td></tr>
        <tr><td>Preheat</td><td>&gt; 48 jam</td></tr>
      </table>
      <div class="callout" style="margin-top:9px;font-size:7.8pt">
        <b>Cara membaca grafik:</b> makin ke kanan (ppm besar) kurva makin turun,
        artinya Rs makin kecil. Titik di kiri-atas = udara bersih.
      </div>
    </div>
  </div>

  <h3>Kurva hasil persamaan firmware</h3>
  <p class="kecil">Garis berwarna adalah persamaan <b>ppm = {idn(a,2)} &#215; (Rs/R0)<sup>{idn(b,3)}</sup></b>
  yang dipakai perangkat. Lingkaran kosong = dua titik acuan yang diambil dari kurva LPG datasheet.</p>
  {chart(key, s)}
  <div class="legend2">
    <span><i class="dot" style="background:{s['color']}"></i> persamaan firmware</span>
    <span><i class="dot" style="background:#16a34a"></i> udara bersih (Rs/R0 = {idn(s['clean'],2)})</span>
    <span><i class="dot" style="background:#f59e0b"></i> zona WASPADA</span>
    <span><i class="dot" style="background:#ef4444"></i> zona BAHAYA</span>
  </div>

  <h3>Dari kurva ke persamaan</h3>
  <p class="kecil">Kurva datasheet berbentuk garis lurus pada kertas log-log, sehingga dapat
  ditulis sebagai <code>ppm = A &#215; (Rs/R0)<sup>B</sup></code>. Dua titik acuan pada kurva LPG
  ({idn(s['p1_ppm'],0)} ppm dan {idn(s['p2_ppm'],0)} ppm) dipakai untuk mencari A dan B:</p>
  <div class="formula">
    <div class="fbox"><span class="fl">Titik 1 (datasheet)</span><code>{idn(s['p1_ppm'],0)} ppm &#8594; r = {idn(ratio_at_ppm(s['p1_ppm'],a,b),4)}</code></div>
    <div class="fbox"><span class="fl">Titik 2 (datasheet)</span><code>{idn(s['p2_ppm'],0)} ppm &#8594; r = {idn(ratio_at_ppm(s['p2_ppm'],a,b),4)}</code></div>
    <div class="fbox"><span class="fl">Kemiringan</span><code>B = ln(ppm&#8322;/ppm&#8321;) &#247; ln(r&#8322;/r&#8321;)</code><code class="res">= {idn(b,3)}</code></div>
    <div class="fbox"><span class="fl">Skala</span><code>A = ppm&#8321; &#215; r&#8321;<sup>&#8722;B</sup></code><code class="res">= {idn(a,2)}</code></div>
  </div>
  <div class="pfoot">Perhitungan Sensor MQ-2 &amp; MQ-6 &#183; halaman {num} / 6</div>
</section>
"""


def sensor_calc_page(key, s, num):
    a, b, rl, r0 = s["a"], s["b"], s["rl"], s["r0"]
    # contoh A: udara bersih terukur
    vadc1 = s["adc_clean"] / 1000.0
    vout1 = vadc1 * DIVIDER
    rs1 = rs_of(vout1, rl)
    ratio1 = rs1 / r0
    ppm1 = ppm_of(ratio1, a, b)
    # contoh B: tepat ambang BAHAYA
    ratio2 = ratio_at_ppm(s["danger"], a, b)
    rs2 = ratio2 * r0
    vout2 = VC * rl / (rs2 + rl)
    vadc2 = vout2 / DIVIDER

    warn_adc = ceil10(vadc_at_ppm(s["warn"], s) * 1000)
    dang_adc = ceil10(vadc_at_ppm(s["danger"], s) * 1000)
    full_adc = ceil10(vadc_at_ppm(10000, s) * 1000)
    ppm_warn = ppm_at_adc(s, warn_adc)
    ppm_dang = ppm_at_adc(s, dang_adc)

    return f"""
<section class="page">
  <div class="phead">
    <div class="pnum">{num}</div>
    <div>
      <h2>{key} &#8212; Perhitungan &amp; tabel</h2>
      <p class="psub">Langkah angka nyata, peta status, dan tabel konversi ADC &#8594; ppm</p>
    </div>
  </div>

  <h3 style="margin-top:4px">1. Rantai rumus</h3>
  <div class="formula">
    <div class="fbox"><span class="fl">Rs menurut datasheet</span><code>Rs = (Vc / VRL &#8722; 1) &#215; RL</code></div>
    <div class="fbox"><span class="fl">VRL di pin ADC</span><code>VRL = Vout / 2 = Vadc</code></div>
    <div class="fbox"><span class="fl">Substitusi</span><code>Rs = RL &#215; (5 &#8722; Vout) / Vout</code></div>
    <div class="fbox"><span class="fl">Perbandingan</span><code>ratio = Rs / R0</code></div>
    <div class="fbox"><span class="fl">Konversi ppm</span><code>ppm = A &#215; ratio<sup>B</sup></code></div>
  </div>

  <h3>2. Contoh perhitungan</h3>
  <div class="calcwrap">
    {calc_card("Contoh A &#8212; udara bersih (terukur)", vadc1, vout1, rs1, ratio1, ppm1, "hijau")}
    {calc_card(f"Contoh B &#8212; ambang BAHAYA {idn(s['danger'],0)} ppm", vadc2, vout2, rs2, ratio2, s["danger"], "merah")}
  </div>

  <h3>3. Peta status</h3>
  {status_map(s)}
  <div class="legend2" style="margin-top:2px">
    <span><i class="dot" style="background:#10b981"></i> AMAN &lt; {idn(s['warn'],0)} ppm</span>
    <span><i class="dot" style="background:#f59e0b"></i> WASPADA {idn(s['warn'],0)}&#8211;{idn(s['danger'],0)} ppm</span>
    <span><i class="dot" style="background:#ef4444"></i> BAHAYA &gt; {idn(s['danger'],0)} ppm</span>
  </div>

  <h3>4. Tabel pembacaan ADC &#8594; ppm</h3>
  <table class="data">
    <thead><tr>
      <th>Vadc (mV)</th><th>Vout (V)</th><th>Rs (k&#8486;)</th><th>Rs/R0</th><th>ppm</th><th>Status</th>
    </tr></thead>
    <tbody>
      {sweep_rows(s)}
    </tbody>
  </table>

  <p class="note">
    <b>Batas perhitungan:</b> Vout dibatasi maksimum 4,95 V (mendekati Vc) agar Rs tidak
    pernah nol, dan hasil ppm di-<i>clamp</i> pada <b>0&#8211;10.000 ppm</b> sesuai firmware.
    Di atas 10.000 ppm sensor sudah jenuh, jadi angka tidak lagi akurat.
  </p>

  <div class="two" style="margin-top:4px">
    <div class="col-txt" style="flex:0 0 47%">
      <h3 style="margin-top:2px">5. Titik penting</h3>
      <table class="data">
        <thead><tr><th>Kondisi</th><th>Vadc</th><th>ppm</th></tr></thead>
        <tbody>
          <tr><td>Udara bersih</td><td class="c">{idn(s['adc_clean'],0)} mV</td><td class="c">{idn(ppm1,1)}</td></tr>
          <tr><td>Mulai WASPADA</td><td class="c">{idn(warn_adc,0)} mV</td><td class="c">{idn(ppm_warn,0)}</td></tr>
          <tr><td>Mulai BAHAYA</td><td class="c">{idn(dang_adc,0)} mV</td><td class="c">{idn(ppm_dang,0)}</td></tr>
          <tr><td>Sensor jenuh</td><td class="c">&#8805; {idn(full_adc,0)} mV</td><td class="c">10.000</td></tr>
        </tbody>
      </table>
    </div>
    <div class="col-txt">
      <h3 style="margin-top:2px">6. Cara pakai di lapangan</h3>
      <ul class="notes">
        <li>Angka ppm di dashboard adalah hasil tabel di atas.</li>
        <li>Bandingkan dengan ambang WASPADA/BAHAYA untuk menentukan level.</li>
        <li>Butuh angka mentah? Kirim perintah <code>GAS</code> di Serial Monitor Arduino IDE.</li>
        <li>Nilai <b>0,0 ppm</b> bukan berarti tidak ada gas &#8212; bisa jadi konsentrasinya sangat rendah.</li>
      </ul>
    </div>
  </div>
  <div class="pfoot">Perhitungan Sensor MQ-2 &amp; MQ-6 &#183; halaman {num} / 6</div>
</section>
"""


def page6():
    return """
<section class="page">
  <div class="phead">
    <div class="pnum">6</div>
    <div>
      <h2>Perbandingan, kalibrasi &amp; catatan</h2>
      <p class="psub">Ringkasan kedua sensor dan cara menjaga hasil pembacaan tetap akurat</p>
    </div>
  </div>

  <h3 style="margin-top:4px">Perbandingan MQ-2 dan MQ-6</h3>
  <table class="data wide">
    <thead><tr><th>Aspek</th><th>MQ-2 (asap)</th><th>MQ-6 (gas LPG)</th></tr></thead>
    <tbody>
      <tr><td>Gas yang dideteksi</td><td>asap &amp; gas mudah terbakar (LPG, propana, H<sub>2</sub>, metana)</td><td>LPG, butana, propana</td></tr>
      <tr><td>Kurva acuan</td><td>Fig.1 LPG</td><td>Fig.1 LPG</td></tr>
      <tr><td>RL efektif</td><td>1.818 &#8486;</td><td>952 &#8486;</td></tr>
      <tr><td>R0 kalibrasi</td><td>1.379 &#8486;</td><td>1.481 &#8486;</td></tr>
      <tr><td>A (skala)</td><td>116,60</td><td>1.009,13</td></tr>
      <tr><td>B (kemiringan)</td><td>&#8722;2,769</td><td>&#8722;2,35</td></tr>
      <tr><td>Rs/R0 di udara bersih</td><td>9,83</td><td>10,0</td></tr>
      <tr><td>ppm di udara bersih</td><td>&#8776; 0,2 ppm</td><td>&#8776; 4,5 ppm</td></tr>
      <tr><td>Ambang WASPADA</td><td>500 ppm</td><td>1.000 ppm</td></tr>
      <tr><td>Ambang BAHAYA</td><td>1.000 ppm</td><td>2.000 ppm</td></tr>
    </tbody>
  </table>

  <div class="two" style="margin-top:12px">
    <div class="col-txt">
      <h3 style="margin-top:0">Kalibrasi R0</h3>
      <p class="kecil">R0 adalah Rs sensor saat berada di <b>udara bersih</b>. Nilainya
      dipakai sebagai pembanding agar pembacaan tidak terpengaruh usia sensor.</p>
      <div class="formula" style="display:block">
        <div class="fbox" style="margin-bottom:5px"><span class="fl">MQ-2</span><code>R0 = Rs(bersih) / 9,83</code></div>
        <div class="fbox"><span class="fl">MQ-6</span><code>R0 = Rs(bersih) / 10,0</code></div>
      </div>
      <ol class="steps">
        <li>Nyalakan alat di udara bersih, tunggu <b>5&#8211;10 menit</b> (preheat).</li>
        <li>Buka <b>Serial Monitor Arduino IDE</b> (115200 baud), kirim perintah <code>GAS</code>.</li>
        <li>Catat Rs yang tampil, hitung R0 dengan rumus di atas.</li>
        <li>Tulis nilai R0 ke <code>MQ2_R0</code> / <code>MQ6_R0</code> di firmware.</li>
      </ol>
    </div>
    <div class="col-txt">
      <h3 style="margin-top:0">Catatan penting</h3>
      <ul class="notes">
        <li>Angka ppm adalah <b>perkiraan</b> dari kurva tipikal datasheet, bukan alat ukur bersertifikat.</li>
        <li>Sensor MQ butuh <b>preheat &gt; 48 jam</b> untuk hasil paling stabil.</li>
        <li>Hindari uap silikon, gas korosif, air, dan kondensasi &#8212; dapat merusak sensitivitas.</li>
        <li>Hasil dipengaruhi suhu &amp; kelembapan (lihat Fig.2 datasheet).</li>
        <li>Nilai ppm di-clamp <b>0&#8211;10.000 ppm</b> oleh firmware.</li>
        <li>Kalibrasi ulang R0 bila modul diganti atau pembacaan udara bersih bergeser jauh.</li>
      </ul>
    </div>
  </div>

  <h3 style="margin-top:12px">Kenapa ppm di udara bersih tidak nol?</h3>
  <p class="kecil">Persamaan <code>A &#215; (Rs/R0)<sup>B</sup></code> adalah garis lurus pada kertas
  log-log. Garis itu paling akurat di daerah konsentrasi tinggi (ratusan sampai ribuan ppm).
  Saat diekstrapolasi ke udara bersih, hasilnya kecil tetapi tidak nol: sekitar <b>0,2 ppm</b>
  (MQ-2) dan <b>4,5 ppm</b> (MQ-6). Nilai ini normal dan jauh di bawah ambang WASPADA,
  sehingga aplikasi tetap menampilkan status AMAN.</p>

  <h3>Alur data ke aplikasi</h3>
  <div class="chain">
    <div class="cstep"><div class="ct">Sensor MQ</div><code>AO &#8594; pembagi</code><div class="cnote">keluaran analog</div></div>
    <div class="carrow">&#8594;</div>
    <div class="cstep"><div class="ct">ESP32-S3</div><code>ADC &#8594; ppm</code><div class="cnote">rumus di dokumen ini</div></div>
    <div class="carrow">&#8594;</div>
    <div class="cstep"><div class="ct">Firebase</div><code>RTDB</code><div class="cnote">status tiap 500 ms</div></div>
    <div class="carrow">&#8594;</div>
    <div class="cstep"><div class="ct">Web &amp; Telegram</div><code>dashboard</code><div class="cnote">grafik + notifikasi</div></div>
  </div>

  <h3 style="margin-top:14px">Referensi</h3>
  <ol class="refs">
    <li>Hanwei Electronics. <i>MQ-2 Semiconductor Sensor for Combustible Gas</i> (datasheet).
      https://www.pololu.com/file/0J309/MQ2.pdf</li>
    <li>Hanwei Electronics. <i>MQ-6 Semiconductor Sensor for LPG</i> (datasheet).
      https://www.pololu.com/file/0J312/MQ6.pdf</li>
    <li>Firmware <i>fireguard_esp32.ino</i> &#8212; fungsi <code>readMQ()</code> dan konstanta
      <code>MQ2_RL</code>, <code>MQ2_R0</code>, <code>MQ2_A</code>, <code>MQ2_B</code>,
      <code>MQ6_RL</code>, <code>MQ6_R0</code>, <code>MQ6_A</code>, <code>MQ6_B</code>.</li>
  </ol>

  <div class="foot">
    Sistem Prototype Kebakaran Rumah &#183; monitoringkebakaranrumah.web.app &#183;
    dokumen dibuat otomatis oleh <i>docs/build_mq_pdf.py</i> &#183; halaman 6 / 6
  </div>
</section>
"""


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Segoe UI", Arial, sans-serif;
  color: #1f2937;
  font-size: 9.2pt;
  line-height: 1.36;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.page {
  width: 210mm;
  height: 297mm;
  padding: 12mm 13mm 12mm;
  page-break-after: always;
  overflow: hidden;
  position: relative;
}
.page:last-child { page-break-after: auto; }
h1 { font-size: 25pt; margin: 0 0 8px; color: #0f172a; line-height: 1.1; letter-spacing: -0.4px; }
h2 { font-size: 14pt; margin: 0 0 2px; color: #0f172a; }
h3 { font-size: 10.5pt; margin: 9px 0 4px; color: #0f172a; }
p { margin: 0 0 5px; }
code { font-family: Consolas, "Courier New", monospace; }
.kecil { font-size: 8.3pt; color: #475569; }

/* ---------- cover ---------- */
.cover { display: flex; gap: 10mm; align-items: flex-start; border-bottom: 3px solid #dc2626; padding-bottom: 4mm; }
.cover-l { flex: 1.15; }
.cover-r { flex: 0.85; }
.cover-r img { width: 100%; border: 1px solid #e2e8f0; border-radius: 4px; margin-bottom: 3mm; }
.eyebrow { font-size: 8.5pt; letter-spacing: 1.6px; text-transform: uppercase; color: #dc2626; font-weight: 700; margin: 0 0 6px; }
.cover-sub { font-size: 10pt; color: #334155; margin: 2px 0 10px; }
.cover-meta { font-size: 8pt; color: #64748b; line-height: 1.5; }

/* ---------- section header ---------- */
.phead { display: flex; gap: 4mm; align-items: center; border-bottom: 2px solid #0f172a; padding-bottom: 4px; margin-bottom: 8px; }
.pnum { width: 11mm; height: 11mm; border-radius: 50%; background: #dc2626; color: #fff;
        font-size: 15pt; font-weight: 700; display: flex; align-items: center; justify-content: center; flex: 0 0 auto; }
.psub { font-size: 8.2pt; color: #64748b; margin: 0; }

/* ---------- layout ---------- */
.two { display: flex; gap: 5mm; }
.col-img { flex: 0 0 46%; }
.col-txt { flex: 1; }
.img-curve { width: 100%; border: 1px solid #e2e8f0; border-radius: 3px; }
.img-loop { width: 92%; display: block; margin: 0 auto; }
.cap { font-size: 7.6pt; color: #64748b; margin-top: 3px; line-height: 1.35; }
.cap b { color: #334155; }

/* ---------- tables ---------- */
table { border-collapse: collapse; width: 100%; }
.spec td { border-bottom: 1px solid #e2e8f0; padding: 2.4px 5px; font-size: 8pt; }
.spec td:first-child { color: #64748b; width: 46%; }
.data th { background: #0f172a; color: #fff; font-size: 8pt; font-weight: 600; padding: 3.5px 5px; }
.data td { border-bottom: 1px solid #e2e8f0; padding: 3px 5px; font-size: 8.2pt; }
.data tbody tr:nth-child(even) td { background: #f8fafc; }
.data .c { text-align: center; }
.data .b { font-weight: 700; color: #0f172a; }
.data.wide td { font-size: 8.4pt; padding: 3.4px 6px; }
.st-aman { color: #047857; font-weight: 600; }
.st-waspada { color: #b45309; font-weight: 600; }
.st-bahaya { color: #b91c1c; font-weight: 700; }

/* ---------- chart ---------- */
.chart { width: 100%; height: auto; display: block; border: 1px solid #e2e8f0; border-radius: 4px; }
.ax { font-size: 8px; fill: #64748b; font-family: Arial, sans-serif; }
.axt { font-size: 9px; fill: #334155; font-family: Arial, sans-serif; font-weight: 600; }
.lbl { font-size: 9px; font-weight: 700; font-family: Arial, sans-serif; }
.lbl2 { font-size: 8px; font-family: Arial, sans-serif; }
.zm { font-size: 9px; font-weight: 700; fill: #fff; font-family: Arial, sans-serif; letter-spacing: 0.5px; }
.legend2 { display: flex; gap: 14px; flex-wrap: wrap; font-size: 7.8pt; color: #475569; margin: 4px 0 0; }
.dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 4px; }

/* ---------- schematic ---------- */
.sch { width: 100%; height: auto; display: block; border: 1px solid #e2e8f0; border-radius: 4px; }
.schb { font-size: 11px; font-weight: 700; fill: #0f172a; font-family: Arial, sans-serif; }
.schs { font-size: 9.5px; fill: #475569; font-family: Arial, sans-serif; }

/* ---------- formula ---------- */
.formula { display: flex; gap: 3mm; margin: 4px 0 8px; }
.fbox { flex: 1; border: 1px solid #e2e8f0; border-top: 3px solid #dc2626; border-radius: 4px; padding: 4px 6px; background: #fafafa; }
.fl { display: block; font-size: 7.2pt; color: #64748b; margin-bottom: 2px; }
.fbox code { font-size: 8pt; font-weight: 700; color: #0f172a; }
.fbox code.res { display: block; color: #b91c1c; margin-top: 2px; }

/* ---------- worked examples ---------- */
.calcwrap { display: flex; gap: 4mm; margin-bottom: 6px; }
.calc { flex: 1; border: 1px solid #e2e8f0; border-radius: 5px; overflow: hidden; }
.calc-h { font-size: 8.4pt; font-weight: 700; color: #fff; padding: 4px 8px; }
.calc-h.hijau { background: #15803d; }
.calc-h.merah { background: #b91c1c; }
.calc-row { display: flex; justify-content: space-between; align-items: baseline; padding: 3px 8px; border-bottom: 1px solid #f1f5f9; font-size: 7.9pt; }
.calc-row span { color: #475569; }
.calc-row code { font-weight: 600; color: #0f172a; }
.calc-row .big { font-size: 10pt; font-weight: 800; color: #dc2626; }

/* ---------- chain ---------- */
.chain { display: flex; align-items: stretch; gap: 2mm; margin: 6px 0 4px; }
.cstep { flex: 1; border: 1px solid #cbd5e1; border-radius: 5px; padding: 5px 6px; text-align: center; background: #f8fafc; }
.cstep .cn { width: 16px; height: 16px; border-radius: 50%; background: #0f172a; color: #fff; font-size: 8pt;
             font-weight: 700; display: flex; align-items: center; justify-content: center; margin: 0 auto 3px; }
.cstep .ct { font-size: 8pt; font-weight: 700; color: #0f172a; }
.cstep code { display: block; font-size: 7.6pt; color: #b91c1c; margin: 2px 0 1px; }
.cstep .cnote { font-size: 6.8pt; color: #64748b; }
.carrow { display: flex; align-items: center; color: #94a3b8; font-size: 13pt; }

/* ---------- callout / note ---------- */
.callout { margin-top: 8px; padding: 6px 9px; background: #eff6ff; border: 1px solid #bfdbfe;
           border-left: 4px solid #1d4ed8; border-radius: 4px; font-size: 8.4pt; color: #1e3a8a; }
.note { margin-top: 8px; padding: 5px 8px; background: #fffbeb; border: 1px solid #fcd34d;
        border-left: 4px solid #f59e0b; border-radius: 4px; font-size: 7.8pt; color: #78350f; }

/* ---------- page 6 ---------- */
.steps { margin: 4px 0 0; padding-left: 15px; font-size: 8.2pt; color: #334155; }
.steps li { margin-bottom: 2px; }
.notes { margin: 4px 0 0; padding-left: 14px; font-size: 8.2pt; color: #334155; }
.notes li { margin-bottom: 3px; }
.refs { margin: 4px 0 0; padding-left: 15px; font-size: 7.8pt; color: #475569; }
.refs li { margin-bottom: 2px; }
.foot { position: absolute; left: 13mm; right: 13mm; bottom: 7mm; border-top: 1px solid #e2e8f0;
        padding-top: 4px; font-size: 7.2pt; color: #94a3b8; }
.pfoot { position: absolute; left: 13mm; right: 13mm; bottom: 7mm; border-top: 1px solid #e2e8f0;
         padding-top: 4px; font-size: 7.2pt; color: #94a3b8; }
"""


def main():
    html = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8" />
<title>Perhitungan Sensor MQ-2 &amp; MQ-6 &#8212; Sistem Prototype Kebakaran Rumah</title>
<style>{CSS}</style>
</head>
<body>
{page1()}
{sensor_curve_page("MQ-2", SENSORS["MQ-2"], 2)}
{sensor_calc_page("MQ-2", SENSORS["MQ-2"], 3)}
{sensor_curve_page("MQ-6", SENSORS["MQ-6"], 4)}
{sensor_calc_page("MQ-6", SENSORS["MQ-6"], 5)}
{page6()}
</body>
</html>
"""
    out = os.path.join(BASE, "mq-calculation.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("written:", out, len(html), "bytes")

    for k, s in SENSORS.items():
        p1 = ratio_at_ppm(s["p1_ppm"], s["a"], s["b"])
        p2 = ratio_at_ppm(s["p2_ppm"], s["a"], s["b"])
        bb = math.log(s["p2_ppm"] / s["p1_ppm"]) / math.log(p2 / p1)
        aa = s["p1_ppm"] * p1 ** (-bb)
        print(f"\n{k}: RL={s['rl']:.0f} R0={s['r0']:.0f} A={s['a']} B={s['b']}")
        print(f"   titik1 {s['p1_ppm']} ppm ratio {p1:.4f} | titik2 {s['p2_ppm']} ppm ratio {p2:.4f}")
        print(f"   derivasi A={aa:.2f} B={bb:.4f}")
        print(f"   vadc clean {vadc_at_ppm(ppm_of(s['clean'],s['a'],s['b']),s)*1000:.1f} mV"
              f" | warn {vadc_at_ppm(s['warn'],s)*1000:.1f} mV"
              f" | danger {vadc_at_ppm(s['danger'],s)*1000:.1f} mV")


if __name__ == "__main__":
    main()
