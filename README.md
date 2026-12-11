# Air Quality Spatial Monitoring — DKI Jakarta (2021–2025)

Proyek analisis dan visualisasi data geospasial untuk memantau variasi spasial dan temporal kualitas udara (ISPU) di Provinsi DKI Jakarta menggunakan integrasi **Python**, **GeoPandas**, **Plotly**, dan **Dash**. Disusun sebagai tugas praktikum Bab 12 Mata Kuliah Analisis dan Visualisasi Data.

---

## 1. Tujuan & Pertanyaan Analisis
* **Tujuan:** Memetakan sebaran stasiun pemantau kualitas udara (SPKU), membandingkan konsentrasi partikulat antarwilayah administrasi, menganalisis pola musiman dari waktu ke waktu, serta menyajikan dashboard interaktif untuk mendukung evaluasi kualitas lingkungan perkotaan.
* **Pertanyaan Utama:** Bagaimana variasi konsentrasi polutan udara (khususnya $\text{PM}_{2.5}$ dan $\text{PM}_{10}$) antarwilayah administrasi dan dari waktu ke waktu di DKI Jakarta?

---

## 2. Sumber Data & Catatan Keterbatasan
1. **Data Kualitas Udara (ISPU DKI Jakarta):**
   * **Sumber:** Dinas Lingkungan Hidup (DLH) Provinsi DKI Jakarta (dataset `ispu_dki1.csv` hingga `ispu_dki5.csv` dari Kaggle).
   * **Cakupan:** 5.729 observasi harian bersih pada periode **1 Januari 2021 – 28 Februari 2025** (periode aktif pengukuran $\text{PM}_{2.5}$) dari 5 titik SPKU:
     * `DKI1` — Bundaran HI (Kota Jakarta Pusat)
     * `DKI2` — Kelapa Gading (Kota Jakarta Utara)
     * `DKI3` — Jagakarsa (Kota Jakarta Selatan)
     * `DKI4` — Lubang Buaya (Kota Jakarta Timur)
     * `DKI5` — Kebon Jeruk (Kota Jakarta Barat)
2. **Data Batas Administrasi Wilayah:**
   * **Sumber:** GeoBoundaries (`geoBoundaries-IDN-ADM2.geojson`, difilter 6 wilayah administrasi DKI Jakarta).
   * **Sistem Referensi Koordinat (CRS):** `EPSG:4326` (WGS 84).
3. **Catatan Data Sintetis & Keterbatasan:**
   * Variabel `suhu_sintetis_c` ($^\circ\text{C}$) dan `kelembapan_sintetis_pct` ($\%$) merupakan **data simulasi** berdistribusi normal yang ditambahkan untuk memenuhi spesifikasi parameter multivariat pada modul dan **bukan** hasil pengukuran meteorologi aktual.
   * Kabupaten Administrasi Kepulauan Seribu tidak memiliki stasiun SPKU dalam dataset sehingga tampil bernilai kosong (`NaN`) pada peta *choropleth*.

---

## 3. Struktur Direktori Proyek

```text
air-quality-spatial-monitoring/
├── dashboard/
│   └── app.py                      # Aplikasi dashboard interaktif Dash (3 KPI, filter & 5 grafik)
├── data/
│   ├── raw/                        # Dataset mentah CSV ISPU & GeoJSON batas wilayah
│   │   ├── ispu_dki1.csv ... ispu_dki5.csv
│   │   ├── geoBoundaries-IDN-ADM2.geojson
│   │   └── wilayah_dki.geojson
│   └── processed/                  # Dataset hasil pembersihan & spatial join
│       ├── ispu_jakarta_clean.csv
│       └── hasil_analisis.geojson
├── laporan/
│   ├── laporan_proyek.pdf          # Laporan akhir praktikum
│   └── presentasi.pptx             # Slide presentasi proyek
├── notebooks/
│   ├── preprocessing.ipynb         # Pembersihan data, injeksi koordinat, CRS & spatial join
│   └── analysis.ipynb              # Perhitungan KPI & ekspor 5 visualisasi HTML Plotly
├── output/
│   ├── visualisasi_1.html          # Peta sebaran sensor (scatter_map)
│   ├── visualisasi_2.html          # Peta choropleth wilayah (choropleth_map)
│   ├── visualisasi_3.html          # Tren bulanan konsentrasi PM2.5 (line)
│   ├── visualisasi_4.html          # Distribusi & outlier harian per wilayah (box)
│   └── visualisasi_5.html          # Korelasi PM10 vs PM2.5 (scatter)
├── requirements.txt                # Daftar dependensi library Python
└── README.md                       # Dokumentasi proyek
```

---

## 4. Petunjuk Instalasi & Menjalankan Program

### A. Persiapan Environment
Pastikan Python 3.10+ sudah terinstal, lalu buat dan aktifkan *virtual environment* serta instal seluruh dependensi:

```bash
# 1. Buat dan aktifkan virtual environment (Windows PowerShell)
python -m venv .venv
.venv\Scripts\activate

# 2. Instal seluruh library yang dibutuhkan
pip install -r requirements.txt
```

*(Jika `requirements.txt` belum dibuat, jalankan: `pip install pandas numpy geopandas shapely pyproj "plotly>=5.24" dash matplotlib jupyter`)*

### B. Urutan Eksekusi Pipeline
1. **Preprocessing & Spatial Join:**
   Buka dan jalankan seluruh sel pada `notebooks/preprocessing.ipynb` untuk menghasilkan `data/processed/ispu_jakarta_clean.csv` dan `data/processed/hasil_analisis.geojson`.
2. **Analisis & Ekspor Visualisasi Mandiri:**
   Buka dan jalankan seluruh sel pada `notebooks/analysis.ipynb` untuk mencetak 3 KPI utama dan mengekspor 5 file HTML interaktif ke folder `output/`.
3. **Menjalankan Dashboard Interaktif:**
   Jalankan perintah berikut dari direktori utama proyek:
   ```bash
   python dashboard/app.py
   ```
   Buka browser dan akses alamat **`http://127.0.0.1:8050/`** untuk berinteraksi dengan filter wilayah, filter tahun, kartu KPI, dan kelima visualisasi.

---

## 5. Komponen Dashboard & Visualisasi
* **3 KPI Utama:** Rerata Indeks $\text{PM}_{2.5}$, Rerata Indeks $\text{PM}_{10}$, dan Jumlah Sensor SPKU Aktif.
* **Filter Interaktif:** Dropdown multi-pilih untuk **Wilayah Administrasi** dan **Tahun Observasi** yang memperbarui seluruh komponen dashboard secara *real-time*.
* **5 Visualisasi Plotly:** `scatter_map`, `choropleth_map`, `line` chart tren bulanan, `box` plot distribusi harian, dan `scatter` plot korelasi antarpolutan.