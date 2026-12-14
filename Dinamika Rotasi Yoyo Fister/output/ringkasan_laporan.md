# Ringkasan Hasil Simulasi, Pengolahan Data, dan Ketidakpastian

> Catatan: Jika data masukan berasal dari mode `--mock`, kolom eksperimen merepresentasikan data uji terkalibrasi untuk verifikasi pipeline sebelum pengukuran laboratorium riil.

| Kombinasi | $I_{\text{teori}}$ ($10^{-4}\,\text{kg}\cdot\text{m}^2$) | $I_{\text{exp}} \pm u$ ($10^{-4}\,\text{kg}\cdot\text{m}^2$) | $\alpha_C$ ($\text{rad/s}^2$) | $t_A$ (s) | $t_B$ (s) | $t_C$ (s) | $t_{\text{exp}} \pm u$ (s) | $\varepsilon_{t,C}$ (%) | RMSE $C$ (mm) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `d6_M1` | 0.932 | 0.962 ± 0.009 | 52.66 | 3.7831 | 2.9260 | 2.9543 | 2.9719 ± 0.0132 | 0.59% | 3.18 |
| `d6_M2` | 1.209 | 1.232 ± 0.014 | 40.90 | 4.3023 | 3.3238 | 3.3521 | 3.3539 ± 0.0192 | 0.05% | 2.81 |
| `d6_M3` | 1.458 | 1.479 ± 0.007 | 34.07 | 4.7207 | 3.6446 | 3.6730 | 3.6698 ± 0.0087 | 0.09% | 3.27 |
| `d8_M1` | 0.925 | 0.959 ± 0.007 | 62.47 | 2.9181 | 2.4700 | 2.4900 | 2.5125 ± 0.0091 | 0.90% | 2.74 |
| `d8_M2` | 1.204 | 1.258 ± 0.009 | 48.49 | 3.3193 | 2.8065 | 2.8264 | 2.8668 ± 0.0094 | 1.41% | 2.84 |
| `d8_M3` | 1.452 | 1.484 ± 0.009 | 40.44 | 3.6392 | 3.0750 | 3.0949 | 3.1080 ± 0.0087 | 0.42% | 3.00 |
| `d10_M1` | 0.917 | 0.942 ± 0.007 | 72.85 | 2.3772 | 2.1192 | 2.1337 | 2.1462 ± 0.0070 | 0.58% | 2.74 |
| `d10_M2` | 1.198 | 1.229 ± 0.013 | 56.49 | 2.7048 | 2.4085 | 2.4230 | 2.4387 ± 0.0123 | 0.64% | 2.99 |
| `d10_M3` | 1.444 | 1.482 ± 0.009 | 47.19 | 2.9627 | 2.6364 | 2.6509 | 2.6696 ± 0.0079 | 0.70% | 3.10 |
| `d12_M1` | 0.908 | 0.931 ± 0.010 | 83.52 | 2.0073 | 1.8476 | 1.8585 | 1.8695 ± 0.0095 | 0.58% | 2.85 |
| `d12_M2` | 1.190 | 1.224 ± 0.011 | 64.70 | 2.2848 | 2.1006 | 2.1116 | 2.1288 ± 0.0089 | 0.81% | 3.15 |
| `d12_M3` | 1.434 | 1.479 ± 0.012 | 54.17 | 2.4997 | 2.2968 | 2.3077 | 2.3306 ± 0.0091 | 0.98% | 2.73 |

## Sensitivitas Parameter pada Titik Acuan `d8_M2`
- Sensitivitas waktu terhadap diameter poros ($S_{d_a}$): **-0.650**
- Sensitivitas waktu terhadap jari-jari cakram / sebaran massa ($S_R$): **0.959**
- Sensitivitas waktu terhadap diameter tali ($S_{d_s}$): **-0.340**

Nilai $|S_R|$ vs $|S_{d_a}|$ menunjukkan seberapa besar perubahan relatif masing-masing parameter mengubah waktu jatuh $t$.