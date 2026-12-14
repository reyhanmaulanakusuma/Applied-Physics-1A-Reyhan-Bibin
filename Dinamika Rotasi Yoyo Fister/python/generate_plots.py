"""
generate_plots.py
Menghasilkan grafik vektor SVG (murni Python tanpa dependensi eksternal)
serta dashboard HTML interaktif di folder output/.
Jika matplotlib tersedia, turut mengekspor grafik PNG beresolusi tinggi.
"""

from __future__ import annotations

import csv
import html
from pathlib import Path
import sys
from typing import Dict, List, Tuple

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from physics_model import make_params_for_case, simulate_yoyo


COLORS = {
    "M1": "#1d4ed8",  # Biru
    "M2": "#059669",  # Hijau
    "M3": "#dc2626",  # Merah
    "A": "#64748b",   # Abu-abu (Ideal)
    "B": "#d97706",   # Oranye (r_eff variabel)
    "C": "#1d4ed8",   # Biru (Model lengkap)
    "EXP": "#111827", # Hitam (Eksperimen)
}


def _svg_line_chart(
    title: str,
    x_label: str,
    y_label: str,
    series: List[Dict[str, object]],
    width: int = 720,
    height: int = 440,
) -> str:
    """Merender grafik garis + titik (+ error bar opsional) menjadi string SVG."""
    ml, mr, mt, mb = 78, 30, 52, 62
    pw = width - ml - mr
    ph = height - mt - mb

    all_x = [x for s in series for x in s["x"]]  # type: ignore[index]
    all_y = []
    for s in series:
        ys = s["y"]  # type: ignore[index]
        errs = s.get("yerr")
        if errs:
            for yv, ev in zip(ys, errs):  # type: ignore[arg-type]
                all_y.extend([yv - ev, yv + ev])
        else:
            all_y.extend(ys)  # type: ignore[arg-type]

    x_min, x_max = min(all_x), max(all_x)
    y_min, y_max = min(all_y), max(all_y)
    if x_max == x_min:
        x_max += 1.0
    if y_max == y_min:
        y_max += 1.0

    # Beri margin 8% pada sumbu Y dan 5% pada sumbu X
    dx = (x_max - x_min) * 0.06
    dy = (y_max - y_min) * 0.10
    x_min -= dx
    x_max += dx
    y_min = max(0.0, y_min - dy) if min(all_y) >= 0 else y_min - dy
    y_max += dy

    def sx(x: float) -> float:
        return ml + (x - x_min) / (x_max - x_min) * pw

    def sy(y: float) -> float:
        return mt + ph - (y - y_min) / (y_max - y_min) * ph

    elems: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" style="background:#ffffff;font-family:Segoe UI,Arial,sans-serif;">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff" stroke="#e2e8f0"/>',
        f'<text x="{width/2:.1f}" y="28" text-anchor="middle" font-size="15" font-weight="700" fill="#0f172a">{html.escape(title)}</text>',
    ]

    # Grid dan tick
    for i in range(6):
        frac = i / 5.0
        yv = y_min + frac * (y_max - y_min)
        yp = sy(yv)
        elems.append(f'<line x1="{ml}" y1="{yp:.1f}" x2="{ml+pw}" y2="{yp:.1f}" stroke="#e2e8f0" stroke-dasharray="3,3"/>')
        elems.append(f'<text x="{ml-8}" y="{yp+4:.1f}" text-anchor="end" font-size="11" fill="#475569">{yv:.3g}</text>')

        xv = x_min + frac * (x_max - x_min)
        xp = sx(xv)
        elems.append(f'<line x1="{xp:.1f}" y1="{mt}" x2="{xp:.1f}" y2="{mt+ph}" stroke="#e2e8f0" stroke-dasharray="3,3"/>')
        elems.append(f'<text x="{xp:.1f}" y="{mt+ph+18}" text-anchor="middle" font-size="11" fill="#475569">{xv:.3g}</text>')

    # Sumbu utama
    elems.append(f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#334155" stroke-width="1.3"/>')
    elems.append(f'<text x="{ml + pw/2:.1f}" y="{height - 14}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1e293b">{html.escape(x_label)}</text>')
    elems.append(
        f'<text x="20" y="{mt + ph/2:.1f}" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1e293b" '
        f'transform="rotate(-90 20 {mt + ph/2:.1f})">{html.escape(y_label)}</text>'
    )

    # Kurva & titik
    for s in series:
        xs: List[float] = s["x"]  # type: ignore[assignment]
        ys: List[float] = s["y"]  # type: ignore[assignment]
        color: str = s["color"]  # type: ignore[assignment]
        dashed: bool = bool(s.get("dashed", False))
        markers: bool = bool(s.get("markers", True))
        yerr = s.get("yerr")

        pts = " ".join(f"{sx(xv):.2f},{sy(yv):.2f}" for xv, yv in zip(xs, ys))
        dash_attr = ' stroke-dasharray="6,4"' if dashed else ""
        if not s.get("points_only", False):
            elems.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.2"{dash_attr} points="{pts}"/>')

        if yerr:
            for xv, yv, ev in zip(xs, ys, yerr):  # type: ignore[arg-type]
                px, py1, py2 = sx(xv), sy(yv - ev), sy(yv + ev)
                elems.append(f'<line x1="{px:.2f}" y1="{py1:.2f}" x2="{px:.2f}" y2="{py2:.2f}" stroke="{color}" stroke-width="1.4"/>')
                elems.append(f'<line x1="{px-4:.2f}" y1="{py1:.2f}" x2="{px+4:.2f}" y2="{py1:.2f}" stroke="{color}" stroke-width="1.4"/>')
                elems.append(f'<line x1="{px-4:.2f}" y1="{py2:.2f}" x2="{px+4:.2f}" y2="{py2:.2f}" stroke="{color}" stroke-width="1.4"/>')

        if markers:
            for xv, yv in zip(xs, ys):
                elems.append(f'<circle cx="{sx(xv):.2f}" cy="{sy(yv):.2f}" r="3.8" fill="{color}" stroke="#ffffff" stroke-width="1.0"/>')

    # Legenda di kanan atas plot
    lx, ly = ml + pw - 210, mt + 12
    leg_h = 14 + 20 * len(series)
    elems.append(f'<rect x="{lx}" y="{ly}" width="198" height="{leg_h}" rx="4" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>')
    for idx, s in enumerate(series):
        cy = ly + 17 + idx * 20
        color = s["color"]  # type: ignore[assignment]
        dash_attr = ' stroke-dasharray="5,3"' if s.get("dashed", False) else ""
        elems.append(f'<line x1="{lx+10}" y1="{cy}" x2="{lx+34}" y2="{cy}" stroke="{color}" stroke-width="2.3"{dash_attr}/>')
        elems.append(f'<text x="{lx+42}" y="{cy+4}" font-size="11.5" fill="#0f172a">{html.escape(str(s["name"]))}</text>')

    elems.append("</svg>")
    return "\n".join(elems)


def build_all_plots(summary_csv: Path, trace_csv: Path, out_dir: Path) -> List[Path]:
    """Membuat seluruh grafik SVG + dashboard HTML dari hasil ringkasan & trace."""
    out_dir.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, str]] = []
    with summary_csv.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # 1. Momen Inersia vs Diameter Poros (M1, M2, M3)
    s_inertia = []
    s_alpha = []
    for dist, name in [("M1", "M1 (Rr = 0,4R - dekat poros)"), ("M2", "M2 (mr = 0 - cakram merata)"), ("M3", "M3 (Rr = 0,9R - tepi luar)")]:
        sub = sorted([r for r in rows if r["dist_label"] == dist], key=lambda x: float(x["d_a_mm"]))
        xs = [float(r["d_a_mm"]) for r in sub]
        s_inertia.append({
            "name": name,
            "x": xs,
            "y": [float(r["I_teori_kgm2"]) * 1e4 for r in sub],
            "color": COLORS[dist],
        })
        s_alpha.append({
            "name": name,
            "x": xs,
            "y": [float(r["alpha_simC_rads2"]) for r in sub],
            "color": COLORS[dist],
        })

    svg_i = _svg_line_chart(
        "Pengaruh Diameter Poros & Distribusi Massa terhadap Momen Inersia",
        "Diameter Poros d_a (mm)",
        "Momen Inersia I (x 10^-4 kg.m^2)",
        s_inertia,
    )
    svg_a = _svg_line_chart(
        "Percepatan Angular Rata-Rata terhadap Diameter Poros (Model C)",
        "Diameter Poros d_a (mm)",
        "Percepatan Angular alpha (rad/s^2)",
        s_alpha,
    )

    # 2. Perbandingan Waktu Gerak (Teori A, Sim B, Sim C, Eksperimen + Error Bar) pada M2
    sub_m2 = sorted([r for r in rows if r["dist_label"] == "M2"], key=lambda x: float(x["d_a_mm"]))
    xs_m2 = [float(r["d_a_mm"]) for r in sub_m2]
    svg_t = _svg_line_chart(
        "Perbandingan Waktu Gerak Teori, Simulasi (B & C), dan Eksperimen (M2)",
        "Diameter Poros d_a (mm)",
        "Waktu Gerak t (s)",
        [
            {"name": "Model A (Ideal)", "x": xs_m2, "y": [float(r["t_simA_s"]) for r in sub_m2], "color": COLORS["A"], "dashed": True},
            {"name": "Model B (r_eff var.)", "x": xs_m2, "y": [float(r["t_simB_s"]) for r in sub_m2], "color": COLORS["B"], "dashed": True},
            {"name": "Model C (Lengkap)", "x": xs_m2, "y": [float(r["t_simC_s"]) for r in sub_m2], "color": COLORS["C"]},
            {
                "name": "Eksperimen Arduino",
                "x": xs_m2,
                "y": [float(r["t_exp_s"]) for r in sub_m2],
                "yerr": [float(r["u_t_exp_s"]) for r in sub_m2],
                "color": COLORS["EXP"],
                "points_only": True,
            },
        ],
    )

    # 3. Kurva posisi y(t) untuk d8_M2: Model A vs Model C vs Sensor Arduino
    p_d8 = make_params_for_case(8.0, "M2", h=1.00)
    sim_a_d8 = simulate_yoyo(p_d8, config="A", dt=0.005)
    sim_c_d8 = simulate_yoyo(p_d8, config="C", dt=0.005)
    exp_t, exp_y = [], []
    if trace_csv.exists():
        with trace_csv.open("r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["combo"] == "d8_M2" and int(r["trial"]) == 1:
                    exp_t.append(float(r["t_s"]))
                    exp_y.append(float(r["y_m"]))

    series_y: List[Dict[str, object]] = [
        {"name": "Simulasi Ideal (A)", "x": sim_a_d8.t[::4], "y": sim_a_d8.y[::4], "color": COLORS["A"], "dashed": True, "markers": False},
        {"name": "Simulasi Lengkap (C)", "x": sim_c_d8.t[::4], "y": sim_c_d8.y[::4], "color": COLORS["C"], "markers": False},
    ]
    if exp_t:
        series_y.append({"name": "Sensor Arduino (HC-SR04)", "x": exp_t, "y": exp_y, "color": COLORS["EXP"], "points_only": True})

    svg_y = _svg_line_chart(
        "Profil Posisi Vertikal y(t) pada Kasus Acuan d8_M2 (h = 1,0 m)",
        "Waktu t (s)",
        "Posisi Jatuh y (m)",
        series_y,
    )

    files_written: List[Path] = []
    for fname, content in [
        ("grafik_1_momen_inersia.svg", svg_i),
        ("grafik_2_percepatan_angular.svg", svg_a),
        ("grafik_3_waktu_gerak_perbandingan.svg", svg_t),
        ("grafik_4_profil_posisi_d8_M2.svg", svg_y),
    ]:
        p = out_dir / fname
        p.write_text(content, encoding="utf-8")
        files_written.append(p)

    # Buat dashboard HTML gabungan agar mudah dilihat sekaligus
    dash = out_dir / "dashboard_grafik.html"
    dash.write_text(
        f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8"/>
  <title>Dashboard Grafik Dinamika Rotasi Yoyo</title>
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 24px; background: #f8fafc; color: #0f172a; }}
    h1 {{ margin-bottom: 6px; }}
    p.sub {{ color: #475569; margin-top: 0; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(660px, 1fr)); gap: 20px; }}
    .card {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }}
    .card img {{ width: 100%; height: auto; display: block; }}
  </style>
</head>
<body>
  <h1>Visualisasi Proyek Dinamika Rotasi: Yoyo (Arduino + Simulasi Python)</h1>
  <p class="sub">Reyhan Maulana Kusuma (2042261033) &amp; Bintang Annisa Wijaya Sitompul (2042261050) — Teknik Instrumentasi ITS</p>
  <div class="grid">
    <div class="card">{svg_i}</div>
    <div class="card">{svg_a}</div>
    <div class="card">{svg_t}</div>
    <div class="card">{svg_y}</div>
  </div>
</body>
</html>
""",
        encoding="utf-8",
    )
    files_written.append(dash)
    return files_written
