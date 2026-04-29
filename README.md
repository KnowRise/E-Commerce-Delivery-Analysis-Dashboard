# E-Commerce Delivery Analysis

Proyek ini menganalisis dataset E-Commerce Public Dataset dengan fokus pada keterlambatan pengiriman dan dampaknya terhadap review pelanggan.

## Struktur Proyek

- `Proyek_Analisis_Data.ipynb` - notebook analisis utama
- `dashboard/dashboard.py` - aplikasi Streamlit
- `dashboard/main_data.csv` - data bersih untuk dashboard
- `requirements.txt` - library yang dibutuhkan

## Cara Menjalankan Notebook

1. Aktifkan environment Python yang ada di folder proyek.
2. Buka dan jalankan `Proyek_Analisis_Data.ipynb` dari awal sampai akhir.

## Cara Menjalankan Dashboard

1. Install dependency:

```bash
pip install -r requirements.txt
```

2. Jalankan Streamlit:

```bash
streamlit run dashboard/dashboard.py
```

## Ringkasan Analisis

- Sekitar 6.8% order delivered terlambat dari estimasi pengiriman.
- Order terlambat memiliki review score jauh lebih rendah dibanding order tepat waktu.
- Beberapa state dengan tingkat keterlambatan tinggi adalah AL, MA, SE, PI, dan CE.
