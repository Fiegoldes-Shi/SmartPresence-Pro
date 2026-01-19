# SmartPresence Pro

Sistem absensi berbasis pengenalan wajah (Face Recognition) yang dibangun menggunakan Python dan OpenCV. Aplikasi ini dirancang untuk mempermudah proses pencatatan kehadiran mahasiswa dengan metode verifikasi 1:1 (NIM dan Wajah).

Menggunakan antarmuka modern (Dark Mode) berbasis CustomTkinter yang responsif dan memberikan feedback langsung kepada pengguna jika kondisi pencahayaan kurang atau kamera tidak fokus.

## Fitur Utama

* **Verifikasi 1:1:** Sistem mencocokkan wajah secara spesifik dengan NIM yang diinputkan, bukan sekedar menebak identitas dari database (lebih akurat & aman).
* **Registrasi 5 Tahap:** Proses pengambilan data wajah dilakukan dari 5 sudut (Depan, Kiri, Kanan, Atas, Bawah) untuk memastikan model mengenali struktur wajah dengan baik.
* **Deteksi Kualitas Real-time:** Kamera akan memberikan peringatan teks di layar jika gambar terlalu gelap atau *blur* sebelum mengambil foto.
* **Training Otomatis:** Tidak perlu melatih model secara manual. Sistem otomatis melakukan *training* ulang setiap kali ada pendaftaran user baru.
* **Pencegahan Duplikasi:** Sistem akan mengecek apakah NIM sudah terdaftar dan memberikan opsi untuk menimpa data lama atau membatalkan proses.

## Teknologi yang Digunakan

* **Bahasa:** Python
* **Core AI:** OpenCV (Haar Cascade & LBPH Face Recognizer)
* **Interface:** CustomTkinter & Pillow
* **Data Processing:** NumPy

## Screenshot Aplikasi

[Tempat Screenshot Dashboard]

[Tempat Screenshot Saat Scanning]

## Cara Menjalankan

1.  Pastikan Python sudah terinstall di komputer.
2.  Install library yang dibutuhkan dengan perintah:
    ```bash
    pip install -r requirements.txt
    ```
3.  Jalankan script setup (hanya perlu sekali di awal) untuk mengunduh model deteksi wajah:
    ```bash
    python setup_model.py
    ```
4.  Jalankan aplikasi utama:
    ```bash
    python main.py
    ```

## Catatan Penggunaan

* Saat pertama kali dijalankan, buka menu **Registrasi Wajah** terlebih dahulu.
* Pastikan ruangan memiliki pencahayaan yang cukup saat proses registrasi maupun absensi.
* Gunakan tombol **Enter** pada keyboard untuk mempercepat proses interaksi.

---

**Dibuat oleh:** Fiegoldes Shindy - 71220874