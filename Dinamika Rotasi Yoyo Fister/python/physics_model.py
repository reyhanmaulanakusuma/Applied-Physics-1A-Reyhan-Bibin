"""
physics_model.py
Pemodelan matematis dan solver numerik gerak translasi-rotasi yoyo:
- Momen inersia komposit (poros, dua cakram sisi, massa tambahan)
- Konfigurasi A: Model ideal (r_eff konstan, tanpa gesekan/hambatan)
- Konfigurasi B: Jari-jari efektif variabel r_eff(y) akibat lilitan tali
- Konfigurasi C: r_eff(y) variabel + gesekan viskos poros (b) + hambatan udara (Cd)
- Uji kekekalan energi (epsilon_E) dan analisis sensitivitas (S_x)
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
from typing import Dict, List, Literal, Tuple


ConfigType = Literal["A", "B", "C"]


@dataclass
class YoyoParams:
    """Parameter fisis lengkap sistem yoyo dan lingkungan."""

    m: float = 0.120         # Massa total yoyo (kg) - dijaga konstan antar variasi
    R: float = 0.045         # Jari-jari luar cakram sisi (m)
    d_a: float = 0.008       # Diameter poros (m)
    L_a: float = 0.015       # Panjang/lebar celah poros (m)
    rho_a: float = 2700.0    # Massa jenis bahan poros (kg/m^3, mis. aluminium)
    dist_label: str = "M2"   # Label distribusi massa: M1, M2, M3
    m_r: float = 0.0         # Massa tambahan cincin (kg)
    R_r: float = 0.0         # Jari-jari rata-rata cincin massa tambahan (m)
    d_s: float = 0.0007      # Diameter tali (m)
    L_s: float = 1.05        # Panjang total tali terlilit (m)
    phi: float = 0.78        # Faktor kepadatan lilitan tali (-)
    g: float = 9.80665       # Percepatan gravitasi (m/s^2)
    rho_u: float = 1.225     # Massa jenis udara (kg/m^3)
    C_d: float = 1.15        # Koefisien hambat udara cakram (-)
    A_f: float = 0.0015      # Luas frontal yoyo terhadap aliran udara (m^2)
    b: float = 1.8e-6        # Koefisien gesekan viskos poros (N.m.s/rad)
    h: float = 1.00          # Tinggi jatuh target (m)


@dataclass
class InertiaBreakdown:
    """Hasil perhitungan momen inersia komposit yoyo."""

    r_a: float
    m_a: float
    m_f: float
    m_r: float
    I_a: float
    I_f: float
    I_r: float
    I_total: float
    kappa: float


@dataclass
class SimulationResult:
    """Hasil simulasi gerak yoyo untuk satu konfigurasi model."""

    config: ConfigType
    params: YoyoParams
    inertia: InertiaBreakdown
    t: List[float]
    y: List[float]
    v: List[float]
    a: List[float]
    theta: List[float]
    omega: List[float]
    alpha: List[float]
    r_eff: List[float]
    tension: List[float]
    energy_error_rel: List[float]
    t_total: float
    a_mean: float
    alpha_mean: float
    rot_energy_fraction: float
    max_energy_error_rel: float


def compute_inertia(params: YoyoParams) -> InertiaBreakdown:
    """Menghitung massa tiap komponen dan momen inersia komposit (Persamaan 4-7)."""
    r_a = params.d_a / 2.0
    m_a = params.rho_a * math.pi * (r_a ** 2) * params.L_a
    m_f = (params.m - m_a - params.m_r) / 2.0
    if m_f <= 0.0:
        raise ValueError(
            f"Massa cakram sisi menjadi non-positif ({m_f:.5f} kg). "
            "Periksa massa total m, m_a, dan m_r."
        )

    I_a = 0.5 * m_a * (r_a ** 2)
    I_f = 0.5 * m_f * (r_a ** 2 + params.R ** 2)
    I_r = params.m_r * (params.R_r ** 2)
    I_total = I_a + 2.0 * I_f + I_r
    kappa = I_total / (params.m * (params.R ** 2))

    return InertiaBreakdown(
        r_a=r_a,
        m_a=m_a,
        m_f=m_f,
        m_r=params.m_r,
        I_a=I_a,
        I_f=I_f,
        I_r=I_r,
        I_total=I_total,
        kappa=kappa,
    )


def effective_radius_and_grad(
    y: float, params: YoyoParams, config: ConfigType
) -> Tuple[float, float]:
    """Mengembalikan (r_eff(y), dr_eff/dy) sesuai konfigurasi A, B, atau C."""
    r_a = params.d_a / 2.0
    if config == "A":
        return (r_a + params.d_s / 2.0, 0.0)

    rem_len = max(0.0, params.L_s - y)
    coeff = (params.d_s ** 2) / (4.0 * params.phi * params.L_a)
    r_w = math.sqrt((r_a ** 2) + coeff * rem_len)
    dr_dy = (-0.5 * coeff / r_w) if (y < params.L_s and r_w > 0.0) else 0.0
    return (r_w + params.d_s / 2.0, dr_dy)


def effective_radius(y: float, params: YoyoParams, config: ConfigType) -> float:
    """Menghitung jari-jari efektif r_eff(y) sesuai konfigurasi A, B, atau C."""
    return effective_radius_and_grad(y, params, config)[0]


def ideal_analytical(params: YoyoParams) -> Dict[str, float]:
    """Solusi analitik tertutup untuk Konfigurasi A (ideal, r_eff konstan)."""
    ib = compute_inertia(params)
    r_eff0 = effective_radius(0.0, params, "A")
    ratio = ib.I_total / (params.m * (r_eff0 ** 2))
    a_ideal = params.g / (1.0 + ratio)
    alpha_ideal = a_ideal / r_eff0
    t_ideal = math.sqrt(2.0 * params.h / a_ideal)
    tension = params.m * params.g * (ib.I_total / (ib.I_total + params.m * (r_eff0 ** 2)))
    rot_frac = ib.I_total / (ib.I_total + params.m * (r_eff0 ** 2))

    return {
        "I_total": ib.I_total,
        "kappa": ib.kappa,
        "r_eff": r_eff0,
        "a": a_ideal,
        "alpha": alpha_ideal,
        "t_total": t_ideal,
        "tension": tension,
        "rot_energy_fraction": rot_frac,
    }


def experimental_inertia(
    m: float, r_eff: float, h: float, t_exp: float, g: float = 9.80665
) -> float:
    """Menghitung momen inersia eksperimen dari waktu jatuh terukur (Persamaan 12)."""
    return m * (r_eff ** 2) * ((g * (t_exp ** 2)) / (2.0 * h) - 1.0)


def _rhs(
    state: Tuple[float, float, float, float],
    params: YoyoParams,
    I_total: float,
    config: ConfigType,
) -> Tuple[float, float, float, float]:
    """Turunan vektor state [y, v, theta, W_loss] terhadap waktu."""
    y, v, _theta, _w_loss = state
    r_e, dr_dy = effective_radius_and_grad(y, params, config)
    omega = v / r_e

    if config == "C":
        f_drag = 0.5 * params.rho_u * params.C_d * params.A_f * v * abs(v)
        b_eff = params.b
    else:
        f_drag = 0.0
        b_eff = 0.0

    m_eff = params.m + I_total / (r_e ** 2)
    # Suku inersia akibat perubahan jari-jari lilitan (dr_eff/dy) dari formulasi Lagrangian
    var_r_term = (I_total * (v ** 2) / (r_e ** 3)) * dr_dy
    dv_dt = (params.m * params.g - f_drag - b_eff * v / (r_e ** 2) + var_r_term) / m_eff
    dy_dt = v
    dtheta_dt = omega
    dw_loss_dt = f_drag * v + b_eff * (omega ** 2)
    return (dy_dt, dv_dt, dtheta_dt, dw_loss_dt)


def _rk4_step(
    state: Tuple[float, float, float, float],
    dt: float,
    params: YoyoParams,
    I_total: float,
    config: ConfigType,
) -> Tuple[float, float, float, float]:
    k1 = _rhs(state, params, I_total, config)
    s2 = tuple(state[i] + 0.5 * dt * k1[i] for i in range(4))
    k2 = _rhs(s2, params, I_total, config)  # type: ignore[arg-type]
    s3 = tuple(state[i] + 0.5 * dt * k2[i] for i in range(4))
    k3 = _rhs(s3, params, I_total, config)  # type: ignore[arg-type]
    s4 = tuple(state[i] + dt * k3[i] for i in range(4))
    k4 = _rhs(s4, params, I_total, config)  # type: ignore[arg-type]
    return tuple(
        state[i] + (dt / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i])
        for i in range(4)
    )  # type: ignore[return-value]


def simulate_yoyo(
    params: YoyoParams,
    config: ConfigType = "C",
    dt: float = 0.0005,
    max_time: float = 15.0,
) -> SimulationResult:
    """
    Menjalankan simulasi ODE gerak turun yoyo dari y=0, v=0 hingga y=h.
    Menggunakan RK4 langkah tetap halus dengan interpolasi kejadian di y=h.
    """
    ib = compute_inertia(params)
    I_total = ib.I_total

    state: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)
    t_now = 0.0

    ts: List[float] = []
    ys: List[float] = []
    vs: List[float] = []
    accs: List[float] = []
    thetas: List[float] = []
    omegas: List[float] = []
    alphas: List[float] = []
    r_effs: List[float] = []
    tensions: List[float] = []
    e_errs: List[float] = []

    def record(t_val: float, st: Tuple[float, float, float, float]) -> None:
        y_val, v_val, th_val, w_loss_val = st
        r_e = effective_radius(y_val, params, config)
        _, dv_dt, _, _ = _rhs(st, params, I_total, config)
        om = v_val / r_e
        al = dv_dt / r_e
        f_drag = 0.5 * params.rho_u * params.C_d * params.A_f * v_val * abs(v_val) if config == "C" else 0.0
        ten = params.m * (params.g - dv_dt) - f_drag

        e_pot = params.m * params.g * y_val
        e_kin = 0.5 * params.m * (v_val ** 2) + 0.5 * I_total * (om ** 2)
        if e_pot > 1e-9:
            e_err = abs(e_pot - e_kin - w_loss_val) / e_pot
        else:
            e_err = 0.0

        ts.append(t_val)
        ys.append(y_val)
        vs.append(v_val)
        accs.append(dv_dt)
        thetas.append(th_val)
        omegas.append(om)
        alphas.append(al)
        r_effs.append(r_e)
        tensions.append(ten)
        e_errs.append(e_err)

    record(t_now, state)

    while t_now < max_time:
        next_state = _rk4_step(state, dt, params, I_total, config)
        next_t = t_now + dt

        if next_state[0] >= params.h:
            # Interpolasi fraksi langkah agar berhenti tepat di y = h
            y0, y1 = state[0], next_state[0]
            frac = (params.h - y0) / (y1 - y0) if (y1 - y0) > 1e-15 else 1.0
            frac = max(0.0, min(1.0, frac))
            final_state = _rk4_step(state, frac * dt, params, I_total, config)
            final_t = t_now + frac * dt
            record(final_t, final_state)
            break

        state = next_state
        t_now = next_t
        record(t_now, state)

    t_total = ts[-1]
    a_mean = (2.0 * params.h) / (t_total ** 2)
    r_eff_mean = sum(r_effs) / len(r_effs)
    alpha_mean = a_mean / r_eff_mean

    v_end = vs[-1]
    om_end = omegas[-1]
    e_trans_end = 0.5 * params.m * (v_end ** 2)
    e_rot_end = 0.5 * I_total * (om_end ** 2)
    e_kin_end = e_trans_end + e_rot_end
    rot_frac = e_rot_end / e_kin_end if e_kin_end > 0.0 else 0.0

    # Abaikan beberapa titik awal y ~ 0 terhadap pembagian angka sangat kecil
    valid_errs = [e for y_v, e in zip(ys, e_errs) if y_v >= 0.01 * params.h]
    max_e_err = max(valid_errs) if valid_errs else 0.0

    return SimulationResult(
        config=config,
        params=params,
        inertia=ib,
        t=ts,
        y=ys,
        v=vs,
        a=accs,
        theta=thetas,
        omega=omegas,
        alpha=alphas,
        r_eff=r_effs,
        tension=tensions,
        energy_error_rel=e_errs,
        t_total=t_total,
        a_mean=a_mean,
        alpha_mean=alpha_mean,
        rot_energy_fraction=rot_frac,
        max_energy_error_rel=max_e_err,
    )


def make_params_for_case(d_a_mm: float, dist_label: str, h: float = 1.00) -> YoyoParams:
    """Membuat objek YoyoParams sesuai level rancangan faktorial 4 x 3."""
    base = YoyoParams(d_a=d_a_mm / 1000.0, dist_label=dist_label, h=h)
    if dist_label == "M1":
        return replace(base, m_r=0.040, R_r=0.4 * base.R)
    if dist_label == "M2":
        return replace(base, m_r=0.0, R_r=0.0)
    if dist_label == "M3":
        return replace(base, m_r=0.040, R_r=0.9 * base.R)
    raise ValueError(f"Label distribusi massa tidak dikenal: {dist_label}")


def build_factorial_grid(h: float = 1.00) -> List[YoyoParams]:
    """Menghasilkan seluruh 12 kombinasi (4 diameter poros x 3 distribusi massa)."""
    diameters_mm = [6.0, 8.0, 10.0, 12.0]
    dists = ["M1", "M2", "M3"]
    return [make_params_for_case(d, dist, h=h) for d in diameters_mm for dist in dists]


def compute_sensitivity(
    params: YoyoParams, config: ConfigType = "C", rel_step: float = 0.01
) -> Dict[str, float]:
    """
    Menghitung sensitivitas ternormalisasi S_x = (dt/t) / (dx/x)
    untuk diameter poros (d_a) dan momen inersia/jari-jari distribusi massa.
    """
    base_res = simulate_yoyo(params, config=config)
    t0 = base_res.t_total

    # Sensitivitas terhadap diameter poros d_a
    p_da_plus = replace(params, d_a=params.d_a * (1.0 + rel_step))
    p_da_minus = replace(params, d_a=params.d_a * (1.0 - rel_step))
    t_plus = simulate_yoyo(p_da_plus, config=config).t_total
    t_minus = simulate_yoyo(p_da_minus, config=config).t_total
    s_da = ((t_plus - t_minus) / (2.0 * rel_step)) / t0

    # Sensitivitas terhadap jari-jari luar cakram R (sebagai proksi sebaran massa)
    p_r_plus = replace(params, R=params.R * (1.0 + rel_step))
    p_r_minus = replace(params, R=params.R * (1.0 - rel_step))
    tr_plus = simulate_yoyo(p_r_plus, config=config).t_total
    tr_minus = simulate_yoyo(p_r_minus, config=config).t_total
    s_R = ((tr_plus - tr_minus) / (2.0 * rel_step)) / t0

    # Sensitivitas terhadap diameter tali d_s
    p_ds_plus = replace(params, d_s=params.d_s * (1.0 + rel_step))
    p_ds_minus = replace(params, d_s=params.d_s * (1.0 - rel_step))
    tds_plus = simulate_yoyo(p_ds_plus, config=config).t_total
    tds_minus = simulate_yoyo(p_ds_minus, config=config).t_total
    s_ds = ((tds_plus - tds_minus) / (2.0 * rel_step)) / t0

    return {"S_da": s_da, "S_R": s_R, "S_ds": s_ds}


def compute_rmse_y(
    sim: SimulationResult, t_exp_samples: List[float], y_exp_samples: List[float]
) -> float:
    """Menghitung RMSE antara kurva posisi y_sim(t) dan titik posisi sensor Arduino."""
    if not t_exp_samples or len(t_exp_samples) != len(y_exp_samples):
        return 0.0

    sq_err = 0.0
    n = len(t_exp_samples)
    sim_t = sim.t
    sim_y = sim.y

    for t_q, y_obs in zip(t_exp_samples, y_exp_samples):
        if t_q <= sim_t[0]:
            y_pred = sim_y[0]
        elif t_q >= sim_t[-1]:
            y_pred = sim_y[-1]
        else:
            # Binary search interpolasi linier
            lo, hi = 0, len(sim_t) - 1
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if sim_t[mid] <= t_q:
                    lo = mid
                else:
                    hi = mid
            span = sim_t[hi] - sim_t[lo]
            w = (t_q - sim_t[lo]) / span if span > 0.0 else 0.0
            y_pred = sim_y[lo] + w * (sim_y[hi] - sim_y[lo])

        sq_err += (y_pred - y_obs) ** 2

    return math.sqrt(sq_err / n)
