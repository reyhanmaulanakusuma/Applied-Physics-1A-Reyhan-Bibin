"""
run_all.py
Skrip eksekusi utama:
1. Membuat data uji bergaya sensor Arduino (jika data/eksperimen_arduino.csv belum ada)
2. Menjalankan simulasi 12 kombinasi (Konfigurasi A, B, C) & pengolahan data Python
3. Menghitung ketidakpastian GUM dan perbandingan Teori-Simulasi-Eksperimen
4. Menghasilkan grafik SVG dan dashboard HTML di output/
"""

from __future__ import annotations

from pathlib import Path
import sys

CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from arduino_logger import generate_mock_arduino_dataset
from generate_plots import build_all_plots
from olah_data import analyze_all_cases


def main() -> None:
    data_dir = ROOT_DIR / "data"
    out_dir = ROOT_DIR / "output"

    sample_summary = data_dir / "sample_eksperimen_arduino.csv"
    sample_trace = data_dir / "sample_eksperimen_trace.csv"
    real_summary = data_dir / "eksperimen_arduino.csv"
    real_trace = data_dir / "eksperimen_trace.csv"

    # Selalu bangkitkan dataset sampel terbaru untuk referensi pipeline
    generate_mock_arduino_dataset(sample_summary, sample_trace, trials=10, seed=2026)

    # Gunakan data riil jika pengguna sudah merekamnya dari Arduino, selain itu pakai sampel
    active_summary = real_summary if real_summary.exists() else sample_summary
    active_trace = real_trace if real_trace.exists() else sample_trace

    out_csv = out_dir / "ringkasan_hasil.csv"
    out_md = out_dir / "ringkasan_laporan.md"

    rows = analyze_all_cases(active_summary, active_trace, out_csv, out_md, h=1.00)
    plot_files = build_all_plots(out_csv, active_trace, out_dir)

    print("=== PIPELINE DINAMIKA ROTASI YOYO SELESAI ===")
    print(f"Sumber data eksperimen : {active_summary.name}")
    print(f"Jumlah kombinasi       : {len(rows)} (4 diameter x 3 distribusi massa)")
    max_e_err = max(float(r["max_energy_err_C"]) for r in rows)
    mean_eps_a = sum(float(r["eps_t_A_pct"]) for r in rows) / len(rows)
    mean_eps_b = sum(float(r["eps_t_B_pct"]) for r in rows) / len(rows)
    mean_eps_c = sum(float(r["eps_t_C_pct"]) for r in rows) / len(rows)
    print(f"Maks. galat energi (C) : {max_e_err:.3e}")
    print(f"Rata-rata |eps_t| A/B/C: {mean_eps_a:.2f}% / {mean_eps_b:.2f}% / {mean_eps_c:.2f}%")
    print("Berkas luaran:")
    print(f"  - {out_csv}")
    print(f"  - {out_md}")
    for pf in plot_files:
        print(f"  - {pf}")


if __name__ == "__main__":
    main()
