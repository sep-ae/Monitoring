import time
from models import db, Router, AttackLog
from modules.ids_bruteforce import detect_bruteforce
from modules.ips_blocker import block_ip
from modules.security import BRUTE_FORCE_THRESHOLD, BRUTE_FORCE_WINDOW_MIN

POLL_INTERVAL = 5

def run_poller(app):
    print("[POLLING] Poller started...")

    # gunakan app_context supaya DB bisa dipakai
    with app.app_context():
        while True:
            routers = Router.query.all()

            for r in routers:
                bf_list = detect_bruteforce(r, window_minutes=BRUTE_FORCE_WINDOW_MIN)

                if isinstance(bf_list, dict) and "error" in bf_list:
                    continue

                for entry in bf_list:
                    ip = entry["src_ip"]
                    count = int(entry["count"])

                    # threshold blocking
                    if count >= BRUTE_FORCE_THRESHOLD:
                        block_ip(r, ip, reason=f"{count} failed logins")

                        # update database
                        logs = AttackLog.query.filter(
                            AttackLog.router_id == r.id,
                            AttackLog.src_ip == ip,
                            AttackLog.attack_type == "bruteforce"
                        ).all()

                        for lg in logs:
                            lg.blocked = True

                        db.session.commit()

            time.sleep(POLL_INTERVAL)
