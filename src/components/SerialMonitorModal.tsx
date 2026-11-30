/**
 * Modal "Monitor Serial" — berbicara langsung dengan ESP32 lewat Web Serial API.
 *
 * Perintah yang dipahami firmware (tanpa parameter, diakhiri Enter):
 *   GAS  → ADC mentah + tegangan + ppm MQ-2 (asap) & MQ-6 (gas)
 *   SUHU → nilai raw 16-bit DS18B20 + suhu °C
 *   API  → ADC ADS1115 4 titik + baseline + threshold + status api
 *
 * Catatan: Web Serial hanya tersedia di Chrome/Edge desktop, butuh HTTPS
 * (web.app sudah HTTPS) dan port COM tidak boleh sedang dipakai Arduino IDE.
 */
import { useEffect, useRef, useState } from 'react';
import { ModalShell } from './SettingsModal';
import { Terminal3D } from './icons';
import { PlugZap, Unplug, Loader2, AlertTriangle, Trash2, Send } from 'lucide-react';

interface SerialPortLike {
  readable: ReadableStream<Uint8Array> | null;
  writable: WritableStream<Uint8Array> | null;
  open: (options: { baudRate: number }) => Promise<void>;
  close: () => Promise<void>;
}

interface SerialNavigator {
  serial: { requestPort: () => Promise<SerialPortLike> };
}

const BAUD = 115200;
const MAX_LINES = 500;

export function SerialMonitorModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const [supported, setSupported] = useState(true);
  const [connected, setConnected] = useState(false);
  const [connecting, setConnecting] = useState(false);
  const [lines, setLines] = useState<string[]>([]);
  const [input, setInput] = useState('');
  const [error, setError] = useState<string | null>(null);

  const portRef = useRef<SerialPortLike | null>(null);
  const readerRef = useRef<ReadableStreamDefaultReader<Uint8Array> | null>(null);
  const closedByUser = useRef(false);
  const partialRef = useRef('');
  const consoleRef = useRef<HTMLDivElement | null>(null);
  const mountedRef = useRef(true);

  // Dukungan browser + penanda mount (cegah setState setelah unmount).
  useEffect(() => {
    mountedRef.current = true;
    setSupported(typeof navigator !== 'undefined' && 'serial' in navigator);
    return () => {
      mountedRef.current = false;
    };
  }, []);

  // Bersihkan koneksi saat komponen dilepas (halaman ditutup / pindah).
  useEffect(() => {
    return () => {
      closedByUser.current = true;
      const reader = readerRef.current;
      readerRef.current = null;
      if (reader) reader.cancel().catch(() => {});
      const port = portRef.current;
      portRef.current = null;
      if (port) port.close().catch(() => {});
    };
  }, []);

  // Auto-scroll console ke baris terbaru.
  useEffect(() => {
    consoleRef.current?.scrollTo({ top: consoleRef.current.scrollHeight });
  }, [lines]);

  function pushLines(incoming: string[]) {
    if (incoming.length === 0) return;
    setLines((prev) => [...prev, ...incoming].slice(-MAX_LINES));
  }

  async function readLoop(port: SerialPortLike) {
    const decoder = new TextDecoder();
    try {
      while (port.readable) {
        const reader = port.readable.getReader();
        readerRef.current = reader;
        try {
          for (;;) {
            const { value, done } = await reader.read();
            if (done) break;
            if (!value) continue;
            const text = decoder.decode(value, { stream: true });
            const parts = (partialRef.current + text).split(/\r?\n/);
            partialRef.current = parts.pop() ?? '';
            pushLines(parts.filter((s) => s.length > 0));
          }
        } finally {
          try {
            reader.releaseLock();
          } catch {
            /* stream mungkin sudah error — abaikan */
          }
          readerRef.current = null;
        }
      }
    } catch {
      if (!closedByUser.current && mountedRef.current) {
        setError('Koneksi serial terputus. Cabut-colok USB lalu klik Hubungkan lagi.');
      }
    } finally {
      if (mountedRef.current) setConnected(false);
      portRef.current = null;
    }
  }

  async function connect() {
    setError(null);
    if (!('serial' in navigator)) {
      setError('Browser ini tidak mendukung Web Serial. Gunakan Chrome/Edge desktop.');
      return;
    }
    setConnecting(true);
    try {
      const nav = navigator as unknown as SerialNavigator;
      const port = await nav.serial.requestPort();
      await port.open({ baudRate: BAUD });
      portRef.current = port;
      closedByUser.current = false;
      partialRef.current = '';
      setConnected(true);
      pushLines([`# Terhubung @ ${BAUD} baud`]);
      void readLoop(port);
    } catch (e) {
      const err = e as { name?: string; message?: string };
      // NotFoundError = pengguna menutup dialog pemilihan port (bukan error).
      if (err?.name !== 'NotFoundError') {
        setError(err?.message ? `Gagal membuka port: ${err.message}` : 'Gagal membuka port serial.');
      }
    } finally {
      setConnecting(false);
    }
  }

  async function disconnect() {
    closedByUser.current = true;
    const reader = readerRef.current;
    readerRef.current = null;
    if (reader) {
      try {
        await reader.cancel();
      } catch {
        /* abaikan */
      }
      // beri kesempatan readLoop melepas lock sebelum port ditutup
      await new Promise((r) => setTimeout(r, 80));
    }
    const port = portRef.current;
    portRef.current = null;
    if (port) {
      try {
        await port.close();
      } catch {
        /* abaikan */
      }
      if (mountedRef.current) pushLines(['# Terputus']);
    }
    if (mountedRef.current) setConnected(false);
  }

  // Menutup modal = lepaskan port COM supaya bisa dipakai Arduino IDE lagi.
  useEffect(() => {
    if (open) return;
    void disconnect();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  async function send(text: string) {
    const cmd = text.trim();
    if (!cmd) return;
    const port = portRef.current;
    if (!port?.writable) {
      setError('Belum terhubung ke perangkat.');
      return;
    }
    try {
      const writer = port.writable.getWriter();
      await writer.write(new TextEncoder().encode(cmd + '\n'));
      writer.releaseLock();
      pushLines([`> ${cmd}`]);
      setError(null);
    } catch {
      setError('Gagal mengirim perintah — periksa koneksi serial.');
    }
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    void send(input);
    setInput('');
  }

  return (
    <ModalShell open={open} onClose={onClose} title="Monitor Serial" icon={<Terminal3D className="w-6 h-6" />} wide>
      <div className="space-y-3">
        {/* Status + tombol koneksi */}
        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-bold ${
              connected ? 'bg-safe/15 text-safe' : 'bg-danger/15 text-danger'
            }`}
          >
            <span className={`w-1.5 h-1.5 rounded-full ${connected ? 'bg-safe animate-pulse' : 'bg-danger'}`} />
            {connected ? 'Terhubung' : 'Terputus'}
          </span>
          <span className="text-xs text-slate-500">{BAUD} baud</span>
          <div className="flex-1" />
          {connected ? (
            <button
              onClick={() => void disconnect()}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-bg-line text-slate-200 text-xs font-semibold hover:text-danger transition-colors"
            >
              <Unplug className="w-4 h-4" /> Putuskan
            </button>
          ) : (
            <button
              onClick={() => void connect()}
              disabled={connecting}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-primary text-white text-xs font-semibold hover:bg-primary-light transition-colors disabled:opacity-60"
            >
              {connecting ? <Loader2 className="w-4 h-4 animate-spin" /> : <PlugZap className="w-4 h-4" />}
              Hubungkan
            </button>
          )}
        </div>

        {!supported && (
          <div className="flex items-start gap-2 rounded-lg bg-warning/10 border border-warning/30 px-3 py-2 text-xs text-warning">
            <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
            <span>
              Browser ini tidak mendukung Web Serial. Gunakan <b>Chrome atau Edge versi desktop</b> (Android/iOS
              tidak didukung), dan pastikan situs dibuka lewat HTTPS.
            </span>
          </div>
        )}

        {error && (
          <div className="flex items-start gap-2 rounded-lg bg-danger/10 border border-danger/30 px-3 py-2 text-xs text-danger">
            <AlertTriangle className="w-4 h-4 flex-shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        {/* Console output */}
        <div
          ref={consoleRef}
          className="h-64 overflow-y-auto rounded-xl bg-black/60 border border-bg-line p-3 font-mono text-[11px] leading-relaxed text-emerald-300 whitespace-pre-wrap break-words"
        >
          {lines.length === 0 ? (
            <span className="text-slate-500">
              Belum ada data. Klik <b>Hubungkan</b>, pilih port ESP32, lalu kirim perintah.
            </span>
          ) : (
            lines.map((line, i) => (
              <div key={i} className={line.startsWith('>') ? 'text-sky-300' : line.startsWith('#') ? 'text-slate-400' : ''}>
                {line}
              </div>
            ))
          )}
        </div>

        {/* Perintah cepat */}
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-400">Perintah cepat:</span>
          {(['GAS', 'SUHU', 'API'] as const).map((cmd) => (
            <button
              key={cmd}
              onClick={() => void send(cmd)}
              disabled={!connected}
              className="px-3 py-1.5 rounded-lg bg-bg-soft border border-bg-line text-xs font-mono font-semibold text-primary-light hover:border-primary/50 transition-colors disabled:opacity-40"
              title={
                cmd === 'GAS'
                  ? 'ADC & ppm MQ-2 / MQ-6'
                  : cmd === 'SUHU'
                    ? 'Raw & suhu DS18B20'
                    : 'ADC & status 4 sensor api'
              }
            >
              {cmd}
            </button>
          ))}
          <div className="flex-1" />
          <button
            onClick={() => setLines([])}
            disabled={lines.length === 0}
            className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-bg-line text-slate-300 text-xs hover:text-danger transition-colors disabled:opacity-40"
          >
            <Trash2 className="w-3.5 h-3.5" /> Bersihkan
          </button>
        </div>

        {/* Input bebas */}
        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={!connected}
            placeholder="Ketik perintah, mis. GAS"
            className="flex-1 min-w-0 rounded-lg bg-bg-soft border border-bg-line px-3 py-2 text-sm font-mono text-white placeholder:text-slate-500 focus:outline-none focus:border-primary/60 disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={!connected || input.trim().length === 0}
            className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-primary text-white text-xs font-semibold hover:bg-primary-light transition-colors disabled:opacity-40"
          >
            <Send className="w-4 h-4" /> Kirim
          </button>
        </form>

        <p className="text-[11px] leading-relaxed text-slate-500">
          Hanya Chrome/Edge desktop. <b>Tutup Serial Monitor Arduino IDE</b> sebelum menekan Hubungkan — satu port
          COM tidak bisa dipakai dua aplikasi. Menutup jendela ini otomatis memutus koneksi.
        </p>
      </div>
    </ModalShell>
  );
}
