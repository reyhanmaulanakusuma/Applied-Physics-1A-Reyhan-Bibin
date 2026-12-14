# Analisis Pengaruh Variasi Diameter Poros dan Distribusi Massa terhadap Momen Inersia, Percepatan Angular, dan Waktu Gerak Yoyo Menggunakan Sensor Berbasis Arduino dan Simulasi Python

**Mata Kuliah:** Fisika Terapan (Dinamika Rotasi)  
**Departemen:** Teknologi Rekayasa Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember (ITS), Surabaya, Indonesia  
**Anggota Kelompok:**
1. **Reyhan Maulana Kusuma** — NRP: `2042261033` (`2042261033@student.its.ac.id`)
2. **Bintang Annisa Wijaya Sitompul** — NRP: `2042261050` (`2042261050@student.its.ac.id`)

---

## Abstrak
Yoyo merupakan sistem benda tegar yang mengalami gerak translasi dan rotasi secara bersamaan ketika turun sepanjang tali yang terikat pada porosnya. Karena karakteristik geraknya bergantung pada keseimbangan torsi, momen inersia, dan jari-jari lilitan tali, yoyo menjadi studi kasus yang efektif untuk mengkaji dinamika rotasi secara kuantitatif. Penelitian ini disusun mengikuti sembilan tahapan proyek dinamika rotasi untuk menganalisis pengaruh variasi diameter poros ($d_a \in \{6, 8, 10, 12\}\text{ mm}$) dan variasi distribusi massa ($M_1, M_2, M_3$) pada massa total konstan ($m$) terhadap momen inersia ($I$), percepatan angular ($\alpha$), dan waktu gerak ($t$). Model matematis dikembangkan dalam tiga tingkat kerumitan: model ideal (Konfigurasi A), model dengan jari-jari efektif variabel akibat penguraian lilitan tali $r_{\text{eff}}(y)$ (Konfigurasi B), dan model lengkap dengan gesekan viskos poros serta hambatan udara (Konfigurasi C). Pengambilan data eksperimen dirancang menggunakan mikrokontroler **Arduino Uno/Nano** dengan pasangan **sensor photogate inframerah** (interupsi perangkat keras resolusi mikrodetik) untuk mengukur waktu tempuh, **sensor jarak ultrasonik/ToF** untuk merekam profil posisi $y(t)$, dan **sensor optik TCRT5000** opsional untuk mencacah putaran. Data serial dari Arduino diakuisisi dan diolah menggunakan **Python**, dilengkapi antarmuka simulasi **Tkinter**, analisis ketidakpastian tipe A dan tipe B berbasis **GUM**, serta perbandingan antara teori analitik, simulasi numerik, dan eksperimen menggunakan metrik galat relatif ($\varepsilon_t, \varepsilon_I$), RMSE, dan sensitivitas parameter ($S_x$).

**Kata Kunci:** Dinamika rotasi, yoyo, diameter poros, distribusi massa, momen inersia, Arduino, photogate, simulasi Python, ketidakpastian GUM.

---

## Tahap 1: Penentuan Fenomena dan Studi Kasus Dinamika Rotasi

### 1.1 Fenomena Fisis yang Diangkat
Ketika sebuah yoyo dilepaskan dari keadaan diam dengan ujung tali ditahan, energi potensial gravitasi berubah menjadi dua bentuk energi kinetik secara serentak: energi kinetik translasi pusat massa dan energi kinetik rotasi terhadap sumbu porosnya [1], [2]. Pembagian energi tersebut tidak tetap, melainkan dikendalikan oleh perbandingan antara momen inersia $I$ terhadap $m r_{\text{eff}}^2$.

Dua parameter geometris utama yang memengaruhi dinamika yoyo adalah:
1. **Diameter poros ($d_a = 2 r_a$):** Menentukan lengan torsi tegangan tali ($r_{\text{eff}}$) sekaligus rasio kinematis $\omega = v / r_{\text{eff}}$. Memperkecil poros membuat yoyo harus berputar lebih cepat untuk kecepatan turun yang sama, sehingga porsi energi rotasi membesar dan percepatan turun mengecil.
2. **Distribusi massa ($M_1, M_2, M_3$):** Mengubah momen inersia $I$ melalui posisi radial massa tambahan terhadap sumbu putar ($I = \int r^2\,dm$) tanpa mengubah massa total $m$.

### 1.2 Kesenjangan Kajian dan Rancangan Faktorial
Pada pendekatan buku teks mekanika klasik [2], [3], jari-jari efektif tali dianggap konstan dan kehilangan energi akibat gesekan poros maupun hambatan udara sering diabaikan. Penyederhanaan ini memunculkan selisih terhadap hasil ukur nyata, terutama pada poros berdiameter kecil di mana ketebalan tali ($d_s$) dan lilitan bertumpuk sebanding dengan jari-jari poros ($r_a$). Oleh karena itu, studi kasus ini menggunakan **rancangan faktorial $4 \times 3$** pada **massa total tetap ($m$)** agar pengaruh diameter poros dan distribusi massa dapat dipisahkan secara terkontrol, lalu diukur secara presisi menggunakan instrumen berbasis Arduino dan dibandingkan dengan simulasi Python.

### 1.3 Rumusan Masalah
1. Bagaimana pengaruh variasi diameter poros ($6, 8, 10, 12\text{ mm}$) terhadap momen inersia, percepatan angular, dan waktu gerak yoyo?
2. Bagaimana pengaruh variasi distribusi massa ($M_1, M_2, M_3$) pada massa total konstan terhadap momen inersia, percepatan angular, dan waktu gerak yoyo?
3. Seberapa besar pengaruh perubahan jari-jari efektif akibat lilitan tali $r_{\text{eff}}(y)$, gesekan viskos poros ($b$), dan hambatan udara ($C_d$) terhadap hasil simulasi?
4. Bagaimana tingkat kesesuaian antara hasil teori analitik, simulasi numerik Python, dan pengukuran sensor Arduino berdasarkan galat relatif ($\varepsilon_t, \varepsilon_I$), RMSE posisi, dan ketidakpastian pengukuran?
5. Parameter manakah—diameter poros atau distribusi massa—yang memiliki sensitivitas paling dominan terhadap waktu gerak yoyo?

---

## Tahap 2: Penentuan Besaran Fisis yang Diukur

Besaran fisis dalam proyek ini dikelompokkan menjadi **besaran ukur langsung** (dimensi, massa, dan pembacaan sensor Arduino) serta **besaran turunan** hasil komputasi Python.

### Tabel 1. Daftar Besaran Fisis Ukur Langsung dan Besaran Turunan
| Kelompok | Besaran Fisis | Simbol | Satuan | Metode / Alat Ukur |
| :--- | :--- | :---: | :---: | :--- |
| **Geometri & Massa** | Massa total yoyo | $m$ | $\text{kg}$ | Neraca digital ($\pm 0{,}01\text{ g}$) |
| | Massa poros, cakram sisi, cincin | $m_a, m_f, m_r$ | $\text{kg}$ | Neraca digital |
| | Diameter & panjang poros | $d_a, L_a$ | $\text{m}$ | Jangka sorong ($\pm 0{,}02\text{ mm}$) |
| | Jari-jari luar cakram & cincin massa | $R, R_r$ | $\text{m}$ | Jangka sorong / mistar baja |
| | Diameter & panjang tali | $d_s, L_s$ | $\text{m}$ | Mikrometer sekrup ($\pm 0{,}01\text{ mm}$) & meteran |
| | Tinggi jatuh | $h$ | $\text{m}$ | Mistar vertikal terkalibrasi |
| **Sensor Arduino** | Waktu tempuh jatuh | $t_{\text{exp}}$ | $\text{s}$ | 2 Photogate IR (interupsi `micros()`) |
| | Posisi vertikal sesaat | $y_{\text{exp}}(t)$ | $\text{m}$ | Sensor jarak ToF `VL53L0X` / `HC-SR04` |
| | Laju putar / cacahan rotasi *(opsional)* | $\omega_{\text{exp}}, N_{\text{rot}}$ | $\text{rad/s}$ | Sensor optik `TCRT5000` / Hall `A3144` |
| **Besaran Turunan** | Momen inersia teoritis & eksperimen | $I_{\text{teori}}, I_{\text{exp}}$ | $\text{kg}\cdot\text{m}^2$ | Perhitungan analitik & inversi waktu jatuh |
| | Jari-jari efektif lilitan tali | $r_{\text{eff}}(y)$ | $\text{m}$ | Model geometri lilitan |
| | Percepatan linear & angular | $a, \alpha$ | $\text{m/s}^2, \text{rad/s}^2$ | Persamaan dinamika & solver ODE |
| | Tegangan tali & fraksi energi rotasi | $T, E_{\text{rot}}/E_{\text{kin}}$ | $\text{N}, -$ | Persamaan dinamika & kekekalan energi |

---

## Tahap 3: Penentuan Persamaan Fisika

### 3.1 Hukum II Newton untuk Translasi dan Rotasi
Dengan mengambil arah vertikal ke bawah sebagai arah positif:

$$m a = m g - T \tag{1}$$

Torsi terhadap sumbu poros hanya dihasilkan oleh tegangan tali $T$ yang bekerja pada lengan momen sebesar jari-jari efektif $r_{\text{eff}}$:

$$I \alpha = T r_{\text{eff}} \tag{2}$$

Dengan syarat tanpa slip antara tali dan poros:

$$a = \alpha r_{\text{eff}} \tag{3}$$

### 3.2 Pemodelan Momen Inersia Komposit
Yoyo dimodelkan sebagai gabungan tiga komponen simetris terhadap sumbu poros ($r_a = d_a / 2$):

| Komponen | Pendekatan Bentuk Geometri | Persamaan Momen Inersia |
| :--- | :--- | :--- |
| Poros | Silinder pejal berjari-jari $r_a$, panjang $L_a$, massa $m_a = \rho_a \pi r_a^2 L_a$ | $I_a = \frac{1}{2} m_a r_a^2 \tag{4}$ |
| Dua cakram sisi | Cakram berlubang ($r_{\text{dalam}} = r_a$, $r_{\text{luar}} = R$), $m_f = \frac{m - m_a - m_r}{2}$ | $I_f = \frac{1}{2} m_f \left(r_a^2 + R^2\right) \tag{5}$ |
| Massa tambahan | Cincin tipis pada jari-jari rata-rata $R_r$, massa $m_r$ | $I_r = m_r R_r^2 \tag{6}$ |

Momen inersia total yoyo dan koefisien distribusi massa $\kappa$ didefinisikan sebagai:

$$I = I_a + 2I_f + I_r, \qquad \kappa = \frac{I}{m R^2} \tag{7}$$

### 3.3 Konfigurasi A: Model Ideal ($r_{\text{eff}}$ Konstan, Tanpa Rugi Energi)
Untuk satu lapis lilitan dengan diameter tali $d_s$, jari-jari efektif konstan didekati sebagai:

$$r_{\text{eff},0} = r_a + \frac{d_s}{2} \tag{8}$$

Menggabungkan Persamaan (1)–(3) menghasilkan percepatan translasi, percepatan angular, waktu gerak menempuh jarak $h$ dari keadaan diam, tegangan tali, dan fraksi energi rotasi:

$$a = \frac{g}{1 + \dfrac{I}{m r_{\text{eff}}^2}}, \qquad \alpha = \frac{a}{r_{\text{eff}}} \tag{9}$$

$$t_{\text{ideal}} = \sqrt{\frac{2h}{a}} = \sqrt{\frac{2h}{g}\left(1 + \frac{I}{m r_{\text{eff}}^2}\right)} \tag{10}$$

$$T = m g \left(\frac{I}{I + m r_{\text{eff}}^2}\right), \qquad \frac{E_{\text{rot}}}{E_{\text{kin}}} = \frac{I}{I + m r_{\text{eff}}^2} \tag{11}$$

Pembalikan Persamaan (10) menghasilkan nilai momen inersia eksperimen dari waktu tempuh terukur $t_{\text{exp}}$:

$$I_{\text{exp}} = m r_{\text{eff}}^2 \left(\frac{g t_{\text{exp}}^2}{2h} - 1\right) \tag{12}$$

### 3.4 Konfigurasi B: Jari-Jari Efektif Variabel akibat Lilitan Tali
Ketika tali sepanjang $L_s$ melilit pada poros berlebar $L_a$ dengan faktor kepadatan lilitan $\varphi$ ($0 < \varphi \le 1$), sisa panjang tali $(L_s - y)$ membentuk lapisan lilitan berjari-jari luar $r_w(y)$ yang mengecil saat yoyo turun:

$$r_w(y) = \sqrt{r_a^2 + \frac{d_s^2 (L_s - y)}{4 \varphi L_a}}, \qquad r_{\text{eff}}(y) = r_w(y) + \frac{d_s}{2} \tag{13}$$

### 3.5 Konfigurasi C: Model Lengkap (Gesekan Viskos Poros dan Hambatan Udara)
Hambatan udara pada cakram dengan luas frontal $A_f$, koefisien hambat $C_d$, dan massa jenis udara $\rho_u$, serta torsi gesekan viskos poros $\tau_f = b \omega$, dimasukkan ke persamaan gerak diferensial nonlinier (dengan $\dot{y} = v$ dan hubungan tanpa slip $\omega = v / r_{\text{eff}}(y)$ menggunakan formulasi Euler–Lagrange agar kekekalan energi tetap konsisten ketika $r_{\text{eff}}(y)$ berubah):

$$F_d = \frac{1}{2} \rho_u C_d A_f v^2 \tag{14}$$

$$\left(m + \frac{I}{r_{\text{eff}}(y)^2}\right) \dot{v} = m g - F_d - \frac{b\, v}{r_{\text{eff}}(y)^2} + \frac{I v^2}{r_{\text{eff}}(y)^3}\frac{dr_{\text{eff}}}{dy} \tag{15}$$

$$\alpha = \frac{\dot{v}}{r_{\text{eff}}(y)}, \qquad T = m(g - \dot{v}) - F_d \tag{16}$$

Kebenaran integrator numerik diverifikasi menggunakan uji kekekalan energi relatif $\varepsilon_E$:

$$W_{\text{loss}} = \int_0^t \left(F_d v + b \omega^2\right) d\tau, \qquad \varepsilon_E = \frac{\left| m g y - \left(\frac{1}{2}m v^2 + \frac{1}{2}I\omega^2 + W_{\text{loss}}\right) \right|}{m g y} \tag{17}$$

---

## Tahap 4: Perancangan Metode Eksperimen dan Alat Pengukuran

### 4.1 Perangkat Mekanik dan Alat Ukur
1. **Rangka Penahan Vertikal (Rig Uji):** Tiang penyangga kokoh setinggi $> 1{,}2\text{ m}$ dengan mekanisme penjepit pelepas awal di puncak dan peredam busa di dasar agar yoyo dilepas vertikal tanpa dorongan awal (*initial push*).
2. **Alat Ukur Geometri & Massa:** Jangka sorong (ketelitian $0{,}02\text{ mm}$), mikrometer sekrup ($0{,}01\text{ mm}$), dan neraca digital ($0{,}01\text{ g}$).
3. **Set Poros & Distribusi Massa Modular:** Empat silinder poros berdiameter $d_a \in \{6, 8, 10, 12\}\text{ mm}$ yang dapat dibongkar-pasang pada dua cakram sisi, ditambah cincin pemberat ($m_r$) yang posisinya dapat dipindah atau dilepas sambil menjaga massa total $m$ tetap konstan melalui penyesuaian massa cakram ($m_f$).

### 4.2 Rancangan Variasi Faktorial
| Faktor | Level Uji | Keterangan |
| :--- | :--- | :--- |
| Diameter poros ($d_a$) | $6;\ 8;\ 10;\ 12\text{ mm}$ | 4 level; $m$ total dijaga sama |
| Distribusi massa ($M_1$) | $R_r \approx 0{,}4\,R$ | Massa tambahan dekat poros |
| Distribusi massa ($M_2$) | $m_r = 0$ | Massa merata pada cakram sisi |
| Distribusi massa ($M_3$) | $R_r \approx 0{,}9\,R$ | Massa tambahan di tepi luar cakram |
| Tinggi jatuh ($h$) | $1{,}0\text{ m}$ (utama); $0{,}5\text{ m}$ & $0{,}75\text{ m}$ | Uji konsistensi jarak tempuh |
| Pengulangan ($n$) | $10$ kali per kombinasi | Total $12 \times 10 = 120$ pengambilan data utama |

---

## Tahap 5: Akuisisi Data Eksperimen Menggunakan Arduino dan Sensor

Sebagai pengganti metode pembacaan frame video manual (resolusi $16{,}7\text{ ms}$ pada 60 fps), proyek ini memanfaatkan **Arduino Uno/Nano** dengan sistem multi-sensor untuk mendapatkan waktu tempuh beresolusi mikrodetik dan profil lintasan $y(t)$ secara otomatis ke komputer melalui komunikasi Serial USB (`115200 baud`).

### 5.1 Arsitektur Perangkat Keras & Pinout Arduino
1. **Photogate IR 1 (Start Gate, Pin `D2` — External Interrupt `INT0`):** Dipasang tepat di posisi awal pelepasan ($y = 0$). Saat yoyo mulai turun dan melepaskan halangan berkas IR (atau *limit switch* pelepas), interupsi perangkat keras mencatat `t_start = micros()`.
2. **Photogate IR 2 (Stop Gate, Pin `D3` — External Interrupt `INT1`):** Dipasang tepat pada ketinggian target $y = h$ (misalnya $1{,}000\text{ m}$ di bawah posisi pusat awal). Saat tepi/pusat yoyo memotong berkas IR bawah, interupsi mencatat `t_stop = micros()` sehingga $t_{\text{exp}} = (t_{\text{stop}} - t_{\text{start}}) \times 10^{-6}\text{ s}$ dengan resolusi $\sim 4\ \mu\text{s}$ (kesalahan kuantisasian jauh di bawah $1\text{ ms}$).
3. **Sensor Jarak Ultrasonik `HC-SR04` (`Trig D9`, `Echo D10`) atau Laser ToF `VL53L0X` (`I2C: A4/SDA, A5/SCL`):** Dipasang di bagian atas menghadap ke bawah sejajar bidang cakram yoyo (dengan pelat reflektor datar kecil atau target cakram) untuk mencuplik jarak $y(t)$ setiap $\sim 20\text{–}30\text{ ms}$ selama jatuh guna menghitung RMSE kurva posisi.
4. **Sensor Optik `TCRT5000` (`Pin D4`, Opsional):** Dipasang menghadap garis marka kontras pada cakram yoyo untuk memvalidasi hubungan kinematis putaran $\omega = v / r_{\text{eff}}$.

### 5.2 Skema Alur Akuisisi (`yoyo_sensor_logger.ino` $\rightarrow$ `arduino_logger.py`)
- Arduino menunggu perintah mulai (`START,<kombinasi>,<trial>`) atau tombol fisik (`D7`), menunggu pemicu Photogate 1, lalu mengirimkan paket streaming CSV:
  - Baris sampel posisi: `SAMPLE,<trial_id>,<t_ms>,<y_m>,<pulses>`
  - Baris ringkasan akhir lintasan: `DONE,<trial_id>,<t_total_s>,<h_m>,<pulses_total>`
- Skrip Python `arduino_logger.py` mendengarkan port serial, memvalidasi format CSV, dan menyimpannya ke folder `data/`.

---

## Tahap 6: Pengolahan Data Menggunakan Python

Seluruh data mentah dari serial Arduino diolah secara otomatis oleh skrip `python/olah_data.py`:
1. Membaca berkas CSV hasil pencatatan Arduino per kombinasi $(d_a, M_k)$ dan pengulangan ke-$1 \dots 10$.
2. Menghitung rata-rata waktu tempuh $\bar{t}_{\text{exp}}$, simpangan baku sampel $s_t$, serta menyaring outlier (jika terjadi slip/sentuhan tali pada rangka).
3. Menghitung momen inersia eksperimen $I_{\text{exp}}$ (Persamaan 12), percepatan rata-rata $a_{\text{exp}} = 2h/\bar{t}_{\text{exp}}^2$, dan percepatan angular rata-rata $\alpha_{\text{exp}} = a_{\text{exp}} / r_{\text{eff}}$.
4. Mengekspor ringkasan tabel hasil olahan ke format `.csv` di folder `output/`.

---

## Tahap 7: Pembuatan Simulasi dan Grafik

Simulasi numerik dan visualisasi diimplementasikan dalam tiga komponen di folder proyek:
1. **Mesin Simulasi (`python/physics_model.py`):** Menyelesaikan Persamaan (15) untuk Konfigurasi A, B, dan C menggunakan metode Runge-Kutta orde 4 (RK4) langkah halus ($\Delta t = 0{,}5\text{ ms}$) dengan interpolasi kejadian tepat saat $y = h$ (dan otomatis mendukung `scipy.integrate.solve_ivp` jika tersedia).
2. **Antarmuka GUI (`python/gui.py`):** Aplikasi desktop berbasis **Tkinter** agar pengguna dapat memvariasikan $m, R, d_a, L_a, d_s, L_s, h, b, C_d$, dan tipe distribusi massa ($M_1, M_2, M_3$) secara interaktif, membandingkan kurva $y(t)$, $v(t)$, $\omega(t)$, dan $r_{\text{eff}}(y)$, serta mengekspor CSV.
3. **Pembuat Grafik (`python/generate_plots.py` & `gnuplot/plot_yoyo.gp`):** Menghasilkan grafik vektor `.svg` dan dashboard `.html` interaktif yang memplot:
   - Momen inersia $I$ terhadap diameter poros $d_a$ ($M_1, M_2, M_3$)
   - Percepatan angular $\alpha$ terhadap diameter poros $d_a$
   - Waktu gerak $t$ terhadap diameter poros $d_a$ (perbandingan Teori/Konfigurasi A, Simulasi B, Simulasi C, dan Eksperimen beserta *error bar*)
   - Kurva posisi $y(t)$ dan $r_{\text{eff}}(y)$ untuk uji kesesuaian model.

---

## Tahap 8: Perhitungan Ketidakpastian Pengukuran

Mengacu pada *Guide to the Expression of Uncertainty in Measurement* (GUM) [4], ketidakpastian baku gabungan dihitung dalam `python/uncertainty.py`:

1. **Ketidakpastian Tipe A** dari $n$ pengulangan (untuk waktu tempuh $t_{\text{exp}}$):
   $$u_A(t) = \frac{s_t}{\sqrt{n}}, \qquad s_t = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n} (t_i - \bar{t})^2} \tag{18}$$
2. **Ketidakpastian Tipe B** dari resolusi alat ukur:
   - Alat digital (neraca, timer mikrodetik Arduino): $u_B = \frac{\Delta_{\text{res}}}{\sqrt{12}}$ (atau batas spesifikasi $\frac{\Delta_{\text{spes}}}{\sqrt{3}}$).
   - Alat skala analog/mistar/jangka sorong: $u_B = \frac{\text{nst}/2}{\sqrt{3}}$.
3. **Ketidakpastian Baku Gabungan** untuk tiap besaran ukur $x_i \in \{m, d_a, d_s, h, t_{\text{exp}}\}$:
   $$u(x_i) = \sqrt{u_A^2(x_i) + u_B^2(x_i)} \tag{19}$$
4. **Perambatan Ketidakpastian** ke momen inersia eksperimen $I_{\text{exp}} = f(m, r_{\text{eff}}, h, t)$ dan momen inersia teoritis $I_{\text{teori}}$ dihitung menggunakan turunan parsial numerik beda hingga pusat:
   $$u^2(I_{\text{exp}}) = \sum_{i} \left(\frac{\partial I_{\text{exp}}}{\partial x_i}\right)^2 u^2(x_i) \tag{20}$$

Karena $t$ berpangkat dua pada Persamaan (12), kontribusi ketidakpastian waktu terhadap $u(I_{\text{exp}})$ memiliki faktor pengali ganda ($2 \frac{\Delta t}{t}$), sehingga penggunaan interupsi Arduino beresolusi mikrodetik secara drastis menekan $u_B(t)$ dibandingkan perekaman video 60 fps.

---

## Tahap 9: Perbandingan Hasil Teori, Simulasi, dan Eksperimen

Evaluasi kesesuaian dilakukan pada lima skenario uji menggunakan metrik kuantitatif berikut:

1. **Galat Relatif Waktu Gerak & Momen Inersia:**
   $$\varepsilon_t = \frac{|t_{\text{sim}} - t_{\text{exp}}|}{t_{\text{exp}}} \times 100\%, \qquad \varepsilon_I = \frac{|I_{\text{exp}} - I_{\text{teori}}|}{I_{\text{teori}}} \times 100\% \tag{21}$$
2. **RMSE Kurva Posisi $y(t)$:**
   $$\text{RMSE} = \sqrt{\frac{1}{N} \sum_{j=1}^{N} \left(y_{\text{sim},j} - y_{\text{exp},j}\right)^2} \tag{22}$$
3. **Sensitivitas Parameter terhadap Waktu Gerak:**
   $$S_x = \frac{\partial t}{\partial x}\frac{x}{t} \approx \frac{\Delta t / t}{\Delta x / x} \tag{23}$$
4. **Uji Konsistensi Ketidakpastian:** Selisih $|I_{\text{exp}} - I_{\text{teori}}|$ dibandingkan dengan $2\,u(I_{\text{exp}})$ (tingkat kepercayaan $\approx 95\%$) untuk memastikan apakah perbedaan berasal dari keterbatasan model ideal atau penyimpangan pengukuran.

> **Catatan Status Data:** Pipeline simulasi di folder `python/` telah dieksekusi untuk memetakan seluruh 12 kombinasi ($4 \times 3$) pada Konfigurasi A, B, dan C serta memverifikasi modul pengolahan data menggunakan dataset uji terkalibrasi (`data/sample_eksperimen_arduino.csv`). Saat pengambilan data laboratorium menggunakan perangkat Arduino selesai dilakukan, cukup ganti berkas input CSV pada `olah_data.py` untuk memperbarui seluruh tabel perbandingan dan grafik secara otomatis.

---

## Daftar Pustaka
[1] H. L. Jin and M. Zackenhouse, “Yoyo Dynamics: Sequence of Collisions Captured by a Restitution Effect,” *Journal of Dynamic Systems, Measurement, and Control*, vol. 124, no. 3, pp. 390–397, 2002. DOI: `10.1115/1.1485750`.  
[2] D. Kleppner and R. Kolenkow, *An Introduction to Mechanics*, 2nd ed. Cambridge: Cambridge University Press, 2014.  
[3] I. Salinas, M. Monteiro, A. C. Martí, and J. A. Monsoriu, “Analyzing the Dynamics of a Yo-Yo Using a Smartphone Gyroscope Sensor,” *The Physics Teacher*, vol. 58, no. 8, pp. 569–571, 2020. DOI: `10.1119/10.0002379`.  
[4] BIPM, IEC, IFCC, ILAC, ISO, IUPAC, IUPAP, and OIML, *Evaluation of measurement data — Guide to the expression of uncertainty in measurement (GUM)*, JCGM 100:2008, 2008.  
[5] T. Eadkhong, R. Rajsadorn, P. Jannual, and S. Danworaphong, “Rotational Dynamics with Tracker,” *European Journal of Physics*, vol. 33, p. 615, 2012. DOI: `10.1088/0143-0807/33/3/615`.  
[6] C. R. Harris *et al.*, “Array Programming with NumPy,” *Nature*, vol. 585, pp. 357–362, 2020. DOI: `10.1038/s41586-020-2649-2`.  
[7] P. Virtanen *et al.*, “SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python,” *Nature Methods*, vol. 17, no. 3, pp. 261–272, 2020. DOI: `10.1038/s41592-019-0686-2`.  
[8] Arduino AG, *Arduino Language Reference & Hardware Interrupts (`attachInterrupt`, `micros`)*. [Online]. Available: `https://www.arduino.cc/reference/en/`.
