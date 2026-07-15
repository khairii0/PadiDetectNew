import os
from datetime import datetime
from functools import wraps

from flask import Flask, request, jsonify, render_template, redirect, send_from_directory, url_for, session, flash
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, verify_jwt_in_request
from flask_bcrypt import Bcrypt, check_password_hash, generate_password_hash
from sqlalchemy import func, extract

from config import Config
from models import db, Penyakit, User, RiwayatDeteksi


import tensorflow as tf
import pickle
import json
import numpy as np
from PIL import Image
from tensorflow.keras.applications.efficientnet import preprocess_input

from flask_mail import Mail




# ============================================================
# INISIALISASI APLIKASI
# ============================================================

app = Flask(__name__)
app.config.from_object(Config)

mail = Mail()
mail.init_app(app)


from utils.email_service import (
    generate_otp,
    otp_expired_time,
    send_register_otp,
    send_reset_otp
)

# Extension
CORS(app, origins=['*'])
jwt = JWTManager(app)
bcrypt = Bcrypt(app)
db.init_app(app)

# Buat folder
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.MODEL_FOLDER, exist_ok=True)

# ============================================================
# DECORATOR AUTH
# ============================================================

def admin_required(f):
    """Decorator untuk route yang hanya bisa diakses admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Cek session web
        if 'user_logged_in' in session and session.get('user_role') == 'admin':
            return f(*args, **kwargs)
        
        # Cek JWT token
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(int(user_id))
            if user and user.role == 'admin':
                return f(*args, **kwargs)
        except:
            pass
        
        return jsonify({'success': False, 'message': 'Akses ditolak. Hanya untuk admin'}), 403
    return decorated_function

def user_required(f):
    """Decorator untuk route yang bisa diakses semua user (termasuk petani)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Cek session web
        if 'user_logged_in' in session:
            return f(*args, **kwargs)
        
        # Cek JWT token
        try:
            verify_jwt_in_request()
            return f(*args, **kwargs)
        except:
            pass
        
        return jsonify({'success': False, 'message': 'Silakan login terlebih dahulu'}), 401
    return decorated_function

# ============================================================
# LOAD MODEL ML
# ============================================================

_efficientnet_model = None
_xgboost_model = None
_class_mapping = None

def load_ml_models():
    """Load model machine learning dari folder models_ml"""
    global _efficientnet_model, _xgboost_model, _class_mapping

    print("\n" + "=" * 50)
    print("📦 LOADING ML MODELS")
    print("=" * 50)

    # Load EfficientNet
    efficientnet_paths = [
        os.path.join(Config.MODEL_FOLDER, 'efficientnet_extractor.keras'),
        os.path.join(Config.MODEL_FOLDER, 'efficientnet_model.keras'),
        os.path.join(Config.MODEL_FOLDER, 'best_efficientnet.keras'),
        os.path.join(Config.MODEL_FOLDER, 'efficientnet_finetuned.keras'),
        os.path.join(Config.MODEL_FOLDER, 'efficientnet_extractor.h5'),
        os.path.join(Config.MODEL_FOLDER, 'efficientnet_model.h5'),
    ]

    loaded = False
    for path in efficientnet_paths:
        if os.path.exists(path):
            try:
                _efficientnet_model = tf.keras.models.load_model(path, compile=False)
                print(f"✅ EfficientNet loaded from {os.path.basename(path)}")
                loaded = True
                break
            except Exception as e:
                print(f"⚠️ Failed: {os.path.basename(path)} - {str(e)[:80]}")

    if not loaded:
        print("❌ EfficientNet NOT FOUND in models_ml/")

    # Load XGBoost
    xgb_path = os.path.join(Config.MODEL_FOLDER, 'xgboost_model.pkl')
    if os.path.exists(xgb_path):
        try:
            with open(xgb_path, 'rb') as f:
                _xgboost_model = pickle.load(f)
            print(f"✅ XGBoost loaded, Features: {_xgboost_model.n_features_in_}")
        except Exception as e:
            print(f"❌ XGBoost error: {e}")
            _xgboost_model = None
    else:
        print("❌ XGBoost NOT FOUND in models_ml/")

    # Load Class Mapping
    map_path = os.path.join(Config.MODEL_FOLDER, 'class_mapping.json')
    if os.path.exists(map_path):
        try:
            with open(map_path, 'r') as f:
                _class_mapping = json.load(f)
            print(f"✅ Class mapping loaded: {len(_class_mapping)} classes")
        except Exception as e:
            print(f"❌ Class mapping error: {e}")
            _class_mapping = None
    else:
        print("⚠️ Class mapping NOT FOUND, using default")
        _class_mapping = {
            'bacterial_leaf_blight': 0,
            'brown_spot': 1,
            'healthy': 2,
            'leaf_blast': 3,
            'leaf_scald': 4,
            'sheath_blight': 5
        }

    print("\n" + "=" * 50)
    print("📊 FINAL MODEL STATUS")
    print("=" * 50)
    print(f"   EfficientNet: {'✅' if _efficientnet_model else '❌'} Loaded")
    print(f"   XGBoost:      {'✅' if _xgboost_model else '❌'} Loaded")
    print(f"   ClassMapping: {'✅' if _class_mapping else '❌'} Loaded")
    print("=" * 50 + "\n")

def get_model_status():
    return {
        'efficientnet': _efficientnet_model is not None,
        'xgboost': _xgboost_model is not None,
        'class_mapping': _class_mapping is not None
    }

def extract_features(image_path):
    """Ekstrak fitur dari gambar menggunakan EfficientNet"""
    if _efficientnet_model is None:
        raise Exception("EfficientNet not loaded")
    
    img = Image.open(image_path).convert('RGB')
    img = img.resize((224, 224))
    img_array = np.array(img, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = preprocess_input(img_array)
    
    features = _efficientnet_model.predict(img_array, verbose=0)
    return features.flatten()

def predict_disease(image_path):
    """Prediksi penyakit dari gambar"""
    if _xgboost_model is None:
        raise Exception("XGBoost not loaded")
    
    features = extract_features(image_path).reshape(1, -1)
    
    if features.shape[1] != _xgboost_model.n_features_in_:
        raise Exception(f"Feature mismatch: expected {_xgboost_model.n_features_in_}, got {features.shape[1]}")
    
    pred = _xgboost_model.predict(features)[0]
    probs = _xgboost_model.predict_proba(features)[0]
    confidence = float(np.max(probs)) * 100
    
    idx_to_class = {v: k for k, v in _class_mapping.items()}
    class_name = idx_to_class.get(int(pred), 'Unknown')
    
    display_names = {
        'bacterial_leaf_blight': 'Bacterial Leaf Blight',
        'brown_spot': 'Brown Spot',
        'healthy': 'Healthy',
        'leaf_blast': 'Leaf Blast',
        'leaf_scald': 'Leaf Scald',
        'sheath_blight': 'Sheath Blight'
    }
    disease = display_names.get(class_name, class_name.replace('_', ' ').title())
    
    if confidence >= 85:
        severity = "Ringan"
    elif confidence >= 60:
        severity = "Sedang"
    else:
        severity = "Berat"
    
    return {
        'disease': disease,
        'confidence': round(confidence, 2),
        'severity': severity,
        'class_name': class_name
    }
    

# ============================================================
# WEB ROUTES - AUTH
# ============================================================
@app.route('/register')
def register():
    """Halaman registrasi web"""
    if 'user_logged_in' in session:
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/auth/register', methods=['POST'])
def auth_register():

    username = request.form.get("username")
    nama = request.form.get("nama_lengkap")
    email = request.form.get("email")
    password = request.form.get("password")

    # Username, Nama, Email, Password wajib diisi
    if not all([username, nama, email, password]):
        flash("Semua field wajib diisi.", "error")
        return redirect(url_for("register"))

    if User.query.filter_by(username=username).first():

        flash("Username sudah digunakan.", "error")
        return redirect(url_for("register"))

    # Email sudah digunakan?
    if User.query.filter_by(email=email).first():

        flash("Email sudah digunakan.", "error")
        return redirect(url_for("register"))

    # OTP
    otp = generate_otp()

    expired = otp_expired_time()

    # Password Hashing
    hashed_password = bcrypt.generate_password_hash(
        password
    ).decode("utf-8")

    # User Baru
    user = User(

        username=username,

        nama_lengkap=nama,

        email=email,

        password=hashed_password,

        role="admin",

        is_verified=False,

        otp_code=otp,

        otp_expired=expired

    )

    db.session.add(user)

    db.session.commit()

    # Send OTP ke email
    send_register_otp(
        mail=mail,
        email=email,
        nama=nama,
        otp=otp
    )

    session["verify_email"] = email

    flash(
        "Kode OTP telah dikirim ke email Anda.",
        "success"
    )

    return redirect(
        url_for("verify_otp")
    )
    
@app.route("/verify-otp")
def verify_otp():

    if "verify_email" not in session:

        return redirect(
            url_for("register")
        )

    return render_template(
        "verify_otp.html",
        email=session["verify_email"]
    )
    
@app.route("/auth/verify-otp", methods=["POST"])
def auth_verify_otp():

    if "verify_email" not in session:

        flash(
            "Session verifikasi telah berakhir.",
            "error"
        )

        return redirect(
            url_for("register")
        )

    email = session["verify_email"]

    otp = request.form.get("otp")

    if not otp:

        flash(
            "OTP wajib diisi.",
            "error"
        )

        return redirect(
            url_for("verify_otp")
        )

    user = User.query.filter_by(
        email=email
    ).first()

    if not user:

        flash(
            "User tidak ditemukan.",
            "error"
        )

        return redirect(
            url_for("register")
        )

    # OTP Expired
    if user.otp_expired is None or datetime.now() > user.otp_expired:

        flash(
            "OTP telah kedaluwarsa.",
            "error"
        )

        return redirect(
            url_for("verify_otp")
        )
    # OTP Salah
    if user.otp_code != otp:

        flash(
            "Kode OTP tidak sesuai.",
            "error"
        )

        return redirect(
            url_for("verify_otp")
        )

    # OTP Valid
    user.is_verified = True

    user.otp_code = None

    user.otp_expired = None

    db.session.commit()

    session.pop(
        "verify_email",
        None
    )

    flash(
        "Akun berhasil diverifikasi. Silakan login.",
        "success"
    )

    return redirect(
        url_for("login")
    )
    
@app.route("/auth/resend-otp", methods=["POST"])
def resend_otp():

    if "verify_email" not in session:

        flash(
            "Session telah habis.",
            "error"
        )

        return redirect(
            url_for("register")
        )

    email = session["verify_email"]

    user = User.query.filter_by(
        email=email
    ).first()

    if not user:

        flash(
            "User tidak ditemukan.",
            "error"
        )

        return redirect(
            url_for("register")
        )

    otp = generate_otp()

    user.otp_code = otp

    user.otp_expired = otp_expired_time()

    db.session.commit()

    send_register_otp(
        user.email,
        user.nama_lengkap,
        otp.otp_code
    )

    flash(
        "OTP baru berhasil dikirim.",
        "success"
    )

    return redirect(
        url_for("verify_otp")
    )

@app.route('/login')
def login():
    if 'user_logged_in' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/auth/login', methods=['POST'])
def auth_login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()

    # Validasi Input
    if not username or not password:
        flash('Username/email dan password wajib diisi.', 'error')
        return redirect(url_for('login'))

    # Cari User
    user = User.query.filter_by(username=username).first()
    if not user:
        user = User.query.filter_by(email=username).first()

    if not user:
        flash('Username atau password salah.', 'error')
        return redirect(url_for('login'))

    # Hanya Admin yang boleh login Backend
    if user.role != "admin":
        flash('Akses ditolak. Halaman ini hanya untuk Admin.', 'error')
        return redirect(url_for('login'))

    # Cek Verifikasi Email
    if not user.is_verified:
        session["verify_email"] = user.email
        flash('Email belum diverifikasi. Silakan masukkan kode OTP.', 'warning')
        return redirect(url_for('verify_otp'))

    # Cek Password
    if not bcrypt.check_password_hash(user.password, password):
        flash('Username atau password salah.', 'error')
        return redirect(url_for('login'))

    # Bersihkan session lama
    session.clear()
    
    # Set session untuk user yang berhasil login
    session['user_logged_in'] = True
    session['user_id'] = user.user_id
    session['user_name'] = user.nama_lengkap
    session['user_username'] = user.username
    session['user_email'] = user.email
    session['user_role'] = user.role 

    flash(f'Selamat datang, {user.nama_lengkap}!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    flash('Anda telah logout', 'success')
    return redirect(url_for('login'))

# ============================================================
# reset password OTP
# ============================================================
@app.route('/forgot-password')
def forgot_password():

    return render_template(
        'forgot_password.html'
    )
    
@app.route('/auth/forgot-password', methods=['POST'])
def auth_forgot_password():

    email = request.form.get("email")

    if not email:

        flash(
            "Email wajib diisi.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    # ===========================
    # Cari User
    # ===========================

    user = User.query.filter_by(
        email=email
    ).first()

    if not user:

        flash(
            "Email tidak ditemukan.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    # ===========================
    # Harus Admin
    # ===========================

    if user.role != "admin":

        flash(
            "Email bukan akun administrator.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    # ===========================
    # Harus Sudah Verifikasi
    # ===========================

    if not user.is_verified:

        flash(
            "Email belum diverifikasi.",
            "error"
        )

        return redirect(
            url_for("login")
        )

    # ===========================
    # Generate OTP
    # ===========================

    otp = generate_otp()

    user.reset_otp = otp

    user.otp_expired = otp_expired_time()

    db.session.commit()

    # ===========================
    # Kirim Email
    # ===========================

    send_reset_otp(
        mail,
        user.email,
        user.nama_lengkap,
        otp
    )

    # ===========================
    # Simpan Session
    # ===========================

    session["reset_email"] = user.email

    flash(
        "Kode OTP telah dikirim ke email.",
        "success"
    )

    return redirect(
        url_for("verify_reset_otp")
    )
    
@app.route('/verify-reset-otp')
def verify_reset_otp():

    if "reset_email" not in session:

        flash(
            "Silakan lakukan proses lupa password terlebih dahulu.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    return render_template(
        "verify_reset_otp.html",
        email=session["reset_email"]
    )
    
@app.route('/auth/verify-reset-otp', methods=['POST'])
def auth_verify_reset_otp():

    if "reset_email" not in session:

        flash(
            "Session telah berakhir.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    otp = request.form.get("otp")

    if not otp:

        flash(
            "Kode OTP wajib diisi.",
            "error"
        )

        return redirect(
            url_for("verify_reset_otp")
        )

    user = User.query.filter_by(
        email=session["reset_email"]
    ).first()

    if not user:

        flash(
            "User tidak ditemukan.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    # ======================================
    # OTP Expired
    # ======================================

    if user.otp_expired is None:

        flash(
            "OTP tidak ditemukan.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    if datetime.now() > user.otp_expired:

        flash(
            "OTP telah kedaluwarsa.",
            "error"
        )

        return redirect(
            url_for("verify_reset_otp")
        )

    # ======================================
    # OTP Salah
    # ======================================

    if user.reset_otp != otp:

        flash(
            "Kode OTP salah.",
            "error"
        )

        return redirect(
            url_for("verify_reset_otp")
        )

    # ======================================
    # OTP Valid
    # ======================================

    session["reset_verified"] = True

    flash(
        "OTP berhasil diverifikasi.",
        "success"
    )

    return redirect(
        url_for("reset_password")
    )
    
@app.route('/reset-password')
def reset_password():

    if "reset_email" not in session:

        flash(
            "Session telah berakhir.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    if not session.get("reset_verified"):

        flash(
            "Silakan verifikasi OTP terlebih dahulu.",
            "error"
        )

        return redirect(
            url_for("verify_reset_otp")
        )

    return render_template(
        "reset_password.html"
    )

@app.route('/auth/reset-password', methods=['POST'])
def auth_reset_password():

    if "reset_email" not in session:

        flash(
            "Session telah berakhir.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    if not session.get("reset_verified"):

        flash(
            "Silakan verifikasi OTP terlebih dahulu.",
            "error"
        )

        return redirect(
            url_for("verify_reset_otp")
        )

    password = request.form.get("password")

    confirm = request.form.get("confirm_password")

    if not password or not confirm:

        flash(
            "Semua field wajib diisi.",
            "error"
        )

        return redirect(
            url_for("reset_password")
        )

    if password != confirm:

        flash(
            "Konfirmasi password tidak sesuai.",
            "error"
        )

        return redirect(
            url_for("reset_password")
        )

    if len(password) < 8:

        flash(
            "Password minimal 8 karakter.",
            "error"
        )

        return redirect(
            url_for("reset_password")
        )

    user = User.query.filter_by(
        email=session["reset_email"]
    ).first()

    if not user:

        flash(
            "User tidak ditemukan.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    # ======================================
    # Update Password
    # ======================================

    hashed = bcrypt.generate_password_hash(
        password
    ).decode("utf-8")

    user.password = hashed

    # ======================================
    # Hapus OTP Reset
    # ======================================

    user.reset_otp = None

    user.otp_expired = None

    db.session.commit()

    # ======================================
    # Bersihkan Session
    # ======================================

    session.pop("reset_email", None)

    session.pop("reset_verified", None)

    flash(
        "Password berhasil diperbarui. Silakan login.",
        "success"
    )

    return redirect(
        url_for("login")
    )

# ============================================================
# WEB ROUTES - DASHBOARD (Hanya Admin)
# ============================================================

@app.route('/dashboard')
@admin_required
def dashboard():
    total_penyakit = Penyakit.query.count()
    total_users = User.query.count()
    total_deteksi = RiwayatDeteksi.query.count()
    
    hari_ini = RiwayatDeteksi.query.filter(
        func.date(RiwayatDeteksi.waktu_deteksi) == datetime.now().date()
    ).count()
    
    disease_stats = db.session.query(
        RiwayatDeteksi.penyakit_terdeteksi,
        func.count(RiwayatDeteksi.deteksi_id)
    ).group_by(RiwayatDeteksi.penyakit_terdeteksi).all()
    
    recent_detections = RiwayatDeteksi.query\
        .order_by(RiwayatDeteksi.waktu_deteksi.desc())\
        .limit(10)\
        .all()
    
    return render_template(
        'dashboard/index.html',
        total_penyakit=total_penyakit,
        total_users=total_users,
        total_deteksi=total_deteksi,
        hari_ini=hari_ini,
        disease_stats=disease_stats,
        recent_detections=recent_detections,
        user_name=session.get('user_name', 'Admin')
    )

# ============================================================
# WEB ROUTES - CRUD PENYAKIT (Hanya Admin)
# ============================================================

@app.route('/penyakit')
@admin_required
def penyakit_page():
    penyakit_list = Penyakit.query.order_by(Penyakit.penyakit_id.asc()).all()
    return render_template('penyakit/index.html', penyakit_list=penyakit_list)

@app.route('/penyakit/create')
@admin_required
def create_penyakit():
    return render_template('penyakit/create.html')

@app.route('/penyakit/store', methods=['POST'])
@admin_required
def store_penyakit():
    penyakit = Penyakit(
        nama_penyakit=request.form['nama_penyakit'],
        deskripsi=request.form['deskripsi'],
        gejala=request.form['gejala'],
        pengendalian_kimia=request.form['pengendalian_kimia'],
        pengendalian_alami=request.form['pengendalian_alami'],
        pencegahan=request.form['pencegahan']
    )
    db.session.add(penyakit)
    db.session.commit()
    flash('Data berhasil ditambahkan', 'success')
    return redirect(url_for('penyakit_page'))

@app.route('/penyakit/edit/<int:id>')
@admin_required
def edit_penyakit(id):
    penyakit = Penyakit.query.get_or_404(id)
    return render_template('penyakit/edit.html', penyakit=penyakit)

@app.route('/penyakit/update/<int:id>', methods=['POST'])
@admin_required
def update_penyakit(id):
    penyakit = Penyakit.query.get_or_404(id)
    penyakit.nama_penyakit = request.form['nama_penyakit']
    penyakit.deskripsi = request.form['deskripsi']
    penyakit.gejala = request.form['gejala']
    penyakit.pengendalian_kimia = request.form['pengendalian_kimia']
    penyakit.pengendalian_alami = request.form['pengendalian_alami']
    penyakit.pencegahan = request.form['pencegahan']
    db.session.commit()
    flash('Data berhasil diubah', 'success')
    return redirect(url_for('penyakit_page'))

@app.route('/penyakit/delete/<int:id>')
@admin_required
def delete_penyakit(id):
    penyakit = Penyakit.query.get_or_404(id)
    db.session.delete(penyakit)
    db.session.commit()
    flash('Data berhasil dihapus', 'success')
    return redirect(url_for('penyakit_page'))

# ============================================================
# WEB ROUTES - CRUD USER (Hanya Admin)
# ============================================================

@app.route('/users')
@admin_required
def users_page():
    users = User.query.order_by(User.user_id.asc()).all()
    return render_template('users/index.html', users=users)

@app.route('/users/create')
@admin_required
def create_user():
    return render_template('users/create.html')

@app.route('/users/store', methods=['POST'])
@admin_required
def store_user():
    hashed = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')
    user = User(
        username=request.form['username'],
        password=hashed,
        nama_lengkap=request.form['nama_lengkap'],
        email=request.form['email'],
        nomor_telepon=request.form.get('nomor_telepon'),
        role=request.form['role'],
        alamat=request.form.get('alamat')
    )
    db.session.add(user)
    db.session.commit()
    flash('User berhasil ditambahkan', 'success')
    return redirect(url_for('users_page'))

@app.route('/users/edit/<int:id>')
@admin_required
def edit_user(id):
    user = User.query.get_or_404(id)
    return render_template('users/edit.html', user=user)

@app.route('/users/update/<int:id>', methods=['POST'])
@admin_required
def update_user(id):
    user = User.query.get_or_404(id)
    user.username = request.form['username']
    user.nama_lengkap = request.form['nama_lengkap']
    user.email = request.form['email']
    user.nomor_telepon = request.form.get('nomor_telepon')
    user.role = request.form['role']
    user.alamat = request.form.get('alamat')
    
    if request.form.get('password'):
        user.password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')
    
    db.session.commit()
    flash('User berhasil diperbarui', 'success')
    return redirect(url_for('users_page'))

@app.route('/users/delete/<int:id>')
@admin_required
def delete_user(id):
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    flash('User berhasil dihapus', 'success')
    return redirect(url_for('users_page'))

# ============================================================
# WEB ROUTES - CRUD RIWAYAT (Hanya Admin)
# ============================================================

@app.route('/riwayat')
@admin_required
def riwayat_page():
    riwayat_list = RiwayatDeteksi.query\
        .order_by(RiwayatDeteksi.deteksi_id.desc())\
        .all()
    return render_template('riwayat/index.html', riwayat_list=riwayat_list)

@app.route('/riwayat/<int:id>')
@admin_required
def detail_riwayat(id):
    riwayat = RiwayatDeteksi.query.get_or_404(id)
    return render_template('riwayat/detail.html', riwayat=riwayat)

@app.route('/riwayat/delete/<int:id>')
@admin_required
def delete_riwayat(id):
    riwayat = RiwayatDeteksi.query.get_or_404(id)
    if riwayat.gambar:
        img_path = os.path.join(Config.UPLOAD_FOLDER, riwayat.gambar)
        if os.path.exists(img_path):
            os.remove(img_path)
    db.session.delete(riwayat)
    db.session.commit()
    flash('Riwayat berhasil dihapus', 'success')
    return redirect(url_for('riwayat_page'))

# ============================================================
# API ROUTES - AUTH (Public)
# ============================================================

@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'success': False, 'message': 'Username dan password wajib diisi'}), 400
    
    user = User.query.filter_by(username=username).first()
    if not user:
        user = User.query.filter_by(email=username).first()
    
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({'success': False, 'message': 'Username atau password salah'}), 401
    
    token = create_access_token(identity=str(user.user_id))
    
    return jsonify({
        'success': True,
        'message': 'Login berhasil',
        'token': token,
        'user': user.to_dict()
    }), 200

@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json()
    
    username = data.get('username')
    password = data.get('password')
    nama_lengkap = data.get('nama_lengkap')
    email = data.get('email')
    
    if not all([username, password, nama_lengkap, email]):
        return jsonify({'success': False, 'message': 'Semua field wajib diisi'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username sudah digunakan'}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email sudah terdaftar'}), 400
    
    hashed = bcrypt.generate_password_hash(password).decode('utf-8')
    
    user = User(
        username=username,
        password=hashed,
        nama_lengkap=nama_lengkap,
        email=email,
        role='petani'
    )
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Registrasi berhasil',
        'user': user.to_dict()
    }), 201

@app.route('/api/auth/me', methods=['GET'])
@user_required
def api_get_me():
    try:
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))
        
        if not user:
            return jsonify({'success': False, 'message': 'User tidak ditemukan'}), 404
        
        return jsonify({'success': True, 'user': user.to_dict()}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 401

# ============================================================
# API ROUTES - DETEKSI (All Users)
# ============================================================

@app.route('/api/detect', methods=['POST'])
@user_required
def api_detect():
    try:
        status = get_model_status()
        if not status['efficientnet'] or not status['xgboost']:
            return jsonify({'success': False, 'message': 'Model ML belum siap'}), 503
        
        if 'image' not in request.files:
            return jsonify({'success': False, 'message': 'Tidak ada file gambar'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'File kosong'}), 400
        
        # Ambil user_id dari form atau query param
        user_id = request.form.get('user_id') or request.args.get('user_id')
        if not user_id:
            return jsonify({'success': False, 'message': 'User ID diperlukan'}), 400
        
        # Validasi user
        user = User.query.get(int(user_id))
        if not user:
            return jsonify({'success': False, 'message': 'User tidak ditemukan'}), 404
        
        ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if ext not in {'png', 'jpg', 'jpeg', 'gif', 'webp'}:
            return jsonify({'success': False, 'message': f'Tipe file {ext} tidak diizinkan'}), 400
        
        import uuid
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            result = predict_disease(filepath)
            
            # Simpan ke riwayat
            penyakit = Penyakit.query.filter_by(nama_penyakit=result['disease']).first()
            
            riwayat = RiwayatDeteksi(
                user_id=int(user_id),
                penyakit_id=penyakit.penyakit_id if penyakit else None,
                penyakit_terdeteksi=result['disease'],
                tingkat_keyakinan=result['confidence'],
                tingkat_keparahan=result['severity'],
                gambar=filename
            )
            db.session.add(riwayat)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Deteksi berhasil',
                'data': {
                    'deteksi_id': riwayat.deteksi_id,
                    'gambar': filename,
                    'hasil_deteksi': result['disease'],
                    'confidence': result['confidence'],
                    'severity': result['severity'],
                    'deskripsi': penyakit.deskripsi if penyakit else '',
                    'gejala': penyakit.gejala if penyakit else '',
                    'pengendalian_kimia': penyakit.pengendalian_kimia if penyakit else '',
                    'pengendalian_alami': penyakit.pengendalian_alami if penyakit else '',
                    'pencegahan': penyakit.pencegahan if penyakit else ''
                }
            }), 200
        finally:
            # Hapus file sementara setelah deteksi (kecuali sudah disimpan di riwayat)
            if os.path.exists(filepath):
                os.remove(filepath)
                
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

# ============================================================
# API ROUTES - MOBILE APP (All Users)
# ============================================================

@app.route('/mobile/register', methods=['POST'])
def mobile_register():

    try:

        data = request.get_json()

        username = data.get("username")
        nama = data.get("nama_lengkap")
        email = data.get("email")
        password = data.get("password")
        telepon = data.get("nomor_telepon")
        alamat = data.get("alamat")

        if not username or not nama or not email or not password:
            return jsonify({
                "success": False,
                "message": "Semua field wajib diisi"
            }), 400

        cek = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if cek:
            return jsonify({
                "success": False,
                "message": "Username atau Email sudah digunakan"
            }), 400

        user = User(
            username=username,
            nama_lengkap=nama,
            email=email,
            password=generate_password_hash(password),
            nomor_telepon=telepon,
            alamat=alamat,
            role="petani"
        )

        db.session.add(user)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Registrasi berhasil"
        })

    except Exception as e:

        db.session.rollback()

        return jsonify({
            "success": False,
            "message": str(e)
        }),500

@app.route('/mobile/login', methods=['POST'])
def mobile_login():

    data = request.get_json()
    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username dan password wajib diisi"
        }), 400

    user = User.query.filter_by(username=username).first()

    if not user:
        return jsonify({
            "success": False,
            "message": "Username tidak ditemukan"
        }), 404

    if not check_password_hash(user.password, password):
        return jsonify({
            "success": False,
            "message": "Password salah"
        }), 401

    return jsonify({
        "success": True,
        "message": "Login berhasil",
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "nama_lengkap": user.nama_lengkap,
            "email": user.email,
            "nomor_telepon": user.nomor_telepon,
            "alamat": user.alamat,
            "role": user.role
        }
    }), 200

@app.route('/mobile/profile/<int:user_id>', methods=['GET'])
def mobile_profile(user_id):

    try:

        user = User.query.get(user_id)

        if user is None:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan"
            }),404

        return jsonify({

            "success":True,

            "user":{

                "user_id":user.user_id,
                "nama_lengkap":user.nama_lengkap,
                "username":user.username,
                "email":user.email,
                "nomor_telepon":user.nomor_telepon,
                "alamat":user.alamat,
                "role":user.role

            }

        }),200

    except Exception as e:

        return jsonify({
            "success":False,
            "message":str(e)
        }),500
        
@app.route('/mobile/history/<int:user_id>', methods=['GET'])
def mobile_history(user_id):

    try:

        user = User.query.get(user_id)

        if not user:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan"
            }), 404

        riwayat = RiwayatDeteksi.query.filter_by(
            user_id=user_id
        ).order_by(
            RiwayatDeteksi.waktu_deteksi.desc()
        ).all()

        history = []

        for item in riwayat:

            penyakit = Penyakit.query.get(
                item.penyakit_id
            )

            history.append({

                "deteksi_id": item.deteksi_id,

                "penyakit": item.penyakit_terdeteksi,

                "confidence": float(item.tingkat_keyakinan),

                "severity": item.tingkat_keparahan,

                "tanggal": item.waktu_deteksi.strftime("%d %B %Y"),

                "gambar": item.gambar

            })

        return jsonify({

            "success": True,

            "history": history

        }), 200

    except Exception as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500

@app.route('/mobile/detect', methods=['POST'])
def mobile_detect():

    try:


        # Cek model
        status = get_model_status()

        if not status["efficientnet"] or not status["xgboost"]:
            return jsonify({
                "success": False,
                "message": "Model AI belum siap"
            }), 503


        # Validasi gambar
        if "image" not in request.files:
            return jsonify({
                "success": False,
                "message": "Gambar tidak ditemukan"
            }), 400

        file = request.files["image"]

        if file.filename == "":
            return jsonify({
                "success": False,
                "message": "File kosong"
            }), 400

        # ==========================================================
        # Validasi user
        # ==========================================================

        user_id = request.form.get("user_id")

        if not user_id:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan"
            }), 400

        # ==========================================================
        # Validasi ekstensi
        # ==========================================================

        ext = file.filename.rsplit(".", 1)[1].lower()

        if ext not in ["jpg", "jpeg", "png", "webp"]:
            return jsonify({
                "success": False,
                "message": "Format gambar tidak didukung"
            }), 400

        # ==========================================================
        # Simpan gambar


        import uuid

        filename = f"{uuid.uuid4().hex}.{ext}"

        filepath = os.path.join(
            Config.UPLOAD_FOLDER,
            filename
        )

        file.save(filepath)


        # Prediksi AI
        hasil = predict_disease(filepath)

        print("===== HASIL PREDIKSI =====")
        print(hasil)
        print("==========================")

        penyakit_nama = hasil["disease"]
        confidence = hasil["confidence"]
        severity = hasil["severity"]

        # Ambil data penyakit
        penyakit = Penyakit.query.filter_by(
            nama_penyakit=penyakit_nama
        ).first()

        # Simpan riwayat
        riwayat = RiwayatDeteksi(

            user_id=int(user_id),

            penyakit_id=penyakit.penyakit_id if penyakit else None,

            penyakit_terdeteksi=penyakit_nama,

            tingkat_keyakinan=confidence,

            tingkat_keparahan=severity,

            gambar=filename

        )

        db.session.add(riwayat)
        db.session.commit()

        # Response
        return jsonify({

            "success": True,

            "message": "Deteksi berhasil",

            "data": {

                "deteksi_id": riwayat.deteksi_id,

                "gambar": filename,

                "hasil_deteksi": penyakit_nama,

                "confidence": confidence,

                "severity": severity,

                "deskripsi":
                    penyakit.deskripsi if penyakit else "",

                "gejala":
                    penyakit.gejala if penyakit else "",

                "pengendalian_kimia":
                    penyakit.pengendalian_kimia if penyakit else "",

                "pengendalian_alami":
                    penyakit.pengendalian_alami if penyakit else "",

                "pencegahan":
                    penyakit.pencegahan if penyakit else ""

            }

        }), 200

    except Exception as e:

        import traceback
        traceback.print_exc()

        db.session.rollback()

        return jsonify({

            "success": False,
            "message": str(e)

        }), 500
        
@app.route('/mobile/history/detail/<int:deteksi_id>', methods=['GET'])
def mobile_history_detail(deteksi_id):

    try:

        deteksi = RiwayatDeteksi.query.get(deteksi_id)

        if not deteksi:
            return jsonify({
                "success": False,
                "message": "Data deteksi tidak ditemukan"
            }), 404

        penyakit = Penyakit.query.get(deteksi.penyakit_id)

        if not penyakit:
            return jsonify({
                "success": False,
                "message": "Data penyakit tidak ditemukan"
            }), 404

        return jsonify({

            "success": True,

            "data": {

                "deteksi_id": deteksi.deteksi_id,

                "gambar": deteksi.gambar,

                "hasil_deteksi": deteksi.penyakit_terdeteksi,

                "confidence": float(deteksi.tingkat_keyakinan),

                "severity": deteksi.tingkat_keparahan,

                "tanggal": deteksi.waktu_deteksi.strftime("%d-%m-%Y %H:%M"),

                "deskripsi": penyakit.deskripsi,

                "gejala": penyakit.gejala,

                "pengendalian_kimia": penyakit.pengendalian_kimia,

                "pengendalian_alami": penyakit.pengendalian_alami,

                "pencegahan": penyakit.pencegahan

            }

        }), 200

    except Exception as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500

@app.route('/mobile/home/<int:user_id>', methods=['GET'])
def mobile_home(user_id):

    try:

        user = User.query.get(user_id)

        if not user:
            return jsonify({
                "success": False,
                "message": "User tidak ditemukan"
            }), 404


        # Statistik
        total_deteksi = RiwayatDeteksi.query.filter_by(
            user_id=user_id
        ).count()

        bulan = datetime.now().month
        tahun = datetime.now().year

        total_bulan_ini = RiwayatDeteksi.query.filter(
            RiwayatDeteksi.user_id == user_id,
            extract("month", RiwayatDeteksi.waktu_deteksi) == bulan,
            extract("year", RiwayatDeteksi.waktu_deteksi) == tahun
        ).count()

        data_deteksi = RiwayatDeteksi.query.filter_by(
            user_id=user_id
        ).all()

        if data_deteksi:

            rata_confidence = round(
                sum(item.tingkat_keyakinan for item in data_deteksi)
                / len(data_deteksi),
                2
            )

        else:

            rata_confidence = 0

        # Riwayat Terbaru
        riwayat = RiwayatDeteksi.query.filter_by(
            user_id=user_id
        ).order_by(
            RiwayatDeteksi.waktu_deteksi.desc()
        ).limit(3).all()

        history = []

        for item in riwayat:

            history.append({

                "deteksi_id": item.deteksi_id,

                "penyakit": item.penyakit_terdeteksi,

                "confidence": item.tingkat_keyakinan,

                "severity": item.tingkat_keparahan,

                "tanggal": item.waktu_deteksi.strftime("%d-%m-%Y %H:%M"),

                "gambar": item.gambar

            })

        # Response
        return jsonify({

            "success": True,

            "user": {

                "user_id": user.user_id,
                "nama": user.nama_lengkap,
                "username": user.username,
                "email": user.email,
                "role": user.role

            },

            "statistik": {

                "total_deteksi": total_deteksi,

                "bulan_ini": total_bulan_ini,

                "akurasi": rata_confidence,

                "status": "Aktif"

            },

            "riwayat": history

        }), 200

    except Exception as e:

        return jsonify({

            "success": False,
            "message": str(e)

        }), 500


# ============================================================
# API ROUTES - ADMIN ONLY
# ============================================================

@app.route('/api/admin/penyakit', methods=['GET'])
@admin_required
def api_admin_get_penyakit():
    data = Penyakit.query.all()
    return jsonify({'success': True, 'data': [p.to_dict() for p in data]})

@app.route('/api/admin/penyakit/<int:pid>', methods=['GET'])
@admin_required
def api_admin_get_penyakit_by_id(pid):
    try:
        data = Penyakit.query.get(pid)
        if not data:
            return jsonify({'success': False, 'message': 'Penyakit tidak ditemukan'}), 404
        return jsonify({'success': True, 'data': data.to_dict()}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/penyakit', methods=['POST'])
@admin_required
def api_admin_create_penyakit():
    try:
        data = request.get_json()
        
        if not data.get('nama_penyakit'):
            return jsonify({'success': False, 'message': 'Nama penyakit wajib diisi'}), 400
        
        existing = Penyakit.query.filter_by(nama_penyakit=data['nama_penyakit']).first()
        if existing:
            return jsonify({'success': False, 'message': 'Nama penyakit sudah ada'}), 400
        
        penyakit = Penyakit(
            nama_penyakit=data['nama_penyakit'],
            deskripsi=data.get('deskripsi', ''),
            gejala=data.get('gejala', ''),
            pengendalian_kimia=data.get('pengendalian_kimia', ''),
            pengendalian_alami=data.get('pengendalian_alami', ''),
            pencegahan=data.get('pencegahan', '')
        )
        db.session.add(penyakit)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Penyakit berhasil ditambahkan',
            'data': penyakit.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/penyakit/<int:pid>', methods=['PUT'])
@admin_required
def api_admin_update_penyakit(pid):
    try:
        penyakit = Penyakit.query.get(pid)
        if not penyakit:
            return jsonify({'success': False, 'message': 'Penyakit tidak ditemukan'}), 404
        
        data = request.get_json()
        
        if data.get('nama_penyakit'):
            existing = Penyakit.query.filter(
                Penyakit.nama_penyakit == data['nama_penyakit'],
                Penyakit.penyakit_id != pid
            ).first()
            if existing:
                return jsonify({'success': False, 'message': 'Nama penyakit sudah digunakan'}), 400
            penyakit.nama_penyakit = data['nama_penyakit']
        
        penyakit.deskripsi = data.get('deskripsi', penyakit.deskripsi)
        penyakit.gejala = data.get('gejala', penyakit.gejala)
        penyakit.pengendalian_kimia = data.get('pengendalian_kimia', penyakit.pengendalian_kimia)
        penyakit.pengendalian_alami = data.get('pengendalian_alami', penyakit.pengendalian_alami)
        penyakit.pencegahan = data.get('pencegahan', penyakit.pencegahan)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Penyakit berhasil diupdate',
            'data': penyakit.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/penyakit/<int:pid>', methods=['DELETE'])
@admin_required
def api_admin_delete_penyakit(pid):
    try:
        penyakit = Penyakit.query.get(pid)
        if not penyakit:
            return jsonify({'success': False, 'message': 'Penyakit tidak ditemukan'}), 404
        
        db.session.delete(penyakit)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Penyakit berhasil dihapus'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/users', methods=['GET'])
@admin_required
def api_admin_get_users():
    try:
        data = User.query.all()
        return jsonify({
            'success': True,
            'data': [u.to_dict() for u in data],
            'total': len(data)
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/users/<int:uid>', methods=['GET'])
@admin_required
def api_admin_get_user(uid):
    try:
        data = User.query.get(uid)
        if not data:
            return jsonify({'success': False, 'message': 'User tidak ditemukan'}), 404
        return jsonify({'success': True, 'data': data.to_dict()}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/users', methods=['POST'])
@admin_required
def api_admin_create_user():
    try:
        data = request.get_json()
        
        if not all([data.get('username'), data.get('password'), data.get('nama_lengkap'), data.get('email')]):
            return jsonify({'success': False, 'message': 'Field wajib diisi'}), 400
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'success': False, 'message': 'Username sudah digunakan'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'success': False, 'message': 'Email sudah terdaftar'}), 400
        
        hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        
        user = User(
            username=data['username'],
            password=hashed,
            nama_lengkap=data['nama_lengkap'],
            email=data['email'],
            nomor_telepon=data.get('nomor_telepon', ''),
            alamat=data.get('alamat', ''),
            role=data.get('role', 'petani')
        )
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User berhasil ditambahkan',
            'data': user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/users/<int:uid>', methods=['PUT'])
@admin_required
def api_admin_update_user(uid):
    try:
        user = User.query.get(uid)
        if not user:
            return jsonify({'success': False, 'message': 'User tidak ditemukan'}), 404
        
        data = request.get_json()
        
        user.nama_lengkap = data.get('nama_lengkap', user.nama_lengkap)
        user.email = data.get('email', user.email)
        user.nomor_telepon = data.get('nomor_telepon', user.nomor_telepon)
        user.alamat = data.get('alamat', user.alamat)
        user.role = data.get('role', user.role)
        
        if data.get('password'):
            user.password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User berhasil diupdate',
            'data': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/users/<int:uid>', methods=['DELETE'])
@admin_required
def api_admin_delete_user(uid):
    try:
        user = User.query.get(uid)
        if not user:
            return jsonify({'success': False, 'message': 'User tidak ditemukan'}), 404
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'User berhasil dihapus'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/riwayat', methods=['GET'])
@admin_required
def api_admin_get_riwayat():
    try:
        user_id = request.args.get('user_id', type=int)
        query = RiwayatDeteksi.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        data = query.order_by(RiwayatDeteksi.waktu_deteksi.desc()).all()
        return jsonify({
            'success': True,
            'data': [r.to_dict() for r in data],
            'total': len(data)
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/admin/stats', methods=['GET'])
@admin_required
def api_admin_get_stats():
    try:
        return jsonify({
            'success': True,
            'data': {
                'total_user': User.query.count(),
                'total_penyakit': Penyakit.query.count(),
                'total_deteksi': RiwayatDeteksi.query.count()
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ============================================================
# UPLOAD FILE
# ============================================================

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(Config.UPLOAD_FOLDER, filename)

@app.route('/api/model-status', methods=['GET'])
def api_model_status():
    return jsonify({
        'success': True,
        'model_status': get_model_status(),
        'model_folder': Config.MODEL_FOLDER
    }), 200

# ============================================================
# INISIALISASI DATABASE
# ============================================================

def init_database():
    db.create_all()
    
    # Buat user admin default
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        hashed = bcrypt.generate_password_hash('admin123').decode('utf-8')
        admin = User(
            username='admin',
            password=hashed,
            nama_lengkap='Administrator',
            email='admin@padidetect.com',
            role='admin'
        )
        db.session.add(admin)
        print("✅ Admin default: admin / admin123")
    
    # Buat user petani default
    petani = User.query.filter_by(username='petani').first()
    if not petani:
        hashed = bcrypt.generate_password_hash('petani123').decode('utf-8')
        petani = User(
            username='petani',
            password=hashed,
            nama_lengkap='Petani Contoh',
            email='petani@example.com',
            role='petani'
        )
        db.session.add(petani)
        print("✅ Petani default: petani / petani123")
    
    # Data penyakit default
    diseases = [
        {'nama_penyakit': 'Leaf Blast', 'deskripsi': 'Penyakit akibat jamur Pyricularia oryzae', 'gejala': 'Bercak berbentuk belah ketupat pada daun', 'pengendalian_kimia': 'Fungisida Tricyclazole', 'pengendalian_alami': 'Varietas tahan', 'pencegahan': 'Gunakan benih sehat'},
        {'nama_penyakit': 'Brown Spot', 'deskripsi': 'Penyakit akibat jamur Cochliobolus miyabeanus', 'gejala': 'Bercak coklat bulat pada daun', 'pengendalian_kimia': 'Fungisida Mancozeb', 'pengendalian_alami': 'Drainase baik', 'pencegahan': 'Benih sehat'},
        {'nama_penyakit': 'Bacterial Leaf Blight', 'deskripsi': 'Penyakit akibat bakteri Xanthomonas oryzae', 'gejala': 'Daun menguning dan layu', 'pengendalian_kimia': 'Bakterisida Tembaga', 'pengendalian_alami': 'Drainase baik', 'pencegahan': 'Varietas tahan'},
        {'nama_penyakit': 'Leaf Scald', 'deskripsi': 'Penyakit akibat jamur Microdochium oryzae', 'gejala': 'Bercak keabu-abuan pada daun', 'pengendalian_kimia': 'Fungisida Propiconazole', 'pengendalian_alami': 'Sirkulasi udara baik', 'pencegahan': 'Jarak tanam tepat'},
        {'nama_penyakit': 'Sheath Blight', 'deskripsi': 'Penyakit akibat jamur Rhizoctonia solani', 'gejala': 'Bercak oval pada pelepah daun', 'pengendalian_kimia': 'Fungisida Validamycin', 'pengendalian_alami': 'Kurangi nitrogen', 'pencegahan': 'Jarak tanam tepat'},
        {'nama_penyakit': 'Healthy', 'deskripsi': 'Tanaman dalam kondisi sehat', 'gejala': 'Daun hijau segar', 'pengendalian_kimia': 'Tidak diperlukan', 'pengendalian_alami': 'Perawatan rutin', 'pencegahan': 'Perawatan rutin'}
    ]
    
    for data in diseases:
        if not Penyakit.query.filter_by(nama_penyakit=data['nama_penyakit']).first():
            db.session.add(Penyakit(**data))
    
    db.session.commit()
    print("✅ Database initialized")

# ============================================================
# MAIN
# ============================================================

if __name__ == '__main__':
    load_ml_models()
    
    with app.app_context():
        init_database()
    
    print("\n" + "="*60)
    print("🌾 PADIDETECT - BACKEND")
    print("="*60)
    print("Web Admin: http://localhost:5000/login")
    print("")
    print("📊 Model Status:")
    s = get_model_status()
    print(f"   EfficientNet: {'true' if s['efficientnet'] else 'false'}")
    print(f"   XGBoost: {'true' if s['xgboost'] else 'false'}")
    print(f"   Class Mapping: {'true' if s['class_mapping'] else 'false'}")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)