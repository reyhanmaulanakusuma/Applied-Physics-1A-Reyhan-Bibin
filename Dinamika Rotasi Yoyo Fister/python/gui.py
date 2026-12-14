"""
gui.py
Antarmuka grafis Tkinter untuk simulasi interaktif dinamika rotasi yoyo.
Mendukung variasi parameter geometris, pemilihan distribusi massa (M1, M2, M3),
perbandingan Konfigurasi A/B/C pada Canvas bawaan, dan ekspor hasil ke CSV.
"""

from __future__ import annotations

import csv
from dataclasses import replace
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from physics_model import SimulationResult, YoyoParams, simulate_yoyo


class YoyoSimulatorGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Simulasi Dinamika Rotasi Yoyo — Python Tkinter")
        self.geometry("1080x680")
        self.minsize(920, 580)

        self.results: Dict[str, SimulationResult] = {}
        self.vars: Dict[str, tk.StringVar] = {}

        self._build_ui()
        self.run_simulation()

    def _build_ui(self) -> None:
        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # Panel kiri: parameter
        left = ttk.LabelFrame(main, text="Parameter Yoyo & Lingkungan", padding=10)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        fields = [
            ("Massa total m (kg)", "m", "0.120"),
            ("Jari-jari cakram R (mm)", "R_mm", "45.0"),
            ("Diameter poros d_a (mm)", "da_mm", "8.0"),
            ("Panjang poros L_a (mm)", "La_mm", "15.0"),
            ("Diameter tali d_s (mm)", "ds_mm", "0.7"),
            ("Panjang tali L_s (m)", "Ls", "1.05"),
            ("Tinggi jatuh h (m)", "h", "1.00"),
            ("Massa cincin m_r (kg)", "mr", "0.000"),
            ("Jari-jari cincin R_r (mm)", "Rr_mm", "0.0"),
            ("Koef. gesek viskos b", "b", "1.8e-6"),
            ("Koef. hambat udara C_d", "Cd", "1.15"),
        ]

        for row_idx, (label, key, default) in enumerate(fields):
            ttk.Label(left, text=label).grid(row=row_idx, column=0, sticky=tk.W, pady=3)
            var = tk.StringVar(value=default)
            self.vars[key] = var
            ttk.Entry(left, textvariable=var, width=14).grid(row=row_idx, column=1, sticky=tk.E, padx=(8, 0), pady=3)

        row_idx = len(fields)
        ttk.Label(left, text="Preset Distribusi Massa").grid(row=row_idx, column=0, sticky=tk.W, pady=(8, 3))
        self.preset_var = tk.StringVar(value="M2")
        preset_box = ttk.Combobox(left, textvariable=self.preset_var, values=["M1", "M2", "M3"], state="readonly", width=12)
        preset_box.grid(row=row_idx, column=1, sticky=tk.E, pady=(8, 3))
        preset_box.bind("<<ComboboxSelected>>", self._apply_mass_preset)

        row_idx += 1
        ttk.Label(left, text="Variabel Grafik").grid(row=row_idx, column=0, sticky=tk.W, pady=3)
        self.plot_var = tk.StringVar(value="y(t) [m]")
        plot_box = ttk.Combobox(
            left,
            textvariable=self.plot_var,
            values=["y(t) [m]", "v(t) [m/s]", "omega(t) [rad/s]", "r_eff(t) [mm]"],
            state="readonly",
            width=12,
        )
        plot_box.grid(row=row_idx, column=1, sticky=tk.E, pady=3)
        plot_box.bind("<<ComboboxSelected>>", lambda _e: self._redraw_canvas())

        btn_frame = ttk.Frame(left)
        btn_frame.grid(row=row_idx + 1, column=0, columnspan=2, pady=(14, 6), sticky=tk.EW)
        ttk.Button(btn_frame, text="Jalankan Simulasi", command=self.run_simulation).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Ekspor CSV (Model C)", command=self.export_csv).pack(fill=tk.X, pady=2)

        # Panel kanan: hasil numerik & grafik Canvas
        right = ttk.Frame(main)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(right, bg="#ffffff", highlightthickness=1, highlightbackground="#cbd5e1")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._redraw_canvas())

        self.summary_text = tk.Text(right, height=8, font=("Consolas", 10), bg="#f8fafc", relief=tk.SOLID, borderwidth=1)
        self.summary_text.pack(fill=tk.X, pady=(8, 0))

    def _apply_mass_preset(self, _event: object = None) -> None:
        R_mm = float(self.vars["R_mm"].get())
        preset = self.preset_var.get()
        if preset == "M1":
            self.vars["mr"].set("0.040")
            self.vars["Rr_mm"].set(f"{0.4 * R_mm:.2f}")
        elif preset == "M2":
            self.vars["mr"].set("0.000")
            self.vars["Rr_mm"].set("0.0")
        elif preset == "M3":
            self.vars["mr"].set("0.040")
            self.vars["Rr_mm"].set(f"{0.9 * R_mm:.2f}")

    def _read_params(self) -> YoyoParams:
        return YoyoParams(
            m=float(self.vars["m"].get()),
            R=float(self.vars["R_mm"].get()) / 1000.0,
            d_a=float(self.vars["da_mm"].get()) / 1000.0,
            L_a=float(self.vars["La_mm"].get()) / 1000.0,
            d_s=float(self.vars["ds_mm"].get()) / 1000.0,
            L_s=float(self.vars["Ls"].get()),
            h=float(self.vars["h"].get()),
            dist_label=self.preset_var.get(),
            m_r=float(self.vars["mr"].get()),
            R_r=float(self.vars["Rr_mm"].get()) / 1000.0,
            b=float(self.vars["b"].get()),
            C_d=float(self.vars["Cd"].get()),
        )

    def run_simulation(self) -> None:
        try:
            params = self._read_params()
            self.results = {
                "A": simulate_yoyo(params, config="A"),
                "B": simulate_yoyo(params, config="B"),
                "C": simulate_yoyo(params, config="C"),
            }
        except Exception as exc:
            messagebox.showerror("Galat Parameter", str(exc))
            return

        self._update_summary()
        self._redraw_canvas()

    def _update_summary(self) -> None:
        self.summary_text.delete("1.0", tk.END)
        res_a, res_b, res_c = self.results["A"], self.results["B"], self.results["C"]
        ib = res_c.inertia
        lines = [
            f"Momen Inersia Komposit: I = {ib.I_total * 1e4:.4f} x 10^-4 kg.m^2  |  kappa = {ib.kappa:.4f}  |  m_f = {ib.m_f*1000:.2f} g/cakram",
            f"Konfigurasi A (Ideal)     : t = {res_a.t_total:.4f} s | a = {res_a.a_mean:.4f} m/s^2 | alpha = {res_a.alpha_mean:.2f} rad/s^2 | E_rot = {res_a.rot_energy_fraction*100:.2f}% | eps_E = {res_a.max_energy_error_rel:.2e}",
            f"Konfigurasi B (r_eff var) : t = {res_b.t_total:.4f} s | a = {res_b.a_mean:.4f} m/s^2 | alpha = {res_b.alpha_mean:.2f} rad/s^2 | E_rot = {res_b.rot_energy_fraction*100:.2f}% | eps_E = {res_b.max_energy_error_rel:.2e}",
            f"Konfigurasi C (Lengkap)   : t = {res_c.t_total:.4f} s | a = {res_c.a_mean:.4f} m/s^2 | alpha = {res_c.alpha_mean:.2f} rad/s^2 | E_rot = {res_c.rot_energy_fraction*100:.2f}% | eps_E = {res_c.max_energy_error_rel:.2e}",
        ]
        self.summary_text.insert(tk.END, "\n".join(lines))

    def _redraw_canvas(self) -> None:
        if not self.results:
            return
        self.canvas.delete("all")
        w = max(300, self.canvas.winfo_width())
        h = max(220, self.canvas.winfo_height())
        ml, mr, mt, mb = 64, 24, 34, 42
        pw, ph = w - ml - mr, h - mt - mb

        choice = self.plot_var.get()

        def get_y(res: SimulationResult) -> List[float]:
            if choice.startswith("y("):
                return res.y
            if choice.startswith("v("):
                return res.v
            if choice.startswith("omega("):
                return res.omega
            return [r * 1000.0 for r in res.r_eff]

        all_t = [t for r in self.results.values() for t in r.t]
        all_y = [yv for r in self.results.values() for yv in get_y(r)]
        t_min, t_max = min(all_t), max(all_t)
        y_min, y_max = min(all_y), max(all_y)
        if y_max == y_min:
            y_max += 1.0
        dy = (y_max - y_min) * 0.08
        y_min = max(0.0, y_min - dy) if y_min >= 0 else y_min - dy
        y_max += dy

        def sx(t: float) -> float:
            return ml + (t - t_min) / max(1e-9, t_max - t_min) * pw

        def sy(yv: float) -> float:
            return mt + ph - (yv - y_min) / max(1e-9, y_max - y_min) * ph

        self.canvas.create_text(w / 2, 16, text=f"Kurva {choice} — Perbandingan Model A, B, dan C", font=("Segoe UI", 11, "bold"), fill="#0f172a")
        self.canvas.create_rectangle(ml, mt, ml + pw, mt + ph, outline="#334155")

        for i in range(6):
            frac = i / 5.0
            yv = y_min + frac * (y_max - y_min)
            yp = sy(yv)
            self.canvas.create_line(ml, yp, ml + pw, yp, fill="#e2e8f0", dash=(3, 3))
            self.canvas.create_text(ml - 8, yp, text=f"{yv:.3g}", anchor=tk.E, font=("Segoe UI", 9), fill="#475569")

            tv = t_min + frac * (t_max - t_min)
            xp = sx(tv)
            self.canvas.create_line(xp, mt, xp, mt + ph, fill="#e2e8f0", dash=(3, 3))
            self.canvas.create_text(xp, mt + ph + 14, text=f"{tv:.2f}s", font=("Segoe UI", 9), fill="#475569")

        colors = {"A": "#64748b", "B": "#d97706", "C": "#1d4ed8"}
        for cfg in ("A", "B", "C"):
            res = self.results[cfg]
            ys = get_y(res)
            step = max(1, len(res.t) // 250)
            coords: List[float] = []
            for t_v, y_v in zip(res.t[::step], ys[::step]):
                coords.extend([sx(t_v), sy(y_v)])
            coords.extend([sx(res.t[-1]), sy(ys[-1])])
            self.canvas.create_line(*coords, fill=colors[cfg], width=2.2)

        # Legenda ringkas
        lx, ly = ml + 12, mt + 10
        for idx, (cfg, lbl) in enumerate([("A", "Model A (Ideal)"), ("B", "Model B (r_eff var)"), ("C", "Model C (Gesekan+Udara)")]):
            cy = ly + idx * 18
            self.canvas.create_line(lx, cy, lx + 20, cy, fill=colors[cfg], width=2.5)
            self.canvas.create_text(lx + 26, cy, text=lbl, anchor=tk.W, font=("Segoe UI", 9), fill="#0f172a")

    def export_csv(self) -> None:
        if "C" not in self.results:
            return
        path_str = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="simulasi_yoyo_model_C.csv",
        )
        if not path_str:
            return
        res = self.results["C"]
        with open(path_str, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["t_s", "y_m", "v_ms", "a_ms2", "theta_rad", "omega_rads", "alpha_rads2", "r_eff_m", "T_N", "energy_err_rel"])
            for row in zip(res.t, res.y, res.v, res.a, res.theta, res.omega, res.alpha, res.r_eff, res.tension, res.energy_error_rel):
                writer.writerow(row)
        messagebox.showinfo("Sukses", f"Data simulasi disimpan ke:\n{path_str}")


if __name__ == "__main__":
    app = YoyoSimulatorGUI()
    app.mainloop()
