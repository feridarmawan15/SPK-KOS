# Sistem Pendukung Keputusan (SPK) Pemilihan Lokasi Kos Mahasiswa Berbasis Web GIS Menggunakan Metode SAW 🌍🎓

Sistem berbasis **Web GIS** yang interaktif dan dinamis untuk membantu mahasiswa di *10 Universitas/PTN* terkemuka di Yogyakarta dalam menentukan rekomendasi lokasi tempat tinggal (Kos-kosan) secara cerdas menggunakan algoritma **SAW (Simple Additive Weighting)**.

## ✨ Fitur Utama
- **Cakupan Yogyakarta**: Pencarian interaktif dengan 10 PTN/PTS dan mapping spasial 150+ kos secara *real-time*.
- **Haversine Distance**: Sistem menghitung jarak *straight-line* (radius) secara instan dari letak kampus menuju properti masing-masing.
- **Auto-Balancing SAW Weights**: Antarmuka *Glassmorphism* modern dengan *slider* kriteria dinamis yang dapat menyelaraskan total bobot *100%* secara otomatis.
- **Rekomendasi Akurat**: Mempertimbangkan dan memeringkat properti (Harga, Jarak, Fasilitas, dan Keamanan) dari prioritas Anda.

## 🛠️ Prasyarat (Requirements)
Pastikan hal berikut sudah ter-install di komputer Anda:
1. **Python** (Versi 3.8 ke atas)
2. **XAMPP** atau server **MySQL** lokal/remote.

## 🚀 Cara Menjalankan Project (Run Local)

**1. Persiapan Database**
- Buka aplikasi **XAMPP Control Panel** dan tekan tombol **Start** pada modul **MySQL**.
- (Pastikan *service* berjalan di default port `3306` tanpa *password* root).

**2. Instalasi Dependensi Python**
Buka Terminal/Command Prompt di dalam root folder proyek ini, lalu install semua *library* yang dibutuhkan:
```bash
pip install -r requirements.txt
```

**3. Inisialisasi Database (Generator Kos Otomatis)**
Proyek ini memakai *auto-population script*. Jalankan perintah ini agar tabel `kos` terbuat ulang di database MySQL `spk_kos` Anda dengan 150+ titik properti secara acak di radius Universitas:
```bash
python models/database.py
```

**4. Menjalankan Server Utama**
Jalankan Flask Backend Server dengan perintah:
```bash
python app.py
```
> Terminal akan menampilkan pesan: `Running on http://127.0.0.1:5000`

**5. Buka di Browser Anda!**
Akses tautan ini di browser kesayangan Anda:
[**http://localhost:5000**](http://localhost:5000)


## 👨‍💻 Kontributor
Dibuat untuk memenuhi Tugas Sistem Pendukung Keputusan.
- @feridarmawan15
