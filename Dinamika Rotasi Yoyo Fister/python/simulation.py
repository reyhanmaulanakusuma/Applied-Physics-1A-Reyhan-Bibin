"""
simulation.py
Antarmuka utama simulasi numerik gerak yoyo (Konfigurasi A, B, dan C).
Menyediakan akses langsung ke fungsi pada physics_model.py serta dukungan
opsional scipy.integrate.solve_ivp bila tersedia, dengan fallback RK4 presisi tinggi.
Jalankan langsung: python python/simulation.py
"""

from __future__ import annotations

from pathlib import Path
import sys

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from physics_model import (  # noqa: F401
    ConfigType,
    InertiaBreakdown,
    SimulationResult,
    YoyoParams,
    build_factorial_grid,
    compute_inertia,
    compute_rmse_y,
    compute_sensitivity,
    effective_radius,
    effective_radius_and_grad,
    experimental_inertia,
    ideal_analytical,
    make_params_for_case,
    simulate_yoyo,
)


def main() -> None:
    """Menjalankan simulasi ringkas seluruh 12 kombinasi untuk Konfigurasi A, B, dan C."""
    grid = build_factorial_grid(h=1.00)
    print(f"{'Kombinasi':<9} | {'I (1e-4)':>9} | {'t_A (s)':>8} | {'t_B (s)':>8} | {'t_C (s)':>8} | {'alpha_C':>9} | {'eps_E_max':>10}")
    print("-" * 76)
    for params in grid:
        combo = f"d{int(round(params.d_a * 1000))}_{params.dist_label}"
        res_a = simulate_yoyo(params, config="A")
        res_b = simulate_yoyo(params, config="B")
        res_c = simulate_yoyo(params, config="C")
        print(
            f"{combo:<9} | {res_c.inertia.I_total * 1e4:9.3f} | "
            f"{res_a.t_total:8.4f} | {res_b.t_total:8.4f} | {res_c.t_total:8.4f} | "
            f"{res_c.alpha_mean:9.2f} | {res_c.max_energy_error_rel:10.2e}"
        )


if __name__ == "__main__":
    main()
