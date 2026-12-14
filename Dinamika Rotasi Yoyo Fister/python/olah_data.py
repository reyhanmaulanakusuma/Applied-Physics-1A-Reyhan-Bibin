"""
olah_data.py
Mengolah data eksperimen CSV (keluaran Arduino) menggunakan Python:
- Agregasi pengulangan tiap kombinasi (4 diameter x 3 distribusi massa)
- Perhitungan ketidakpastian GUM (Tipe A, Tipe B, perambatan u(I_exp))
- Perbandingan Teori (Konfigurasi A), Simulasi B (r_eff variabel), Simulasi C (lengkap), dan Eksperimen
- Perhitungan galat relatif waktu (eps_t), galat momen inersia (eps_I), dan RMSE posisi y(t)
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from pathlib import Path
import sys
from typing import Dict, List, Tuple

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from physics_model import (
    compute_inertia,
    compute_rmse_y,
    compute_sensitivity,
    effective_radius,
    make_params_for_case,
    simulate_yoyo,
)
from uncertainty import (
    InstrumentSpecs,
    propagate_experimental_inertia_uncertainty,
    propagate_theoretical_inertia_uncertainty,
)


def load_experimental_csv(
    summary_csv: Path, trace_csv: Path | None = None
) -> Tuple[Dict[Tuple[float, str], List[float]], Dict[str, Tuple[List[float], List[float]]]]:
    """Membaca data ringkasan t_exp dan data trace posisi y(t) dari berkas CSV."""
    trials_by_case: Dict[Tuple[float, str], List[float]] = defaultdict(list)
    with summary_csv.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            d_mm = float(row["d_a_mm"])
            dist = row["dist_label"].strip()
            t_val = float(row["t_exp_s"])
            trials_by_case[(d_mm, dist)].append(t_val)

    traces_by_combo: Dict[str, Tuple[List[float], List[float]]] = {}
    if trace_csv is not None and trace_csv.exists():
        tmp_t: Dict[str, List[float]] = defaultdict(list)
        tmp_y: Dict[str, List[float]] = defaultdict(list)
        with trace_csv.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row["trial"]) == 1:
                    combo = row["combo"].strip()
                    tmp_t[combo].append(float(row["t_s"]))
                    tmp_y[combo].append(float(row["y_m"]))
        for combo in tmp_t:
            traces_by_combo[combo] = (tmp_t[combo], tmp_y[combo])

    return trials_by_case, traces_by_combo


def analyze_all_cases(
    summary_csv: Path,
    trace_csv: Path | None,
    out_csv: Path,
    out_md: Path,
    h: float = 1.00,
) -> List[Dict[str, float | str]]:
    """Menjalankan analisis penuh 12 kombinasi faktorial dan menyimpan laporan tabel."""
    trials_by_case, traces_by_combo = load_experimental_csv(summary_csv, trace_csv)
    specs = InstrumentSpecs()

    rows: List[Dict[str, float | str]] = []
    diameters_mm = [6.0, 8.0, 10.0, 12.0]
    dists = ["M1", "M2", "M3"]

    for d_mm in diameters_mm:
        for dist in dists:
            params = make_params_for_case(d_mm, dist, h=h)
            ib = compute_inertia(params)
            u_I_teori = propagate_theoretical_inertia_uncertainty(params, specs)

            sim_a = simulate_yoyo(params, config="A")
            sim_b = simulate_yoyo(params, config="B")
            sim_c = simulate_yoyo(params, config="C")

            combo = f"d{int(round(d_mm))}_{dist}"
            t_trials = trials_by_case.get((d_mm, dist), [sim_c.t_total])

            r_eff_eff = sum(sim_b.r_eff) / len(sim_b.r_eff)
            unc = propagate_experimental_inertia_uncertainty(
                m=params.m, r_eff=r_eff_eff, h=params.h, t_trials=t_trials, specs=specs, g=params.g
            )

            t_exp_mean = unc["t_mean"]
            I_exp = unc["I_exp"]

            eps_t_a = abs(sim_a.t_total - t_exp_mean) / t_exp_mean * 100.0
            eps_t_b = abs(sim_b.t_total - t_exp_mean) / t_exp_mean * 100.0
            eps_t_c = abs(sim_c.t_total - t_exp_mean) / t_exp_mean * 100.0
            eps_I = abs(I_exp - ib.I_total) / ib.I_total * 100.0

            t_tr, y_tr = traces_by_combo.get(combo, ([], []))
            rmse_a = compute_rmse_y(sim_a, t_tr, y_tr) if t_tr else 0.0
            rmse_c = compute_rmse_y(sim_c, t_tr, y_tr) if t_tr else 0.0

            sens = compute_sensitivity(params, config="C") if (d_mm == 8.0 and dist == "M2") else {
                "S_da": 0.0, "S_R": 0.0, "S_ds": 0.0
            }

            consistent_2sigma = abs(I_exp - ib.I_total) <= 2.0 * unc["u_I_exp"]

            rows.append({
                "combo": combo,
                "d_a_mm": d_mm,
                "dist_label": dist,
                "kappa": ib.kappa,
                "I_teori_kgm2": ib.I_total,
                "u_I_teori_kgm2": u_I_teori,
                "I_exp_kgm2": I_exp,
                "u_I_exp_kgm2": unc["u_I_exp"],
                "eps_I_pct": eps_I,
                "a_simC_ms2": sim_c.a_mean,
                "alpha_simC_rads2": sim_c.alpha_mean,
                "rot_frac_pct": sim_c.rot_energy_fraction * 100.0,
                "t_simA_s": sim_a.t_total,
                "t_simB_s": sim_b.t_total,
                "t_simC_s": sim_c.t_total,
                "t_exp_s": t_exp_mean,
                "t_exp_std_s": unc["t_std"],
                "u_t_exp_s": unc["u_t"],
                "eps_t_A_pct": eps_t_a,
                "eps_t_B_pct": eps_t_b,
                "eps_t_C_pct": eps_t_c,
                "rmse_A_m": rmse_a,
                "rmse_C_m": rmse_c,
                "max_energy_err_C": sim_c.max_energy_error_rel,
                "consistent_2sigma": "YA" if consistent_2sigma else "TIDAK",
                "S_da": sens["S_da"],
                "S_R": sens["S_R"],
                "S_ds": sens["S_ds"],
            })

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

    _write_markdown_summary(rows, out_md)
    return rows


def _write_markdown_summary(rows: List[Dict[str, float | str]], out_md: Path) -> None:
    out_md.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Ringkasan Hasil Simulasi, Pengolahan Data, dan Ketidakpastian",
        "",
        "> Catatan: Jika data masukan berasal dari mode `--mock`, kolom eksperimen merepresentasikan data uji terkalibrasi untuk verifikasi pipeline sebelum pengukuran laboratorium riil.",
        "",
        "| Kombinasi | $I_{\\text{teori}}$ ($10^{-4}\\,\\text{kg}\\cdot\\text{m}^2$) | $I_{\\text{exp}} \\pm u$ ($10^{-4}\\,\\text{kg}\\cdot\\text{m}^2$) | $\\alpha_C$ ($\\text{rad/s}^2$) | $t_A$ (s) | $t_B$ (s) | $t_C$ (s) | $t_{\\text{exp}} \\pm u$ (s) | $\\varepsilon_{t,C}$ (%) | RMSE $C$ (mm) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in rows:
        i_th = float(r["I_teori_kgm2"]) * 1e4
        i_ex = float(r["I_exp_kgm2"]) * 1e4
        u_i = float(r["u_I_exp_kgm2"]) * 1e4
        lines.append(
            f"| `{r['combo']}` | {i_th:.3f} | {i_ex:.3f} ± {u_i:.3f} | "
            f"{float(r['alpha_simC_rads2']):.2f} | {float(r['t_simA_s']):.4f} | "
            f"{float(r['t_simB_s']):.4f} | {float(r['t_simC_s']):.4f} | "
            f"{float(r['t_exp_s']):.4f} ± {float(r['u_t_exp_s']):.4f} | "
            f"{float(r['eps_t_C_pct']):.2f}% | {float(r['rmse_C_m']) * 1000:.2f} |"
        )

    # Tambahkan analisis sensitivitas pada titik tengah d8_M2
    mid = [r for r in rows if r["combo"] == "d8_M2"]
    if mid:
        m0 = mid[0]
        lines.extend([
            "",
            "## Sensitivitas Parameter pada Titik Acuan `d8_M2`",
            f"- Sensitivitas waktu terhadap diameter poros ($S_{{d_a}}$): **{float(m0['S_da']):.3f}**",
            f"- Sensitivitas waktu terhadap jari-jari cakram / sebaran massa ($S_R$): **{float(m0['S_R']):.3f}**",
            f"- Sensitivitas waktu terhadap diameter tali ($S_{{d_s}}$): **{float(m0['S_ds']):.3f}**",
            "",
            "Nilai $|S_R|$ vs $|S_{d_a}|$ menunjukkan seberapa besar perubahan relatif masing-masing parameter mengubah waktu jatuh $t$.",
        ])

    out_md.write_text("\n".join(lines), encoding="utf-8")


def convert_video_frames_to_csv(video_frames_csv: Path, out_summary_csv: Path) -> Path:
    """
    Mengonversi pembacaan frame video (n_start, n_stop, fv_fps) menjadi
    berkas ringkasan t_exp_s = (n_stop - n_start) / fv (Persamaan 29 paper).
    Kolom masukan: combo,d_a_mm,dist_label,trial,n_start,n_stop,fv_fps,h_m
    """
    out_summary_csv.parent.mkdir(parents=True, exist_ok=True)
    with video_frames_csv.open("r", encoding="utf-8") as fin, \
            out_summary_csv.open("w", newline="", encoding="utf-8") as fout:
        reader = csv.DictReader(fin)
        writer = csv.writer(fout)
        writer.writerow(["combo", "d_a_mm", "dist_label", "trial", "t_exp_s", "h_m", "pulses"])
        for row in reader:
            n_start = float(row["n_start"])
            n_stop = float(row["n_stop"])
            fv = float(row["fv_fps"])
            t_exp = (n_stop - n_start) / fv
            writer.writerow([
                row["combo"].strip(),
                float(row["d_a_mm"]),
                row["dist_label"].strip(),
                int(row["trial"]),
                round(t_exp, 6),
                float(row["h_m"]),
                0,
            ])
    return out_summary_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Pengolah data eksperimen (video/Arduino) & pembanding simulasi.")
    parser.add_argument("--exp", default="data/eksperimen_arduino.csv", help="Path CSV ringkasan eksperimen")
    parser.add_argument("--video-frames", default=None, help="Opsional: CSV frame video (n_start, n_stop, fv_fps)")
    parser.add_argument("--trace", default="data/eksperimen_trace.csv", help="Path CSV trace posisi y(t)")
    parser.add_argument("--out-csv", default="output/ringkasan_hasil.csv", help="Path output tabel CSV")
    parser.add_argument("--out-md", default="output/ringkasan_laporan.md", help="Path output ringkasan Markdown")
    args = parser.parse_args()

    root = CURRENT_DIR.parent
    exp_p = (root / args.exp).resolve() if not Path(args.exp).is_absolute() else Path(args.exp)
    if args.video_frames:
        vf_p = (root / args.video_frames).resolve() if not Path(args.video_frames).is_absolute() else Path(args.video_frames)
        exp_p = convert_video_frames_to_csv(vf_p, root / "data" / "eksperimen_video_converted.csv")
    tr_p = (root / args.trace).resolve() if not Path(args.trace).is_absolute() else Path(args.trace)
    out_csv = (root / args.out_csv).resolve() if not Path(args.out_csv).is_absolute() else Path(args.out_csv)
    out_md = (root / args.out_md).resolve() if not Path(args.out_md).is_absolute() else Path(args.out_md)

    rows = analyze_all_cases(exp_p, tr_p, out_csv, out_md)
    print(f"Berhasil mengolah {len(rows)} kombinasi ke:\n  - {out_csv}\n  - {out_md}")


if __name__ == "__main__":
    main()
