from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models import Admin

def admin_required(fn):
    """Dekorator untuk endpoint API yang hanya bisa diakses admin"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            admin_id = get_jwt_identity()
            
            # 🔥 PERBAIKAN: Konversi ke integer
            admin = Admin.query.get(int(admin_id))
            
            if not admin:
                return jsonify({
                    'success': False,
                    'message': 'Admin tidak ditemukan'
                }), 404
            
            return fn(*args, **kwargs)
            
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error: {str(e)}'
            }), 401
    
    return wrapper