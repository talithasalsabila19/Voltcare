# Sistem Identifikasi Faktor Penyebab Penurunan Kinerja Baterai Smartphone

Aplikasi web Flask untuk mengidentifikasi tingkat penurunan kinerja baterai smartphone menggunakan metode Fuzzy Mamdani.

## Latar Belakang

Kondisi baterai dipengaruhi oleh beberapa faktor, seperti suhu penggunaan, usia baterai, intensitas penggunaan, dan jumlah siklus pengisian. Aplikasi ini mengubah kondisi numerik tersebut menjadi hasil analisis fuzzy yang mudah dipahami.

## Tujuan

- Menghasilkan tingkat penurunan kinerja baterai dalam persen.
- Mengelompokkan hasil ke kategori Rendah, Sedang, atau Tinggi.
- Menampilkan faktor yang berpotensi berkontribusi.
- Memberikan rekomendasi berdasarkan faktor yang teridentifikasi.

## Teknologi

- Python
- Flask
- NumPy
- scikit-fuzzy
- HTML dan CSS

## Metode Fuzzy Mamdani

Proses aplikasi terdiri dari:

1. Fuzzifikasi.
2. Evaluasi 20 rule fuzzy menggunakan AND dengan operator minimum.
3. Inferensi Mamdani.
4. Agregasi himpunan fuzzy output.
5. Defuzzifikasi menggunakan metode centroid.

## Variabel Input

| Variabel | Rentang | Himpunan Fuzzy |
|---|---:|---|
| Suhu baterai | 20-50 derajat Celsius | Dingin, Normal, Panas |
| Usia baterai | 0-5 tahun | Baru, Sedang, Lama |
| Intensitas penggunaan | 0-100 persen | Rendah, Sedang, Tinggi |
| Siklus pengisian | 0-1500 | Sedikit, Sedang, Banyak |

### Penjelasan Siklus Pengisian

Siklus pengisian adalah jumlah kumulatif penggunaan kapasitas baterai hingga mencapai satu kali pengisian penuh. Satu siklus tidak selalu berasal dari satu kali menancapkan charger.

Contohnya:

- Mengisi baterai dari 50% menjadi 100% = setengah siklus.
- Mengisi dari 20% menjadi 100% = sekitar 80% siklus.
- Menggunakan 20%, mengisinya dari 80% menjadi 100%, lalu menggunakan 20% lagi dan mengisinya kembali sampai 100% dapat membentuk sekitar satu siklus secara kumulatif.

Rentang 0-1500 digunakan sebagai batas analisis. Angka 1500 bukan target atau jumlah pengisian yang normal, melainkan batas atas untuk menyatakan kondisi baterai telah mengalami siklus yang sangat banyak. Pengguna dapat mencari data siklus pada menu kesehatan baterai atau aplikasi diagnostik resmi jika perangkat menyediakan informasi tersebut.

## Variabel Output

**Tingkat penurunan kinerja:** 0-100 persen dengan himpunan Rendah, Sedang, dan Tinggi.

- 0-40 persen: Rendah
- lebih dari 40 sampai 70 persen: Sedang
- lebih dari 70 sampai 100 persen: Tinggi

## Fungsi Keanggotaan

Semua fungsi keanggotaan menggunakan bentuk triangular (trimf):

- Suhu: Dingin (20,20,27), Normal (25,31,37), Panas (35,50,50).
- Usia: Baru (0,0,1.5), Sedang (1,2.25,3.5), Lama (3,5,5).
- Penggunaan: Rendah (0,0,40), Sedang (30,52.5,75), Tinggi (65,100,100).
- Siklus: Sedikit (0,0,500), Sedang (400,700,1000), Banyak (900,1500,1500).
- Output: Rendah (0,0,40), Sedang (30,50,70), Tinggi (60,100,100).

## Rule Base

Project menggunakan 20 aturan IF-THEN yang menggabungkan keempat variabel input. Contohnya:

- Jika suhu dingin, usia baru, penggunaan rendah, dan siklus sedikit, maka penurunan rendah.
- Jika suhu normal, usia sedang, penggunaan sedang, dan siklus sedang, maka penurunan sedang.
- Jika suhu panas, usia lama, penggunaan tinggi, dan siklus banyak, maka penurunan tinggi.

Seluruh aturan terdapat pada `fuzzy_logic.py`.

## Struktur Project

```text
project_baterai/
├── app.py
├── fuzzy_logic.py
├── requirements.txt
├── README.md
├── templates/
│   ├── index.html
│   └── result.html
├── static/
│   └── css/
│       └── style.css
└── tests/
    └── test_fuzzy_logic.py
```

## Instalasi dan Menjalankan

Di terminal VS Code:

```bash
cd project_baterai
python -m venv venv
```

Aktivasi pada Windows:

```bash
venv\Scripts\activate
```

Install dependency:

```bash
pip install -r requirements.txt
```

Jalankan aplikasi:

```bash
python app.py
```

Buka `http://127.0.0.1:5000`.

## Contoh Pengujian

| Kondisi | Suhu | Usia | Penggunaan | Siklus | Hasil Diharapkan |
|---|---:|---:|---:|---:|---|
| Baik | 25 | 0.5 | 20 | 100 | Rendah |
| Sedang | 33 | 2 | 55 | 600 | Sedang |
| Buruk | 45 | 4 | 90 | 1300 | Tinggi |

Jalankan pengujian:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

## Catatan

Sistem mengidentifikasi faktor yang berpotensi berkontribusi. Hasil bukan diagnosis teknis atau medis yang pasti.
