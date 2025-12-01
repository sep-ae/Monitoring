import requests
import os
from models import db, NotificationLog

# ===========================================
# Load ENV
# ===========================================
WA_BASE_URL = os.getenv("WA_URL", "http://127.0.0.1:3000")
WA_SECRET = os.getenv("WA_SECRET_KEY", "defaultsecret")

WA_SEND_URL = f"{WA_BASE_URL}/send"   # endpoint POST /send


# ===========================================
# Fungsi Kirim WA + Simpan Log
# ===========================================
def send_wa(router, message):
    """
    Mengirim pesan WhatsApp melalui WA Gateway
    kemudian menyimpan log ke NotificationLog.
    """

    # Router belum diset nomor WA
    if not router.wa_number:
        return {"error": "Router tidak punya nomor WhatsApp!"}

    payload = {
        "to": router.wa_number,
        "message": message,
        "secret": WA_SECRET,
    }

    try:
        response = requests.post(WA_SEND_URL, json=payload, timeout=5)
        ok = response.status_code == 200
        resp_data = response.json() if ok else {"error": "WA Gateway error"}
        status = "success" if ok and resp_data.get("success") else "failed"

    except Exception as e:
        resp_data = {"error": str(e)}
        status = "failed"

    # ======================================
    # Simpan log notif
    # ======================================
    log = NotificationLog(
        router_id=router.id,
        target_number=router.wa_number,
        message=message,
        status=status
    )
    db.session.add(log)
    db.session.commit()

    return resp_data
