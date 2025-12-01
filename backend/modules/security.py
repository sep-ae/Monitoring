from models import db, AttackLog
from modules.ids_bruteforce import detect_bruteforce
from modules.ids_ddos import detect_ddos
from modules.ips_blocker import block_ip
from modules.wa_service import send_wa
from datetime import datetime, timedelta

BRUTE_FORCE_THRESHOLD = 5
AUTO_BLOCK = True
NOTIF_COOLDOWN_MIN = 10   # Anti spam notif 10 menit


def recently_notified(router, ip, attack_type):
    """Cek apakah dalam 10 menit terakhir sudah kirim notif WA untuk IP + attack."""
    latest = AttackLog.query.filter_by(
        router_id=router.id,
        src_ip=ip,
        attack_type=attack_type
    ).order_by(AttackLog.timestamp.desc()).first()

    if not latest:
        return False

    return latest.timestamp > datetime.utcnow() - timedelta(minutes=NOTIF_COOLDOWN_MIN)



def save_log(router, ip, attack_type, detail, timestamp=None):
    log = AttackLog(
        router_id=router.id,
        src_ip=ip,
        attack_type=attack_type,
        detail=detail,
        timestamp=timestamp or datetime.utcnow()
    )
    db.session.add(log)
    db.session.commit()



def get_threats(router, auto_block=True):
    result = {
        "bruteforce": [],
        "ddos": [],
        "actions": []
    }

    # ============================
    # BRUTEFORCE
    # ============================
    bf_data = detect_bruteforce(router)

    if isinstance(bf_data, list):
        result["bruteforce"] = bf_data

        for item in bf_data:
            ip = item["src_ip"]
            count = item["count"]
            last_seen = item.get("last_seen")
            msg = item.get("sample_message", "")

            # Simpan log
            save_log(router, ip, "bruteforce", msg, last_seen)

            # Skip notifikasi jika sudah dikirim sebelumnya
            if not recently_notified(router, ip, "bruteforce"):
                send_wa(
                    router,
                    f"🚨 *Bruteforce Detected*\n"
                    f"Router: {router.name}\n"
                    f"IP: {ip}\n"
                    f"Percobaan login gagal: {count}x"
                )

            # Block jika melewati threshold
            if auto_block and AUTO_BLOCK and count >= BRUTE_FORCE_THRESHOLD:
                res = block_ip(router, ip, reason=f"Bruteforce {count}x")
                result["actions"].append(res)

                if res.get("ok"):
                    send_wa(
                        router,
                        f"🛡️ *IP Blocked*\n"
                        f"IP {ip} diblokir otomatis karena bruteforce {count}x"
                    )


    # ============================
    # DDoS
    # ============================
    dd_data = detect_ddos(router)

    if isinstance(dd_data, list):
        result["ddos"] = dd_data

        for item in dd_data:
            ip = item.get("src_ip")

            save_log(router, ip, "ddos", "DDoS attack detected")

            if not recently_notified(router, ip, "ddos"):
                send_wa(
                    router,
                    f"⚠️ *DDoS Detected*\n"
                    f"Router: {router.name}\n"
                    f"IP: {ip}"
                )

            # block otomatis
            if ip and auto_block and AUTO_BLOCK:
                res = block_ip(router, ip, reason="DDoS Detected")
                result["actions"].append(res)

                if res.get("ok"):
                    send_wa(
                        router,
                        f"🛡️ *IP Blocked*\n"
                        f"IP {ip} diblokir otomatis karena serangan DDoS"
                    )

    return result
