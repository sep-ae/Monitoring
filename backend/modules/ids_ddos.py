# modules/ids_ddos.py
from models import db, AttackLog
from datetime import datetime
from modules.connection import get_mikrotik_session

DDOS_LIST = "ddos_attackers"
CONN_THRESHOLD = 200   # fallback threshold


def detect_ddos(router):
    results = []

    conn = get_mikrotik_session(
        router.host,
        router.username,
        router.password,
        router.port,
        router.use_ssl
    )

    if not conn:
        return {"error": f"Gagal koneksi ke {router.host}"}

    try:
        api = conn.get_api()
    except Exception as e:
        return {"error": f"API error: {e}"}

    # ================================
    # 1️⃣ Cek address-list (rule DDoS)
    # ================================
    try:
        addr_list = api.get_resource("/ip/firewall/address-list").get()
        for entry in addr_list:
            if entry.get("list") != DDOS_LIST:
                continue

            ip = entry.get("address")
            if not ip:
                continue

            exists = AttackLog.query.filter(
                AttackLog.router_id == router.id,
                AttackLog.src_ip == ip,
                AttackLog.attack_type == "ddos"
            ).order_by(AttackLog.timestamp.desc()).first()

            if not exists:
                attack = AttackLog(
                    router_id=router.id,
                    attack_type="ddos",
                    src_ip=ip,
                    detail=f"Masuk address-list {DDOS_LIST}"
                )
                db.session.add(attack)
                db.session.commit()

            results.append({
                "src_ip": ip,
                "reason": "address-list",
                "source": "routeros-address-list"
            })
    except:
        pass

    # ======================================
    # 2️⃣ Fallback — Scan connections (Heavy)
    # ======================================
    try:
        conns = api.get_resource("/ip/firewall/connection").get()
        for c in conns:
            packets = int(c.get("packet", 0) or 0)

            if packets < CONN_THRESHOLD:
                continue

            src_ip = c.get("src-address")
            if not src_ip:
                continue

            exists = AttackLog.query.filter(
                AttackLog.router_id == router.id,
                AttackLog.src_ip == src_ip,
                AttackLog.attack_type == "ddos"
            ).order_by(AttackLog.timestamp.desc()).first()

            if not exists:
                attack = AttackLog(
                    router_id=router.id,
                    attack_type="ddos",
                    src_ip=src_ip,
                    detail=f"Koneksi mencurigakan, packets={packets}"
                )
                db.session.add(attack)
                db.session.commit()

            results.append({
                "src_ip": src_ip,
                "reason": "packet_threshold",
                "packets": packets,
                "source": "connection-scan"
            })
    except:
        pass

    try:
        conn.disconnect()
    except:
        pass

    return results
