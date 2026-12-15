# Run from komputasi after Python and uji_analitik.py.
# Set use_matlab=1 only after running MATLAB.
if (!exists("use_matlab")) use_matlab=0
prefix = use_matlab ? "verifikasi_" : "analitik_"
comparison = use_matlab ? "MATLAB" : "Analitik (Python)"
set datafile separator comma
set datafile columnheaders
set terminal pngcairo size 1200,750 enhanced font 'Arial,16'
set grid
set key left top
set border lw 1.2
set style line 1 lc rgb '#2166ac' lw 2
set style line 2 lc rgb '#b2182b' pt 6 ps 1.1 lw 1.5
set ylabel 'Debit (L/min)'
set output 'grafik_diameter.png'
set xlabel 'Diameter lubang (mm)'
plot (prefix . "diameter.csv") using 1:2 with lines ls 1 title 'Python', '' using 1:3 with points ls 2 title comparison
set output 'grafik_jumlah.png'
set xlabel 'Jumlah lubang'
plot (prefix . "jumlah.csv") using 1:2 with lines ls 1 title 'Python', '' using 1:3 with points ls 2 title comparison
set output 'grafik_tekanan.png'
set xlabel 'Beda tekanan (kPa)'
plot (prefix . "tekanan.csv") using 1:2 with lines ls 1 title 'Python', '' using 1:3 with points ls 2 title comparison
set output 'grafik_konsumsi.png'
set xlabel 'Diameter lubang (mm)'
set ylabel 'Konsumsi air (L)'
plot (prefix . "diameter.csv") using 1:6 with lines ls 1 title 'Python', '' using 1:7 with points ls 2 title comparison
set output 'grafik_kecepatan.png'
set xlabel 'Beda tekanan (kPa)'
set ylabel 'Kecepatan nominal (m/s)'
plot (prefix . "tekanan.csv") using 1:8 with lines ls 1 title 'Python', '' using 1:9 with points ls 2 title comparison
set output 'grafik_desain.png'
set xlabel 'Jumlah lubang (luas total tetap)'
set ylabel 'Debit (L/min)'
set xtics (20,40,80)
plot (prefix . "desain.csv") using 1:2 with linespoints ls 1 title 'Python', '' using 1:3 with points ls 2 title comparison
unset output
