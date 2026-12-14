# Proyek Dinamika Rotasi: Analisis Yoyo (Arduino + Simulasi Python)

Proyek ini disusun sesuai **9 Tahapan Pengerjaan Proyek Dinamika Rotasi** (Outline Fisika Terapan / Fister) dengan studi kasus:
**"Analisis Pengaruh Variasi Diameter Poros dan Distribusi Massa terhadap Momen Inersia, Percepatan Angular, dan Waktu Gerak Yoyo Berbasis Akuisisi Data Arduino dan Simulasi Python"**.

**Anggota Kelompok:**
1. Reyhan Maulana Kusuma (NRP: 2042261033)
2. Bintang Annisa Wijaya Sitompul (NRP: 2042261050)

Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember (ITS)

---

## Struktur Folder

```text
proyek-yoyo-dinamika-rotasi/
├── README.md
├── LAPORAN_PROYEK_FISTER.md              # Laporan terstruktur sesuai 9 tahapan Fister
├── latex/
│   ├── paper_yoyo_final.tex              # Paper lengkap (Python + Video 60 fps + MATLAB + Gnuplot)
│   ├── laporan_proyek_fister.tex         # Sumber LaTeX 9 tahapan Fister (dengan Arduino)
│   └── laporan_tanpa_arduino.tex         # Sumber LaTeX ringkas (Python + MATLAB + Gnuplot)
├── matlab/
│   └── verifikasi.m                      # Validasi silang MATLAB (ode45) terhadap hasil Python
├── requirements.txt                      # Dependensi Python opsional (ekosistem ilmiah & serial)
├── arduino/
│   └── yoyo_sensor_logger/
│       └── yoyo_sensor_logger.ino        # Program Arduino Uno/Nano (2 Photogate IR + HC-SR04/VL53L0X)
├── python/
│   ├── physics_model.py                  # Model momen inersia komposit & solver ODE (Konfigurasi A, B, C)
│   ├── uncertainty.py                    # Analisis ketidakpastian Tipe A, Tipe B, dan perambatan GUM
│   ├── arduino_logger.py                 # Pembaca data Serial Arduino -> CSV (ada mode simulasi uji)
│   ├── olah_data.py                      # Pengolahan data CSV & perbandingan Teori vs Simulasi vs Eksperimen
│   ├── generate_plots.py                 # Penghasil grafik SVG & dashboard laporan HTML interaktif
│   ├── gui.py                            # Antarmuka grafis Tkinter untuk simulasi interaktif
│   └── run_all.py                        # Skrip utama menjalankan seluruh simulasi & analisis
├── gnuplot/
│   └── plot_yoyo.gp                      # Skrip Gnuplot tambahan
├── data/                                 # File CSV hasil simulasi & data eksperimen
└── output/                               # Grafik SVG, dashboard HTML, dan tabel ringkasan
```

## Cara Menjalankan

Seluruh skrip inti Python dirancang agar **dapat langsung berjalan menggunakan Python standar** (termasuk `tkinter` bawaan) tanpa wajib menginstal pustaka eksternal, sekaligus mendukung `numpy`, `scipy`, `matplotlib`, dan `pyserial` jika tersedia.

1. **Jalankan seluruh pipeline simulasi, pengolahan data uji, ketidakpastian, dan grafik:**
   ```bash
   python python/run_all.py
   ```
2. **Buka GUI Simulasi Interaktif (Tkinter):**
   ```bash
   python python/gui.py
   ```
3. **Rekam data eksperimen langsung dari Arduino via Serial:**
   ```bash
   python python/arduino_logger.py --port COM3 --baud 115200 --out data/eksperimen_arduino.csv
   ```
   *(Gunakan `--mock` jika ingin menguji alur logger tanpa papan Arduino terhubung.)*
4. **Olahan data eksperimen riil Anda setelah praktikum:**
   ```bash
   python python/olah_data.py --exp data/eksperimen_arduino.csv
   ```
