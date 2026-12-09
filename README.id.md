<div align="right">

[English](README.md) · **Bahasa Indonesia**

</div>

# Parkirin: parkir otomatis dengan pengenalan pelat nomor dan kapasitas langsung

[![MQTT](https://img.shields.io/badge/MQTT-660066?style=flat-square&logo=mqtt&logoColor=white)](#tech-stack)
[![ESP32](https://img.shields.io/badge/ESP32-E7352C?style=flat-square&logo=espressif&logoColor=white)](#tech-stack)
[![Go](https://img.shields.io/badge/Go-00ADD8?style=flat-square&logo=go&logoColor=white)](#tech-stack)
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](#tech-stack)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)](#tech-stack)
[![SvelteKit](https://img.shields.io/badge/SvelteKit-FF3E00?style=flat-square&logo=svelte&logoColor=white)](#tech-stack)

Parkirin membaca pelat nomor di gerbang masuk dan keluar, menghitung tarif, dan menampilkan sisa kapasitas lahan secara langsung. Kamera di gerbang menangkap kendaraan, worker tepi mendeteksi dan membaca pelat, lalu server mencatat masuk atau keluar dan memerintahkan palang untuk terbuka. Bila pembacaan meragukan, petugas mengoreksinya di layar, dan palang tidak pernah terbuka sendiri untuk pembacaan seperti itu. Dasbor menampilkan kapasitas, pendapatan, dan riwayat kendaraan. Disusun sebagai objek skripsi visi komputer dan IoT yang utuh, sehingga setiap tahap bisa diukur dan dipertahankan.

**Bentuk produk:** perangkat gerbang (kamera, perangkat tepi, pengendali palang ESP32), layanan data Go, dasbor web SvelteKit untuk manajer dan petugas, serta paket dokumentasi skripsi.

## Daftar isi

- [Latar belakang](#latar-belakang)
- [Peran dan hak akses](#peran-dan-hak-akses)
- [Fitur](#fitur)
- [Manfaat](#manfaat)
- [Referensi desain](#referensi-desain)
- [Arsitektur](#arsitektur)
- [Tech stack](#tech-stack)
- [Model data](#model-data)
- [Alur utama](#alur-utama)
- [Keamanan dan keandalan](#keamanan-dan-keandalan)
- [Pengujian](#pengujian)
- [Fase pengembangan](#fase-pengembangan)
- [Penyesuaian](#penyesuaian)
- [Status](#status)
- [Memulai](#memulai)
- [Penulis](#penulis)

## Latar belakang

Parkir manual memakai karcis kertas: antrean panjang, karcis hilang, dan kebocoran pendapatan yang sulit dilacak. Pengelola tidak tahu berapa slot yang terisi, dan rekap petugas di akhir giliran tidak bisa dicocokkan dengan apa pun. Mahasiswa juga butuh proyek yang menggabungkan visi komputer, perangkat keras, dan basis data dengan pengujian nyata yang bisa diulang.

Pembacaan pelat bisa diukur dengan jelas: akurasi per kondisi cahaya, jarak, dan sudut, serta galat per karakter. Gabungan model, perangkat gerbang, dan aturan tarif memberi bahan skripsi yang luas, dan sistem yang sama berguna bagi pemilik lahan parkir sungguhan.

## Peran dan hak akses

Satu pemesan per instalasi, bukan multi-tenant. Peran adalah kontrol akses di dalam satu usaha parkir dan ditegakkan di server. Menyembunyikan menu di dasbor tidak pernah menjadi kontrolnya.

| Peran | Siapa | Boleh | Tidak boleh |
| --- | --- | --- | --- |
| **Admin** | Pemilik atau orang teknis lahan parkir | Semuanya: tarif, area dan slot, perangkat beserta kuncinya, pengguna, ambang, masa simpan, cadangan, melihat log audit | Menghapus atau mengubah log audit |
| **Manajer** | Pengelola lahan | Melihat kapasitas langsung, semua kunjungan, laporan pendapatan dan jam sibuk, mengelola langganan, menyetujui pembebasan tarif dan kasus karcis hilang, meninjau koreksi pelat dan pembukaan manual, ekspor | Mengubah tarif atau ambang, mengelola pengguna dan perangkat |
| **Petugas gerbang** | Staf di pos gerbang | Melihat antrean koreksi, mengoreksi pelat dengan alasan, mengonfirmasi ketidakcocokan, menerima tunai, menerbitkan karcis hilang atau karcis darurat, membuka palang manual dengan catatan, menutup giliran sendiri | Melihat laporan pendapatan, mengubah tarif, melihat giliran petugas lain, mengubah langganan |
| **Perangkat** (akun layanan) | Worker tepi dan ESP32 satu gerbang | Mengirim kejadian gerbang, menerima perintah palang untuk gerbangnya sendiri, mengirim detak | Membaca data dasbor, mengirim perintah ke gerbang lain |
| **Pengemudi** (tanpa login) | Siapa pun yang masuk atau keluar | Menerima struk cetak atau karcis QR | Mengakses sistem |

Tindakan sensitif (pembukaan palang manual, koreksi pelat, pembebasan tarif, penyelesaian karcis hilang, perubahan langganan) wajib disertai alasan dan selalu masuk log audit dengan siapa, apa, mengapa, dan kapan.

## Fitur

**Gerbang dan pengenalan**
- Deteksi kehadiran kendaraan (loop atau pemicu kamera), lokalisasi pelat, dan pembacaan karakter dengan skor keyakinan per karakter dan per pelat.
- Keyakinan pelat adalah keyakinan karakter terendah, sehingga satu karakter yang meragukan menahan pelat. Pembacaan di bawah ambang masuk ke antrean koreksi petugas; palang tidak terbuka otomatis.
- Beberapa bingkai per kendaraan dibaca lalu diambil suara terbanyak; bingkai terbaik disimpan sebagai bukti.
- Normalisasi pelat (spasi, huruf O dan angka 0, I dan 1, kode wilayah, huruf belakang) agar pelat yang sama tetap cocok apa pun cara membacanya; koreksi yang memperbaiki salah baca berulang bisa ditambahkan ke daftar kekeliruan umum.
- Pelat masuk dan keluar dicocokkan; bila tidak cocok atau tidak ada kunjungan terbuka yang sesuai, kendaraan ditandai untuk petugas, dan palang menunggu.
- Kendaraan kedua yang menyusul lewat palang terbuka dideteksi oleh sensor kehadiran dan memunculkan peringatan, bukan keluar gratis secara diam-diam.
- Anti-passback: pelat yang sudah di dalam tidak bisa masuk lagi sampai ia keluar atau petugas menyelesaikan kunjungan sebelumnya.
- Mode darurat saat kamera, perangkat tepi, atau jaringan gagal: karcis QR dicetak, dan palang bisa dibuka manual dengan catatan wajib. Kejadiannya antre dan direkonsiliasi saat layanan pulih.

**Tarif dan transaksi**
- Tarif per jam dengan tarif jam pertama, batas maksimum harian, dan tarif berbeda untuk roda dua dan roda empat; pembulatan ke jam yang dimulai menurut kebijakan, dengan masa bebas awal opsional.
- Langganan bulanan: pelat terdaftar (atau beberapa pelat untuk satu pelanggan) masuk dan keluar tanpa biaya; langganan yang habis kembali ke tarif biasa, dan tarif dihitung dari awal kunjungan.
- Pembayaran tunai dan QRIS lewat adaptor; notifikasi QRIS diverifikasi tanda tangannya dan idempoten, dan QRIS yang tertunda bisa dialihkan ke tunai oleh petugas.
- Karcis hilang dan pelat tak terbaca: tarif tetap atau maksimum harian menurut kebijakan, dengan persetujuan manajer untuk pembebasan dan catatan identitas.
- Menginap dan menetap berhari-hari ditandai saat melewati batas menetap; manajer yang memutuskan, sistem tidak menderek atau mendenda sendiri.
- Struk bisa dicetak atau ditampilkan sebagai QR; cetak ulang ditandai sebagai salinan.
- Jendela keluar gratis (misalnya pengemudi yang berbalik dalam beberapa menit), diatur per lahan.

**Kapasitas dan pemantauan**
- Jumlah slot terisi dan tersisa per area dari catatan masuk dan keluar, dengan koreksi manual (dan alasan) bila hitungan fisik berbeda.
- Papan kapasitas di gerbang dan di dasbor, diperbarui langsung; status "penuh" yang opsional menghentikan penerbitan karcis masuk.
- Bagian khusus pelanggan langganan, sehingga kapasitas umum dan kapasitas langganan dihitung terpisah.
- Peringatan: kapasitas hampir penuh, palang macet terbuka atau tertutup, kamera mati, perangkat yang melewatkan detak, dan keluar tanpa catatan masuk.

**Pelaporan**
- Pendapatan per hari, jam, jenis kendaraan, dan metode bayar; jumlah kendaraan dan laporan jam sibuk; rata-rata lama parkir; ekspor CSV dan PDF.
- Rekonsiliasi kas petugas per giliran: tunai yang diharapkan dari kunjungan dibandingkan tunai yang dihitung, selisihnya dicatat.
- Log audit semua pembukaan manual, koreksi pelat, pembebasan, dan perubahan konfigurasi, disaring per pengguna, tindakan, dan tanggal.

**Administrasi**
- Pendaftaran perangkat tiap gerbang dengan kunci sendiri yang bisa dicabut; perangkat yang dicabut ditolak pada pesan berikutnya.
- Kebijakan masa simpan foto: foto bukti dihapus setelah sekian hari kecuali terkait sengketa yang masih terbuka.
- Cadangan harian dengan retensi dan pemulihan yang terdokumentasi.

**Paket dokumentasi skripsi:** protokol uji akurasi (siang, malam, hujan, sudut, jarak, pelat kotor dan bengkok), tabel galat karakter, latensi gerbang dari deteksi sampai perintah palang, perbandingan dua jalur pembacaan, dan skema rangkaian palang.

## Manfaat

**Bagi mahasiswa (penulis skripsi):** sistem utuh dari kamera sampai laporan, dengan uji akurasi yang bisa dipertahankan dan diulang.

**Bagi pemilik lahan:** kebocoran pendapatan dari karcis hilang atau dipakai ulang tertutup, kapasitas dan pendapatan diketahui langsung, dan setiap penggantian manual meninggalkan jejak.

**Bagi pengemudi:** masuk dan keluar lebih cepat tanpa karcis kertas, dan ada jalan keluar yang jelas bila kamera tidak bisa membaca pelat.

## Referensi desain

Mengikuti dua gambar. Pertama `../../refrensi-design/web/dashboard/dashboard-auto-ultimate-car-rental.png`: tata letak putih bersih dengan sidebar ikon dan teks (Home, Vehicles, Notes, Favourites, Recents, Notifications, Chat), panel filter di samping dengan chip opsi (Any, Per day, Per hour), sakelar "Available now only", histogram rentang harga dengan dua pegangan, kotak centang jenis kendaraan, dan kartu kendaraan dengan foto dan harga per jam di kanan bawah. Kedua `../../refrensi-design/web/dashboard/dashboard-confidency-order-queue.png`: deretan kartu "Quick Stats" dengan angka besar dan delta hijau dan merah, tab status di atas tabel (All, Unfulfilled, Processing, Fulfilled, Refunded, On Hold), tabel dengan chip status berwarna, kolom cari, dan paginasi. Yang dipinjam: panel filter dan kartu dari gambar pertama untuk daftar area dan slot; deretan Quick Stats dan tabel bertab status dari gambar kedua untuk transaksi (Berjalan, Selesai, Perlu koreksi, Batal); sidebar kiri berkelompok. Acuan gaya, bukan salinan.

## Arsitektur

```mermaid
flowchart LR
    A["Kamera"] --> B["Worker tepi (Python)<br/>deteksi + OCR"]
    B -- "MQTT: kejadian gerbang" --> C["Broker"] --> D["Backend Go"] --> E[("PostgreSQL")]
    B -. "pelat meragukan" .-> F["Antrean koreksi petugas"]
    D --> F
    D --> G["Dasbor SvelteKit"]
    D --> H["Adaptor QRIS"]
    D -- "MQTT: perintah palang" --> I["ESP32"] --> J["Palang"]
```

## Tech stack

Pembacaan pelat harus cepat di gerbang dan tetap jalan bila internet putus, jadi inferensi berjalan di perangkat tepi. Dasbor dipakai di komputer manajer.

| Lapisan | Teknologi | Alasan |
| --- | --- | --- |
| Perangkat tepi | Raspberry Pi 5 dengan kamera, dengan atau tanpa Hailo | Cukup untuk model kecil dan mudah dibeli. |
| Worker tepi | Python | Pustaka visi dan OCR ada di Python; worker hanya membaca dan memutuskan awal, aturan dipegang server. |
| Deteksi pelat | YOLOv8n yang dilatih ulang | Cepat dan ringan di perangkat tepi. |
| Pembacaan karakter | PaddleOCR, dengan CRNN buatan sendiri sebagai pembanding | Dua jalur memberi bahan perbandingan untuk skripsi. |
| Palang | ESP32 dengan servo atau relai, perintah lewat MQTT | Pengaman fisik tetap jalan sendiri bila server mati. |
| Pesan | Broker MQTT | Pengiriman ringan dan andal, dengan pesan last-will yang membuka perangkat mati. |
| Backend | Go | Layanan kecil dan stabil untuk kejadian gerbang dan tarif. |
| Database | PostgreSQL, satu database per pemesan | Transaksi dan riwayat. Bukan multi-tenant. |
| Dasbor | SvelteKit | Papan kapasitas langsung dengan sedikit kode klien. |
| Pembayaran | QRIS lewat adaptor | Bisa dimatikan lewat konfigurasi. |

## Model data

Area, Slot, Gerbang, Kamera, Perangkat, Kendaraan, Pelat, KandidatPelat, Kunjungan, Tarif, Langganan, Pembayaran, Giliran, KoreksiPelat, KejadianPalang, Peringatan, LogAudit.

## Alur utama

- **Masuk:** pemicu kehadiran, ambil bingkai, baca pelat, ambil suara terbanyak; bila yakin, catat kunjungan dan kirim perintah buka; bila meragukan, masuk antrean petugas. Kunjungan berstatus `masuk`, `berjalan`, `menunggu bayar`, `selesai`, dengan cabang `tidak cocok` (diperiksa petugas) dan `batal`.
- **Keluar:** tangkap, baca, cocokkan dengan kunjungan terbuka, hitung tarif, terima pembayaran (atau tiket langganan), buka palang, tutup kunjungan.
- **Koreksi:** petugas melihat foto dan teks kandidat, mengetik pelat yang benar beserta alasan, dan koreksi dicatat; hasil bacaan awal disimpan untuk laporan akurasi.
- **Darurat:** perangkat menandai dirinya luring, karcis QR diterbitkan, pembukaan manual dicatat, dan antrean direkonsiliasi saat kembali; yang tidak cocok diserahkan ke manajer.
- **Palang:** perintah berstatus `terkirim`, `diakui` ESP32, `terbuka`, `tertutup`; tanpa pengakuan muncul peringatan.

## Keamanan dan keandalan

- Otorisasi diperiksa di server untuk setiap permintaan; peran berasal dari server, bukan dari dasbor.
- Palang tidak pernah terbuka dari pembacaan di bawah ambang tanpa petugas.
- Perintah palang diautentikasi per gerbang, dan pengaman fisik (sensor menahan lengan yang menutup) tidak bergantung pada server.
- Topik MQTT dibatasi per perangkat, dengan kunci per gerbang yang bisa dicabut.
- Uang disimpan sebagai bilangan bulat rupiah; hitungan tarif adalah fungsi murni yang dijaga tes batas.
- Foto kendaraan disimpan terbatas waktu dan hanya dilihat peran berwenang; pelat adalah data pribadi dan tidak dikirim ke layanan AI pihak ketiga.
- Kejadian gerbang idempoten menurut id kejadian, sehingga percobaan ulang setelah jaringan putus tidak membuat kunjungan kedua.
- Cadangan harian terenkripsi dengan retensi, dan pemulihan yang benar-benar diuji.

## Pengujian

- Akurasi pembacaan pelat per kondisi (siang, malam, hujan, miring, kotor) dengan tabel galat per karakter.
- Tes unit aturan tarif di batas jam dan hari, tarif jam pertama, maksimum harian, masa bebas, langganan, dan karcis hilang.
- Tes konkurensi dua kendaraan hampir bersamaan di gerbang, dan tes anti-passback.
- Tes kegagalan: kamera mati, jaringan putus di tengah kunjungan, palang macet, kejadian gerbang ganda.
- Jumlah slot cocok dengan catatan masuk dan keluar setelah urutan kejadian dan koreksi apa pun.
- Tes hak akses setiap peran terhadap setiap endpoint sensitif.

## Fase pengembangan

1. Deteksi dan pembacaan pelat pada foto diam dengan evaluasi akurasi.
2. Satu gerbang dengan palang, catatan masuk dan keluar, serta tarif.
3. Antrean koreksi, mode darurat, dan pembayaran.
4. Kapasitas langsung, langganan, dan laporan.

## Penyesuaian

Tarif, jumlah area dan slot, ambang keyakinan pelat, batas menetap, masa bebas dan jendela keluar gratis, masa simpan foto, nama, logo, dan warna, lewat konfigurasi. Satu pemesan per instalasi, bukan multi-tenant.

## Status

Kerangka proyek sudah terpasang dan teruji: layanan Go (`backend/`) dengan endpoint kesehatan, dasbor SvelteKit (`dashboard/`), dan worker tepi Python (`edge-worker/`) dengan fungsi keputusan keyakinan pelat, semuanya dengan tes awal yang lulus dan CI. Model pelat (YOLO atau OCR) belum diunduh atau dilatih, belum ada skema database, sambungan MQTT, maupun perangkat keras, dan belum ada satu pun fitur di atas yang diimplementasikan.

## Memulai

### Prasyarat

- Go 1.27+
- Node.js 24+ dan npm
- Python 3.11+ (worker awal tidak butuh paket tambahan)

### 1. Backend (API)

```bash
cd backend
go vet ./...
go test ./...
go run ./cmd/server          # http://localhost:8080  (cek kesehatan: /healthz)
```

Konfigurasi dibaca dari variabel lingkungan; lihat `.env.example`.

### 2. Dasbor

```bash
cd dashboard
npm install
npm run dev                  # http://localhost:5173
```

### 3. Worker tepi

```bash
cd edge-worker
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

### Tes

```bash
cd backend && go vet ./... && go test ./...
cd dashboard && npm run check && npm test && npm run build
cd edge-worker && PYTHONPATH=src python3 -m unittest discover -s tests
```

### Penerapan

Kontainerisasi dibuat manual di VPS dan bukan bagian repositori ini.

## Penulis

**Rizky Eka Haryadi**  
[GitHub](https://github.com/Rizky28eka) · [LinkedIn](https://www.linkedin.com/in/rizky28eka/) · [Portfolio](https://heyeka.io)
