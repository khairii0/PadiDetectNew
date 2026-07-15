# 🌾 PadiDetect
## Rice Leaf Disease Detection System using EfficientNetB0 and XGBoost

PadiDetect merupakan aplikasi berbasis **Flutter** dengan **Flask Backend** yang digunakan untuk mendeteksi penyakit pada daun padi menggunakan metode **EfficientNetB0 sebagai Feature Extractor** dan **Extreme Gradient Boosting (XGBoost)** sebagai algoritma klasifikasi.

Sistem ini dikembangkan sebagai proyek **Capstone** untuk membantu petani melakukan deteksi dini penyakit daun padi secara cepat, mudah, dan akurat.

---

# Teknologi yang Digunakan

## Mobile
- Flutter
- Dart

## Backend
- Python 3.11
- Flask
- SQLAlchemy
- Flask JWT Extended
- Flask Mail
- Flask Bcrypt
- Flask CORS

## Machine Learning
- TensorFlow
- EfficientNetB0
- XGBoost
- NumPy
- Pillow

## Database

- MySQL
- phpMyAdmin

---

# Struktur Project

```
PadiDetect
│
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── models.py
│   ├── requirements.txt
│   ├── uploads/
│   ├── static/
│   ├── templates/
│   └── ml_models/
│
├── mobile/
│   ├── lib/
│   ├── android/
│   ├── ios/
│   └── pubspec.yaml
│
├── dataset/
│
├── model/
│   ├── efficientnet.keras
│   ├── xgb_model.pkl
│   └── class_mapping.json
│
└── README.md
```

---

# Fitur Sistem

## Mobile

- Splash Screen
- Onboarding
- Register
- Login
- Homepage
- Deteksi Penyakit
- Hasil Deteksi
- Riwayat Deteksi
- Profil User

---

## Website Administrator

- Login Admin
- Dashboard
- Kelola Penyakit
- Kelola User
- Riwayat Deteksi
- Logout

---

# Alur Sistem

```
User

↓

Login / Register

↓

Homepage

↓

Ambil Foto / Pilih Galeri

↓

Upload Gambar

↓

Backend Flask

↓

Preprocessing Image

↓

EfficientNetB0
(Feature Extraction)

↓

Feature Vector

↓

XGBoost

↓

Prediksi Penyakit

↓

Database

↓

Response JSON

↓

Flutter

↓

Halaman Hasil Deteksi
```

---

# Arsitektur Machine Learning

```
Input Image

↓

Resize 224x224

↓

Preprocess Input

↓

EfficientNetB0

↓

Feature Extraction

↓

Feature Vector

↓

XGBoost

↓

Prediction

↓

Disease Information

↓

JSON Response
```

---

# Persiapan Database

Buat database baru.

```
padi_detect
```

Kemudian ubah konfigurasi database pada file

```
backend/config.py
```

Contoh

```python
MYSQL_HOST="localhost"
MYSQL_USER="root"
MYSQL_PASSWORD=""
MYSQL_DB="padidetect"
```

---

# Instalasi Backend

Masuk ke folder backend

```bash
cd backend
```

Buat Virtual Environment

```bash
python -m venv venv
```

Aktifkan

Windows

```bash
venv\Scripts\activate
```

Linux

```bash
source venv/bin/activate
```

Install dependency

```bash
pip install -r requirements.txt
```

Jalankan Backend

```bash
python app.py
```

Jika berhasil akan muncul

```
Running on http://127.0.0.1:5000
```

---

# Instalasi Flutter

Masuk ke folder mobile

```bash
cd mobile
```

Install dependency

```bash
flutter pub get
```

Jalankan

```bash
flutter run
```

---

# Konfigurasi API

Ubah Base URL pada

```
lib/utils/api.dart
```

Contoh Emulator Android

```dart
static const baseUrl =
"http://10.0.2.2:5000";
```

Contoh Device

```dart
http://192.168.1.5:5000
```

---

# Endpoint REST API

## Authentication

```
POST
/mobile/register
```

```
POST
/mobile/login
```

---

## Homepage

```
GET
/mobile/home/<id>
```

---

## Profile

```
GET
/mobile/profile/<id>
```

---

## Detection

```
POST
/mobile/detect
```

---

## History

```
GET
/mobile/history/<user_id>
```

---

## History Detail

```
GET
/mobile/history/detail/<deteksi_id>
```

---

# Administrator

```
/login
```

```
/dashboard
```

```
/penyakit
```

```
/users
```

```
/riwayat
```

---

# Dataset

Dataset terdiri dari enam kelas.

```
Healthy

Leaf Blast

Brown Spot

Leaf Scald

Bacterial Leaf Blight

Sheath Blight
```

---

# Model

Feature Extractor

```
EfficientNetB0
```

Classifier

```
Extreme Gradient Boosting (XGBoost)
```

---

# Pengujian

Pengujian Sistem

- Black Box Testing

Pengujian Machine Learning

- Accuracy
- Precision
- Recall
- F1-Score
- Confusion Matrix

---

# Keterbatasan Sistem

Versi saat ini hanya mampu mengklasifikasikan citra yang termasuk dalam enam kelas penyakit daun padi yang telah dilatih. Sistem belum memiliki mekanisme untuk memvalidasi apakah gambar yang diunggah benar-benar merupakan daun padi. Oleh karena itu, gambar selain daun padi masih berpotensi diklasifikasikan ke salah satu kelas penyakit yang tersedia.
Namun demikian, sistem saat ini masih memiliki keterbatasan karena belum mampu 
memvalidasi apakah citra masukan merupakan daun padi. Akibatnya, citra selain daun
padi masih dapat diproses dan diklasifikasikan ke salah satu kelas penyakit yang tersedia.
---

# Pengembangan Selanjutnya

- Validasi gambar daun padi (Rice Leaf Validation)
- Penambahan dataset
- Multi-label Classification
- Offline Inference
- Integrasi IoT
- Smart Farming

---

# Author

**Khairii**
