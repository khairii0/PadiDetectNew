import random

from datetime import datetime, timedelta
from flask_mail import Message

# ==========================================
# GENERATE OTP
# ==========================================

def generate_otp():

    return str(
        random.randint(100000, 999999)
    )


# ==========================================
# OTP EXPIRED
# ==========================================

def otp_expired_time():

    return datetime.now() + timedelta(minutes=5)


# ==========================================
# EMAIL OTP REGISTER
# ==========================================
def send_register_otp(mail, email, nama, otp):
    subject = "Verifikasi Akun PadiDetect"

    body = f"""
Halo {nama},

Terima kasih telah mendaftar sebagai Admin PadiDetect.

Kode OTP Anda adalah:

====================

        {otp}

====================

Kode OTP berlaku selama 5 menit.

Jangan berikan kode ini kepada siapa pun.

Salam,

PadiDetect
"""

    msg = Message(

        subject=subject,

        recipients=[email],

        body=body

    )

    mail.send(msg)


# ==========================================
# EMAIL RESET PASSWORD
# ==========================================

def send_reset_otp(mail, email, nama, otp):

    subject = "Reset Password PadiDetect"

    body = f"""
Halo {nama},

Kami menerima permintaan reset password.

Kode OTP Anda:

====================

        {otp}

====================

Kode berlaku selama 5 menit.

Jika Anda tidak melakukan permintaan ini,
abaikan email ini.

PadiDetect
"""

    msg = Message(

        subject=subject,

        recipients=[email],

        body=body

    )

    mail.send(msg)