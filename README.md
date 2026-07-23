Filters

Proyek ini merupakan aplikasi Augmented Reality (AR) yang menghasilkan sebuah portal interaktif pada tampilan kamera menggunakan pelacakan tangan (hand tracking) secara real-time. Melalui gerakan tangan yang alami, pengguna dapat berpindah di antara 13 filter visual yang dirender secara langsung di dalam portal, dilengkapi dengan transisi halus dan antarmuka (UI) modern.

Fitur Utama
Pelacakan tangan secara real-time menggunakan MediaPipe Hands.
Portal perspektif yang dibangun secara dinamis berdasarkan posisi ujung jari telunjuk dan ibu jari dari kedua tangan.
Efek Glow dengan animasi denyut pada tepi portal.
Transisi halus (crossfade) saat berpindah antar filter.
13 filter visual yang diterapkan hanya pada area di dalam portal.
HUD Overlay yang menampilkan nama filter, nomor filter, serta umpan balik visual ketika filter berubah.
Sistem histeresis untuk mencegah pergantian filter secara tidak sengaja akibat getaran tangan atau ketidakakuratan pelacakan.
Daftar Filter
Filter	Deskripsi
filtro_grid	Menampilkan grid (garis kisi) di atas gambar asli
filtro_1	Efek duotone berdasarkan tingkat kecerahan gambar
filtro_2	Efek halftone (titik-titik hitam putih)
filtro_3	Efek aberasi kromatik dengan pemisahan kanal RGB
filtro_5	Simulasi kamera termal menggunakan colormap
filtro_6	Efek vintage dengan warna sepia, vignette, dan grain
filtro_blanco	Efek kaca buram (frosted glass)
filtro_rosa	Efek halftone dengan warna merah muda dan magenta
filtro_neon	Deteksi tepi menggunakan Canny dengan efek neon dan glow
filtro_glitch	Efek glitch digital dengan pergeseran gambar dan aberasi warna
filtro_matrix	Efek hujan karakter Matrix berwarna hijau
filtro_pixel	Efek pixelasi (mosaik) menggunakan interpolasi nearest-neighbor
filtro_oil	Efek lukisan cat minyak menggunakan bilateral filter
Kontrol
Tombol / Gestur	Fungsi
Gestur tangan	Mendekatkan jari telunjuk dan ibu jari pada kedua tangan untuk berpindah ke filter berikutnya
q	Keluar dari aplikasi
Instalasi
1. Clone repositori
git clone github.com/liygss/filters_mediapipe
cd Filters
2. Membuat virtual environment
python -m venv venv
3. Mengaktifkan virtual environment

Windows

venv\Scripts\activate

macOS / Linux

source venv/bin/activate
4. Menginstal dependensi
pip install -r requirements.txt
Cara Menjalankan
python main.py

Setelah kamera aktif, angkat kedua tangan dengan jari telunjuk dan ibu jari terbuka. Portal akan muncul secara otomatis di antara kedua tangan. Dekatkan kedua jari tersebut untuk berpindah ke filter berikutnya. Tekan q pada jendela aplikasi untuk menghentikan program.

Struktur Proyek
Filters/
├── main.py            Titik masuk aplikasi: menangani kamera, transisi, dan pergantian filter
├── hand_tracking.py   Deteksi posisi jari berdasarkan landmark MediaPipe
├── geometry.py        Perhitungan geometri portal, efek glow, dan deteksi gestur
├── filters.py         Implementasi ketiga belas filter visual
├── transitions.py     Sistem transisi halus (crossfade dengan easing)
├── ui.py              HUD Overlay: nama filter, nomor filter, dan animasi umpan balik
├── requirements.txt
└── README.md
Menambahkan Filter Baru

Untuk menambahkan filter baru, cukup buat sebuah fungsi di dalam file filters.py yang menerima sebuah Region of Interest (ROI) dalam format BGR (numpy.ndarray) dan mengembalikan ROI dengan ukuran yang sama.

Contoh:

def filtro_nuevo(roi: np.ndarray) -> np.ndarray:
    return roi

Setelah itu, tambahkan fungsi tersebut ke dalam daftar FILTROS dan masukkan nama filternya ke dalam FILTER_NAMES di bagian akhir file. Sistem akan secara otomatis memasukkan filter tersebut ke dalam siklus pergantian filter.

Teknologi yang Digunakan
Python 3.10
OpenCV
MediaPipe
NumPy
Lisensi

Proyek ini perekmabangan dari github Mishu006
