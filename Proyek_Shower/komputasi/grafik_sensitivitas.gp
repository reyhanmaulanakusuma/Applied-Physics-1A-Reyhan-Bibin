# Run in komputasi; figure reproduces the same sensitivity data.
set datafile separator comma
set terminal pngcairo size 1200,650 font 'Arial,18'
set output 'sensitivitas_10.png'
set ylabel 'Kenaikan debit (%)'
set yrange [0:25]
set grid ytics
set boxwidth 0.55
set style fill solid 0.8
unset key
plot 'sensitivitas.csv' every ::1 using 0:2:xtic(1) with boxes lc rgb '#2166ac'
unset output
