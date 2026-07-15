from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# ============================================================
# USER 
# ============================================================

class User(db.Model):
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    nama_lengkap = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(30), unique=True, nullable=False)
    nomor_telepon = db.Column(db.String(15), nullable=True)
    alamat = db.Column(db.String(40), nullable=True)
    role = db.Column(db.Enum('petani', 'admin'), default='petani', nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    otp_code = db.Column(db.String(6),nullable=True)
    otp_expired = db.Column(db.DateTime,nullable=True)
    reset_otp = db.Column(db.String(6),nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    
    # Relasi
    riwayat = db.relationship('RiwayatDeteksi', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'username': self.username,
            'nama_lengkap': self.nama_lengkap,
            'email': self.email,
            'nomor_telepon': self.nomor_telepon,
            'alamat': self.alamat,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_petani(self):
        return self.role == 'petani'

# ============================================================
# PENYAKIT
# ============================================================

class Penyakit(db.Model):
    __tablename__ = 'penyakit'
    
    penyakit_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_penyakit = db.Column(db.String(100), nullable=False, unique=True)
    deskripsi = db.Column(db.Text, nullable=True)
    gejala = db.Column(db.Text, nullable=True)
    pengendalian_kimia = db.Column(db.Text, nullable=True)
    pengendalian_alami = db.Column(db.Text, nullable=True)
    pencegahan = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relasi
    riwayat = db.relationship('RiwayatDeteksi', backref='penyakit', lazy=True)
    
    def to_dict(self):
        return {
            'penyakit_id': self.penyakit_id,
            'nama_penyakit': self.nama_penyakit,
            'deskripsi': self.deskripsi,
            'gejala': self.gejala,
            'pengendalian_kimia': self.pengendalian_kimia,
            'pengendalian_alami': self.pengendalian_alami,
            'pencegahan': self.pencegahan,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

# ============================================================
# RIWAYAT DETEKSI
# ============================================================

class RiwayatDeteksi(db.Model):
    __tablename__ = 'riwayat_deteksi'
    
    deteksi_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    penyakit_id = db.Column(db.Integer, db.ForeignKey('penyakit.penyakit_id', ondelete='SET NULL'), nullable=True)
    penyakit_terdeteksi = db.Column(db.String(100), nullable=False)
    tingkat_keyakinan = db.Column(db.Float, default=0.00)
    tingkat_keparahan = db.Column(db.Enum('Ringan', 'Sedang', 'Berat'), default='Sedang')
    gambar = db.Column(db.String(255), nullable=True)
    waktu_deteksi = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        result = {
            'deteksi_id': self.deteksi_id,
            'user_id': self.user_id,
            'penyakit_id': self.penyakit_id,
            'penyakit_terdeteksi': self.penyakit_terdeteksi,
            'tingkat_keyakinan': float(self.tingkat_keyakinan) if self.tingkat_keyakinan else 0.0,
            'tingkat_keparahan': self.tingkat_keparahan,
            'gambar': self.gambar,
            'waktu_deteksi': self.waktu_deteksi.isoformat() if self.waktu_deteksi else None
        }
        
        # Tambahkan data user jika ada
        if self.user:
            result['user'] = {
                'user_id': self.user.user_id,
                'nama_lengkap': self.user.nama_lengkap,
                'username': self.user.username,
                'email': self.user.email
            }
        
        # Tambahkan data penyakit jika ada
        if self.penyakit:
            result['penyakit'] = self.penyakit.to_dict()
        
        return result
    
    def to_dict_simple(self):
        """Versi sederhana untuk mobile app"""
        return {
            'deteksi_id': self.deteksi_id,
            'penyakit': self.penyakit_terdeteksi,
            'confidence': float(self.tingkat_keyakinan) if self.tingkat_keyakinan else 0.0,
            'severity': self.tingkat_keparahan,
            'tanggal': self.waktu_deteksi.strftime("%d %B %Y") if self.waktu_deteksi else None,
            'gambar': self.gambar
        }