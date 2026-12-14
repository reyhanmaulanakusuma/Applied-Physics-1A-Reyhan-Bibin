"""
uncertainty.py
Perhitungan ketidakpastian pengukuran sesuai pedoman GUM (JCGM 100:2008):
- Ketidakpastian Tipe A (sebaran pengulangan)
- Ketidakpastian Tipe B (resolusi alat ukur: neraca, jangka sorong, mikrometer, mistar, timer Arduino)
- Perambatan ketidakpastian numerik (turunan parsial beda hingga pusat) untuk I_exp dan I_teori
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
from typing import Dict, List

from physics_model import YoyoParams, compute_inertia, experimental_inertia


@dataclass
class InstrumentSpecs:
    """Resolusi/ketelitian alat ukur untuk ketidakpastian Tipe B."""

    res_mass_kg: float = 0.00001       # Neraca digital 0.01 g = 1e-5 kg (Tipe B = res/sqrt(12))
    res_caliper_m: float = 0.00002     # Jangka sorong 0.02 mm = 2e-5 m
    res_micrometer_m: float = 0.00001  # Mikrometer sekrup 0.01 mm = 1e-5 m
    res_ruler_m: float = 0.001         # Mistar tinggi jatuh 1 mm = 1e-3 m
    res_timer_s: float = 0.000004      # Interupsi micros() Arduino 4 us = 4e-6 s


def type_a_uncertainty(values: List[float]) -> Dict[str, float]:
    """Menghitung rata-rata, simpangan baku sampel, dan ketidakpastian Tipe A = s / sqrt(n)."""
    n = len(values)
    if n == 0:
        return {"mean": 0.0, "std": 0.0, "u_A": 0.0, "n": 0}
    mean_v = sum(values) / n
    if n == 1:
        return {"mean": mean_v, "std": 0.0, "u_A": 0.0, "n": 1}
    var = sum((x - mean_v) ** 2 for x in values) / (n - 1)
    std = math.sqrt(var)
    return {"mean": mean_v, "std": std, "u_A": std / math.sqrt(n), "n": n}


def type_b_digital(resolution: float) -> float:
    """Ketidakpastian baku Tipe B distribusi persegi untuk instrumen digital: res / sqrt(12)."""
    return resolution / math.sqrt(12.0)


def type_b_scale(smallest_division: float) -> float:
    """Ketidakpastian baku Tipe B skala non-digital (setengah nst / sqrt(3))."""
    return (0.5 * smallest_division) / math.sqrt(3.0)


def propagate_experimental_inertia_uncertainty(
    m: float,
    r_eff: float,
    h: float,
    t_trials: List[float],
    specs: InstrumentSpecs | None = None,
    g: float = 9.80665,
) -> Dict[str, float]:
    """
    Merambatkan ketidakpastian u(m), u(r_eff), u(h), dan u(t_exp) ke I_exp
    menggunakan turunan parsial numerik beda hingga pusat (Persamaan 20 laporan).
    """
    if specs is None:
        specs = InstrumentSpecs()

    stat_t = type_a_uncertainty(t_trials)
    t_mean = stat_t["mean"]
    u_t = math.hypot(stat_t["u_A"], type_b_digital(specs.res_timer_s))

    u_m = type_b_digital(specs.res_mass_kg)
    u_da = type_b_scale(specs.res_caliper_m)
    u_ds = type_b_scale(specs.res_micrometer_m)
    # r_eff = d_a/2 + d_s/2 -> u(r_eff) = sqrt((u_da/2)^2 + (u_ds/2)^2)
    u_reff = math.hypot(0.5 * u_da, 0.5 * u_ds)
    u_h = type_b_scale(specs.res_ruler_m)

    I_exp = experimental_inertia(m=m, r_eff=r_eff, h=h, t_exp=t_mean, g=g)

    def eval_i(mv: float, rv: float, hv: float, tv: float) -> float:
        return experimental_inertia(m=mv, r_eff=rv, h=hv, t_exp=tv, g=g)

    eps_m = max(1e-7, 1e-5 * m)
    eps_r = max(1e-8, 1e-5 * r_eff)
    eps_h = max(1e-6, 1e-5 * h)
    eps_t = max(1e-6, 1e-5 * t_mean)

    dI_dm = (eval_i(m + eps_m, r_eff, h, t_mean) - eval_i(m - eps_m, r_eff, h, t_mean)) / (2.0 * eps_m)
    dI_dr = (eval_i(m, r_eff + eps_r, h, t_mean) - eval_i(m, r_eff - eps_r, h, t_mean)) / (2.0 * eps_r)
    dI_dh = (eval_i(m, r_eff, h + eps_h, t_mean) - eval_i(m, r_eff, h - eps_h, t_mean)) / (2.0 * eps_h)
    dI_dt = (eval_i(m, r_eff, h, t_mean + eps_t) - eval_i(m, r_eff, h, t_mean - eps_t)) / (2.0 * eps_t)

    c_m = (dI_dm * u_m) ** 2
    c_r = (dI_dr * u_reff) ** 2
    c_h = (dI_dh * u_h) ** 2
    c_t = (dI_dt * u_t) ** 2

    u_I = math.sqrt(c_m + c_r + c_h + c_t)

    return {
        "I_exp": I_exp,
        "u_I_exp": u_I,
        "u_I_exp_rel_pct": (u_I / abs(I_exp)) * 100.0 if I_exp != 0 else 0.0,
        "t_mean": t_mean,
        "t_std": stat_t["std"],
        "u_t": u_t,
        "u_m": u_m,
        "u_reff": u_reff,
        "u_h": u_h,
        "contrib_t_pct": (c_t / (u_I ** 2)) * 100.0 if u_I > 0 else 0.0,
        "contrib_r_pct": (c_r / (u_I ** 2)) * 100.0 if u_I > 0 else 0.0,
    }


def propagate_theoretical_inertia_uncertainty(
    params: YoyoParams, specs: InstrumentSpecs | None = None
) -> float:
    """Menghitung ketidakpastian momen inersia teoritis akibat toleransi dimensi & massa."""
    if specs is None:
        specs = InstrumentSpecs()

    u_m = type_b_digital(specs.res_mass_kg)
    u_da = type_b_scale(specs.res_caliper_m)
    u_R = type_b_scale(specs.res_caliper_m)
    u_Rr = type_b_scale(specs.res_caliper_m) if params.m_r > 0 else 0.0

    def eval_theo(p: YoyoParams) -> float:
        return compute_inertia(p).I_total

    eps_m = 1e-6
    eps_d = 1e-6

    d_m = (eval_theo(replace(params, m=params.m + eps_m)) - eval_theo(replace(params, m=params.m - eps_m))) / (2.0 * eps_m)
    d_da = (eval_theo(replace(params, d_a=params.d_a + eps_d)) - eval_theo(replace(params, d_a=params.d_a - eps_d))) / (2.0 * eps_d)
    d_R = (eval_theo(replace(params, R=params.R + eps_d)) - eval_theo(replace(params, R=params.R - eps_d))) / (2.0 * eps_d)
    d_Rr = (
        (eval_theo(replace(params, R_r=params.R_r + eps_d)) - eval_theo(replace(params, R_r=params.R_r - eps_d))) / (2.0 * eps_d)
        if params.m_r > 0
        else 0.0
    )

    return math.sqrt((d_m * u_m) ** 2 + (d_da * u_da) ** 2 + (d_R * u_R) ** 2 + (d_Rr * u_Rr) ** 2)
