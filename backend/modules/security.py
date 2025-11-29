# modules/security.py
from models import db, AttackLog
from modules.ids_bruteforce import detect_bruteforce
from modules.ids_ddos import detect_ddos
from modules.ips_blocker import block_ip

BRUTE_FORCE_THRESHOLD = 5
BRUTE_FORCE_WINDOW_MIN = 5

AUTO_BLOCK_BRUTE = True
AUTO_BLOCK_DDOS = True


def get_threats(router, auto_block=True):
    result = {
        "bruteforce": [],
        "ddos": [],
        "actions": []
    }

    actions = []

    # 1) BRUTE FORCE
    bf_result = detect_bruteforce(router)
    if isinstance(bf_result, dict) and "error" in bf_result:
        result["bruteforce_error"] = bf_result["error"]
    else:
        result["bruteforce"] = bf_result

    # 2) DDoS
    dd_result = detect_ddos(router)
    if isinstance(dd_result, dict) and "error" in dd_result:
        result["ddos_error"] = dd_result["error"]
    else:
        result["ddos"] = dd_result

    # 3) AUTO BLOCKING
    if auto_block:

        # Brute Force Threshold Blocking
        for item in result["bruteforce"]:
            ip = item["src_ip"]
            count = int(item["count"])

            if count >= BRUTE_FORCE_THRESHOLD and AUTO_BLOCK_BRUTE:

                # block
                r = block_ip(router, ip, reason=f"{count} failed logins")

                actions.append({
                    "type": "block",
                    "attack": "bruteforce",
                    "ip": ip,
                    "result": r
                })

                # mark DB logs
                logs = AttackLog.query.filter(
                    AttackLog.router_id == router.id,
                    AttackLog.src_ip == ip,
                    AttackLog.attack_type == "bruteforce"
                ).all()

                for lg in logs:
                    lg.blocked = True
                db.session.commit()

        # DDoS auto block
        for item in result["ddos"]:
            ip = item["src_ip"]

            if AUTO_BLOCK_DDOS:
                r = block_ip(router, ip, reason="ddos detected")

                actions.append({
                    "type": "block",
                    "attack": "ddos",
                    "ip": ip,
                    "result": r
                })

                logs = AttackLog.query.filter(
                    AttackLog.router_id == router.id,
                    AttackLog.src_ip == ip,
                    AttackLog.attack_type == "ddos"
                ).all()

                for lg in logs:
                    lg.blocked = True
                db.session.commit()

    result["actions"] = actions
    return result
