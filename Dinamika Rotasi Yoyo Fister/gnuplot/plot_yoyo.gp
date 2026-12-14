# plot_yoyo.gp
# Skrip Gnuplot lintas-platform (Windows & Linux, tanpa bergantung pada awk)
# Membaca output/ringkasan_hasil.csv yang sudah dihasilkan oleh Python (dan dapat divalidasi MATLAB).
# Jalankan dari root proyek: gnuplot gnuplot/plot_yoyo.gp

set datafile separator ","
set terminal pngcairo size 1050,680 enhanced font "Arial,11"
set grid lc rgb "#cbd5e1" lt 1 lw 0.8

# Kolom pada output/ringkasan_hasil.csv:
# 1:combo, 2:d_a_mm, 3:dist_label, 5:I_teori_kgm2, 11:alpha_simC_rads2,
# 13:t_simA_s, 14:t_simB_s, 15:t_simC_s, 16:t_exp_s, 18:u_t_exp_s

# 1. Grafik Waktu Gerak Model A, B, C & Data Uji pada Distribusi M2
set output "output/gnuplot_waktu_M2.png"
set title "Perbandingan Waktu Gerak Model A, B, C vs Data (Distribusi M2)"
set xlabel "Diameter Poros d_a (mm)"
set ylabel "Waktu Gerak t (s)"
set key top right box

plot \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M2" ? $2 : 1/0):13 with linespoints lw 2 pt 5 dt 2 lc rgb "#64748b" title "Model A (Ideal)", \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M2" ? $2 : 1/0):14 with linespoints lw 2 pt 7 dt 2 lc rgb "#d97706" title "Model B (r_{eff} var)", \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M2" ? $2 : 1/0):15 with linespoints lw 2.5 pt 9 lc rgb "#1d4ed8" title "Model C (Lengkap)", \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M2" ? $2 : 1/0):16:18 with yerrorbars lw 1.8 pt 7 lc rgb "#111827" title "Data Uji / Eksperimen"

# 2. Grafik Momen Inersia terhadap Diameter Poros (M1, M2, M3)
set output "output/gnuplot_momen_inersia.png"
set title "Pengaruh Diameter Poros dan Distribusi Massa terhadap Momen Inersia"
set xlabel "Diameter Poros d_a (mm)"
set ylabel "Momen Inersia I (x 10^{-4} kg.m^2)"
set key right center box

plot \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M1" ? $2 : 1/0):($5*1e4) with linespoints lw 2.2 pt 5 lc rgb "#1d4ed8" title "M1 (Rr = 0.4R)", \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M2" ? $2 : 1/0):($5*1e4) with linespoints lw 2.2 pt 7 lc rgb "#059669" title "M2 (mr = 0)", \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M3" ? $2 : 1/0):($5*1e4) with linespoints lw 2.2 pt 9 lc rgb "#dc2626" title "M3 (Rr = 0.9R)"

# 3. Grafik Percepatan Angular terhadap Diameter Poros (Model C)
set output "output/gnuplot_percepatan_angular.png"
set title "Percepatan Angular Rata-Rata terhadap Diameter Poros (Model C)"
set xlabel "Diameter Poros d_a (mm)"
set ylabel "Percepatan Angular {/Symbol a} (rad/s^2)"
set key top left box

plot \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M1" ? $2 : 1/0):11 with linespoints lw 2.2 pt 5 lc rgb "#1d4ed8" title "M1 (dekat poros)", \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M2" ? $2 : 1/0):11 with linespoints lw 2.2 pt 7 lc rgb "#059669" title "M2 (merata)", \
  "output/ringkasan_hasil.csv" every ::1 using (stringcolumn(3) eq "M3" ? $2 : 1/0):11 with linespoints lw 2.2 pt 9 lc rgb "#dc2626" title "M3 (tepi luar)"
