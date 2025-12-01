from models import db, AttackLog
from modules.connection import get_mikrotik_session

# Daftar nama Address List yang harus dicek Python
DDOS_LIST_NAMES = ["ddoser", "syn_flood_attackers", "ddosed"] 

def detect_ddos(router):
    conn = get_mikrotik_session(
        router.host, router.username, router.password,
        router.port, router.use_ssl
    )

    if not conn:
        return {"error": f"Connection failed to {router.host}"}

    try:
        api = conn.get_api()
        addr_list = api.get_resource("/ip/firewall/address-list").get()
    except Exception as e:
        return {"error": str(e)}
    finally:
        conn.disconnect()

    detected_threats = []

    for entry in addr_list:
        list_name = entry.get("list")
        
        # Cek apakah IP ini ada di salah satu daftar blokir kita
        if list_name in DDOS_LIST_NAMES:
            ip = entry.get("address")
            
            # Tambahkan bukti blokir ke list
            detected_threats.append({
                "src_ip": ip,
                "attack_type": "ddos",
                "list_name": list_name,
                "detail": f"IP found in {list_name} by MikroTik Firewall."
            })

    return detected_threats