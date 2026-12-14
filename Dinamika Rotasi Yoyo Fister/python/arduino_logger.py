"""
arduino_logger.py
Skrip akuisisi data eksperimen dari Arduino via port Serial ke berkas CSV.

Mendukung dua mode:
1. Mode perangkat keras nyata (--port COM3) menggunakan pyserial.
2. Mode simulasi uji (--mock) untuk menghasilkan dataset contoh terkalibrasi
   sesuai rancangan faktorial 4 x 3 (10 pengulangan per kombinasi) saat
   menguji pipeline pengolahan data sebelum pengambilan data laboratorium.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path
import sys
import time

# Pastikan bisa mengimpor modul lokal saat dijalankan langsung
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from physics_model import YoyoParams, build_factorial_grid, simulate_yoyo


def record_from_serial(port: str, baud: int, out_summary_csv: Path, out_trace_csv: Path) -> None:
    """Membaca stream CSV dari Arduino dan menyimpannya ke file ringkasan & trace."""
    try:
        import serial  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Pustaka 'pyserial' belum terpasang. Jalankan 'pip install pyserial' "
            "atau gunakan '--mock' untuk uji coba tanpa papan Arduino."
        ) from exc

    out_summary_csv.parent.mkdir(parents=True, exist_ok=True)
    out_trace_csv.parent.mkdir(parents=True, exist_ok=True)

    print(f"Menghubungkan ke {port} @ {baud} baud... (Tekan Ctrl+C untuk berhenti)")
    with serial.Serial(port, baud, timeout=1.0) as ser, \
            out_summary_csv.open("w", newline="", encoding="utf-8") as f_sum, \
            out_trace_csv.open("w", newline="", encoding="utf-8") as f_tr:
        sum_writer = csv.writer(f_sum)
        tr_writer = csv.writer(f_tr)
        sum_writer.writerow(["combo", "d_a_mm", "dist_label", "trial", "t_exp_s", "h_m", "pulses"])
        tr_writer.writerow(["combo", "trial", "t_s", "y_m", "pulses"])

        time.sleep(2.0)  # Tunggu auto-reset Arduino
        print("Siap menerima data. Kirim perintah seperti 'START,d8_M2,1' atau tekan tombol ARM di rig.")

        try:
            while True:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                print(f"[ARDUINO] {line}")
                parts = line.split(",")
                tag = parts[0]
                if tag == "SAMPLE" and len(parts) >= 6:
                    combo, trial, t_ms, y_m, pulses = parts[1:6]
                    tr_writer.writerow([combo, int(trial), float(t_ms) / 1000.0, float(y_m), int(pulses)])
                    f_tr.flush()
                elif tag == "DONE" and len(parts) >= 6:
                    combo, trial, t_total_s, h_m, pulses = parts[1:6]
                    d_mm = float(combo.split("_")[0].lstrip("d")) if "_" in combo else 0.0
                    dist_label = combo.split("_")[1] if "_" in combo else "M2"
                    sum_writer.writerow([combo, d_mm, dist_label, int(trial), float(t_total_s), float(h_m), int(pulses)])
                    f_sum.flush()
        except KeyboardInterrupt:
            print("\nPerekaman dihentikan oleh pengguna.")


def generate_mock_arduino_dataset(
    out_summary_csv: Path,
    out_trace_csv: Path,
    trials: int = 10,
    seed: int = 2026,
) -> None:
    """
    Menghasilkan dataset contoh bergaya keluaran sensor Arduino (Photogate + HC-SR04)
    untuk memverifikasi alur pengolahan data, ketidakpastian, dan grafik.
    Data sintetis dibangkitkan dari Konfigurasi C dengan derau realistis sensor
    (jitter pelepasan ~1.5% dan derau posisi ultrasonik sigma = 3 mm).
    """
    rng = random.Random(seed)
    out_summary_csv.parent.mkdir(parents=True, exist_ok=True)
    out_trace_csv.parent.mkdir(parents=True, exist_ok=True)

    grid = build_factorial_grid()

    with out_summary_csv.open("w", newline="", encoding="utf-8") as f_sum, \
            out_trace_csv.open("w", newline="", encoding="utf-8") as f_tr:
        sum_writer = csv.writer(f_sum)
        tr_writer = csv.writer(f_tr)
        sum_writer.writerow(["combo", "d_a_mm", "dist_label", "trial", "t_exp_s", "h_m", "pulses"])
        tr_writer.writerow(["combo", "trial", "t_s", "y_m", "pulses"])

        for params in grid:
            sim_c = simulate_yoyo(params, config="C", dt=0.0005)
            combo = f"d{int(round(params.d_a * 1000))}_{params.dist_label}"

            for trial in range(1, trials + 1):
                # Simulasi variasi acak eksperimen (pelepasan awal + gesekan tali kecil)
                t_noisy = sim_c.t_total * (1.0 + rng.gauss(0.006, 0.012))
                t_noisy = max(0.1, round(t_noisy, 6))
                pulses = max(1, int(round(sim_c.theta[-1] / (2.0 * math.pi))))
                sum_writer.writerow([
                    combo,
                    round(params.d_a * 1000.0, 2),
                    params.dist_label,
                    trial,
                    t_noisy,
                    round(params.h, 4),
                    pulses,
                ])

                # Simpan trace sampel tiap 25 ms untuk trial 1 (acuan RMSE kurva y(t))
                if trial == 1:
                    t_next = 0.0
                    for idx, t_val in enumerate(sim_c.t):
                        if t_val >= t_next or idx == len(sim_c.t) - 1:
                            y_meas = max(0.0, min(params.h, sim_c.y[idx] + rng.gauss(0.0, 0.003)))
                            p_now = int(round(sim_c.theta[idx] / (2.0 * math.pi)))
                            tr_writer.writerow([combo, trial, round(t_val, 4), round(y_meas, 4), p_now])
                            t_next += 0.025


def main() -> None:
    parser = argparse.ArgumentParser(description="Logger data serial Arduino untuk eksperimen yoyo.")
    parser.add_argument("--port", default="COM3", help="Port serial Arduino (contoh: COM3 atau /dev/ttyUSB0)")
    parser.add_argument("--baud", type=int, default=115200, help="Baud rate serial (default: 115200)")
    parser.add_argument("--out", default="data/eksperimen_arduino.csv", help="File CSV ringkasan waktu jatuh")
    parser.add_argument("--trace-out", default="data/eksperimen_trace.csv", help="File CSV trace posisi y(t)")
    parser.add_argument("--mock", action="store_true", help="Hasilkan data contoh bergaya sensor Arduino tanpa hardware")
    args = parser.parse_args()

    root = CURRENT_DIR.parent
    out_sum = (root / args.out).resolve() if not Path(args.out).is_absolute() else Path(args.out)
    out_tr = (root / args.trace_out).resolve() if not Path(args.trace_out).is_absolute() else Path(args.trace_out)

    if args.mock:
        generate_mock_arduino_dataset(out_sum, out_tr)
        print(f"Dataset contoh Arduino berhasil dibuat:\n  - {out_sum}\n  - {out_tr}")
    else:
        record_from_serial(args.port, args.baud, out_sum, out_tr)


if __name__ == "__main__":
    main()
