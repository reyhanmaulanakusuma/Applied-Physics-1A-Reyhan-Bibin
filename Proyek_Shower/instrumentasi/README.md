# Rancangan instrumentasi (belum direalisasikan)
Tidak ada data eksperimen dalam folder ini. `template_pengukuran.csv` sengaja kosong.

## Wiring
| Sensor | Pin sensor | Sambungan Arduino Uno |
|---|---|---|
| Debit pulsa | OUT | D2 (level logika kompatibel 5 V; pull-up jika open collector) |
| Debit pulsa | VCC/GND | Catu sesuai datasheet dan ground bersama |
| Tekanan gauge | OUT | A0 (pastikan tegangan tidak melebihi referensi ADC) |
| Tekanan gauge | VCC/GND | Catu sesuai datasheet dan ground bersama |
| Uno | USB | Laptop, Serial 9600 baud |
Target debit 1–20 L/min; tekanan gauge 0–150 kPa. Ini spesifikasi rancangan, bukan klaim alat tertentu. Catu 5 V hanya untuk sensor yang memang kompatibel. Lindungi elektronik dari air; gunakan komponen dan selang yang sesuai tekanan sistem.

## Kalibrasi dan akuisisi
1. Catat tipe sensor, datasheet, resolusi alat, suhu air, diameter lubang dan ketebalan pelat.
2. Tampung air pada beberapa debit; hitung K = jumlah pulsa / volume acuan (pulsa/L). Ulangi tiap titik minimal tiga kali. Debit acuan = 60 × volume (L) / waktu (s).
3. Kalibrasi tekanan menggunakan alat gauge acuan: titik nol dan beberapa titik lain; catat tegangan dan cari kemiringan/offset. Masukkan V0, VFS, PFS yang sesuai; aktifkan PRESS_CALIBRATED hanya setelah kalibrasi. Ukur VREF. Masukkan K hasil kalibrasi.
4. Arduino IDE: buat sketch dengan nama `akuisisi_shower`, salin file .ino, pilih board Uno dan port. Buka Serial Monitor 9600 baud. Program mengeluarkan data mentah dan NA pada kolom yang belum dikalibrasi. Salin serial ke CSV; jangan campur data model.
5. Stabilkan aliran, ulangi tiap kondisi minimal 3 kali. Gunakan data kalibrasi untuk estimasi Cd dan data uji terpisah untuk validasi. Hitung ketidakpastian tipe A dan tipe B serta RMSE model terhadap debit ukur.
