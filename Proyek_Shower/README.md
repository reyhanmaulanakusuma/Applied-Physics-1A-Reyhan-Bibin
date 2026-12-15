# Analisis Mekanika Fluida pada Shower
Reyhan Maulana Kusuma (2042261033) dan Bintang Annisa Wijaya Sitompul (2042261050).

## Status
Simulasi aliran tunak; 60 titik dalam 4 skenario. Verifikasi MATLAB asli melaporkan RMSE debit 0 L/min. Belum ada eksperimen fisik. Nilai Cd=0,65 adalah asumsi. Grafik asli Gnuplot dan MATLAB light mode dipertahankan.

## Struktur
```
main.tex                    sumber paper IEEE dua kolom
Paper_Shower.pdf            paper revisi
references.bib              arsip 15 referensi
figures/                    grafik asli dan grafik sensitivitas
komputasi/                  Python, MATLAB, Gnuplot, CSV, uji analitik
instrumentasi/              rancangan Arduino, wiring, kalibrasi, template CSV
README.md                   petunjuk reproduksi
PERSIAPAN_PRESENTASI.md     panduan penguasaan individu
```
## Reproduksi komputasi
Software: Python 3 (pustaka bawaan math, csv, argparse, pathlib; tidak perlu pip), MATLAB opsional, Gnuplot dengan pngcairo. Buka terminal pada folder `komputasi`.
```
python simulasi_shower.py
python uji_analitik.py
gnuplot grafik_shower.gp
```
Python membuat parameter.csv, diameter.csv, jumlah.csv, tekanan.csv, desain.csv. Uji analitik membentuk empat CSV `analitik_*.csv`, `uji_rasio.csv`, dan `ringkasan_analitik.csv`. Gnuplot default membandingkan Python dengan perhitungan analitik (dihitung terpisah di Python), bukan MATLAB. Enam PNG baru tersimpan di komputasi; gambar asli di figures tidak tertimpa. Contoh debit dasar 6,009596 L/min; volume 30,047981 L; kecepatan nominal 6,506510 m/s.

### Jika menggunakan MATLAB
Pada MATLAB Current Folder, buka `komputasi`, jalankan `verifikasi_shower`. Skrip membuat empat `verifikasi_*.csv`, `ringkasan_verifikasi.csv`, ringkasan RMSE besaran turunan, dan grafik MATLAB light mode. Setelah itu di terminal komputasi:
```
gnuplot -e "use_matlab=1" grafik_shower.gp
```
Atau pada aplikasi Gnuplot, `cd` ke folder komputasi, ketik `use_matlab=1` kemudian `load 'grafik_shower.gp'`. Empat CSV MATLAB asli dari laptop belum diberikan; tidak ada CSV MATLAB buatan yang disajikan sebagai hasil asli. `ringkasan_verifikasi_asli.csv` merupakan ringkasan yang diberikan pengguna dan tidak ditimpa oleh script. Versi revisi kode MATLAB/Gnuplot belum dijalankan di lingkungan penyusun. Jika ingin memperbarui gambar paper, salin PNG baru dari komputasi ke figures setelah memeriksa legend dan sumber data. Paper saat ini memakai grafik MATLAB/Gnuplot asli.

### Overleaf
Upload ZIP tanpa mengekstrak (New Project > Upload Project). Main document main.tex; compiler pdfLaTeX. Referensi tertanam dalam main.tex, jadi BibTeX tidak diperlukan. Jika struktur ZIP menyertakan folder luar, pilih main.tex di folder tersebut sebagai main document.

### GitHub
Alamat yang diberikan pengguna: https://github.com/reyhanmaulanakusuma/Applied-Physics-1A-Reyhan-Bibin. Belum dikonfirmasi bahwa versi revisi sudah diunggah. Ekstrak ZIP dan unggah isi proyek dengan menjaga struktur folder. Jangan menimpa proyek lain.

### Referensi dan keterbatasan
15 jurnal Elsevier (2017–2025) dipertahankan. Pemeriksaan ulang sebagian DOI dilakukan; tidak semua teks lengkap atau metadata dicek ulang. Rancangan sensor dan ketidakpastian bukan hasil eksperimen. Konfirmasi pembagian kontribusi sebelum mengumpulkan paper.

Grafik sensitivitas tambahan menggunakan `komputasi/sensitivitas.csv` dengan perubahan input 10%; jalankan `gnuplot grafik_sensitivitas.gp` untuk versi grafik batang Gnuplot. Lima pengujian rasio dan perbandingan 60 titik berhasil dijalankan pada Python; RMSE pembanding analitik debit berada pada orde 10^-15 L/min. Ini bukan hasil eksperimen atau hasil MATLAB baru.
