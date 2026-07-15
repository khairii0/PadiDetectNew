import os
from datetime import timedelta

class Config:
    # ==================== DATABASE MYSQL ====================
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'klasifikasi_penyakit_padi')
    
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # ==================== JWT AUTHENTICATION ====================
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'khairii-key-2026')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # ==================== FLASK SESSION ====================
    SECRET_KEY = os.environ.get('SECRET_KEY', 'khairii-key-2026')
    JSON_AS_ASCII = False
    
    # ==================== FILE UPLOAD ====================
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB maksimal
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # ==================== MACHINE LEARNING MODELS ====================
    # Folder tempat menyimpan model ML
    MODEL_FOLDER = 'models_ml'
    
    # Model file names
    MODEL_EFFICIENTNET = 'efficientnet_extractor.h5'
    MODEL_XGBOOST = 'xgboost_model.pkl'
    MODEL_CLASS_MAPPING = 'class_mapping.json'
    
    # Image preprocessing untuk ML
    IMG_SIZE = 224  # Ukuran input untuk EfficientNet
    IMG_CHANNELS = 3  # RGB
    
    # Threshold untuk confidence
    CONFIDENCE_HIGH = 85  # ≥ 85% = Ringan
    CONFIDENCE_MEDIUM = 60  # 60-84% = Sedang, <60% = Berat
    
    # ==================== KELAS PENYAKIT ====================
    DISEASE_CLASSES = [
        'leaf_blast',
        'brown_spot', 
        'bacterial_leaf_blight',
        'leaf_scald',
        'sheath_blight',
        'healthy'
    ]
    
    # Mapping nama kelas ke display name (untuk tampilan)
    DISEASE_DISPLAY_NAMES = {
        'leaf_blast': 'Leaf Blast',
        'brown_spot': 'Brown Spot',
        'bacterial_leaf_blight': 'Bacterial Leaf Blight',
        'leaf_scald': 'Leaf Scald',
        'sheath_blight': 'Sheath Blight',
        'healthy': 'Healthy'
    }
    
    # ==================== API CONFIGURATION ====================
    API_TITLE = 'PadiDetect API'
    API_VERSION = '1.0.0'
    API_DESCRIPTION = 'API untuk deteksi penyakit daun padi menggunakan EfficientNet dan XGBoost'
    
    # ==================== CORS CONFIGURATION ====================
    # Untuk development, izinkan semua origin
    CORS_ORIGINS = ['*']
    
    # Untuk production, gunakan daftar origin yang diizinkan
    # CORS_ORIGINS = [
    #     'http://localhost:3000',
    #     'http://localhost:8080',
    #     'http://127.0.0.1:5000'
    # ]
    
    @classmethod
    def get_model_path(cls, model_name):
        """Mendapatkan path lengkap file model"""
        return os.path.join(cls.MODEL_FOLDER, model_name)
    
    @classmethod
    def get_efficientnet_path(cls):
        """Mendapatkan path file EfficientNet model"""
        return cls.get_model_path(cls.MODEL_EFFICIENTNET)
    
    @classmethod
    def get_xgboost_path(cls):
        """Mendapatkan path file XGBoost model"""
        return cls.get_model_path(cls.MODEL_XGBOOST)
    
    @classmethod
    def get_class_mapping_path(cls):
        """Mendapatkan path file class mapping"""
        return cls.get_model_path(cls.MODEL_CLASS_MAPPING)
    
    @classmethod
    def is_allowed_file(cls, filename):
        """Cek apakah ekstensi file diizinkan untuk upload"""
        return '.' in filename and \
            filename.rsplit('.', 1)[1].lower() in cls.ALLOWED_EXTENSIONS
    
    @classmethod
    def get_severity_from_confidence(cls, confidence):
        """
        Menentukan tingkat keparahan berdasarkan confidence score
        - Ringan: ≥ 85%
        - Sedang: 60% - 84%
        - Berat: < 60%
        """
        if confidence >= cls.CONFIDENCE_HIGH:
            return "Ringan"
        elif confidence >= cls.CONFIDENCE_MEDIUM:
            return "Sedang"
        else:
            return "Berat"
    
    @classmethod
    def get_display_name(cls, class_name):
        """Mendapatkan nama tampilan untuk kelas penyakit"""
        return cls.DISEASE_DISPLAY_NAMES.get(class_name, class_name.replace('_', ' ').title())
    
    
    # EMAIL CONFIGURATION
    SECRET_KEY = "khairii-key-2026"

    # ===========================
    # DATABASE
    # ===========================

    SQLALCHEMY_DATABASE_URI = \
        "mysql+pymysql://root:@localhost/klasifikasi_penyakit_padi"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ===========================
    # UPLOAD
    # ===========================

    BASE_DIR = os.path.abspath(
        os.path.dirname(__file__)
    )

    UPLOAD_FOLDER = os.path.join(
        BASE_DIR,
        "uploads"
    )

    MODEL_FOLDER = os.path.join(
        BASE_DIR,
        "models_ml"
    )

    # SMTP Configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587  # Gunakan 587 untuk TLS
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False  # False karena pakai TLS
    MAIL_USERNAME = 'rihankhairi56@gmail.com'  # Email lengkap
    MAIL_PASSWORD = 'ujtcczqncyjuiqxq'  # App password atau password biasa
    MAIL_DEFAULT_SENDER = 'rihankhairi56@gmail.com'

    # ===========================
    # OTP
    # ===========================

    OTP_LENGTH = 6

    OTP_EXPIRED = 300