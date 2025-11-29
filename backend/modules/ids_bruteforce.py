import ipaddress
import re
from datetime import datetime, timedelta

from models import db, AttackLog
from modules.connection import get_mikrotik_session

LOG_PATTERN = re.compile(
    r"login failure.*? from\s+(?P<ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})",
    re.IGNORECASE
)
SUCCESS_KEYWORD = "logged in"


def is_valid_ip(ip: str):
    try:
        ipaddress.ip_address(ip)
        return True
    except:
        return False


def parse_mikrotik_log_time(log_entry: dict, now: datetime) -> datetime:
    try:
        date_str = log_entry.get("date", "")
        time_str = log_entry.get("time", "")
        year = now.year
        dt = datetime.strptime(f"{date_str} {time_str}/{year}", "%b/%d %H:%M:%S/%Y")

        if dt > now + timedelta(days=1):
            dt = datetime.strptime(f"{date_str} {time_str}/{year - 1}", "%b/%d %H:%M:%S/%Y")

        return dt
    except:
        return now


def add_to_mikrotik_address_list(api, ip: str, list_name: str, comment: str):
    try:
        api.get_resource('/ip/firewall/address-list').add(
            address=ip,
            list=list_name,
            comment=comment
        )
        return True
    except:
        return False


def detect_bruteforce(router, window_minutes=5, threshold=5,
                      block_list_name="BRUTEFORCE_BLOCKED"):

    now = datetime.utcnow()
    cutoff = now - timedelta(minutes=window_minutes)

    conn = get_mikrotik_session(
        router.host, router.username, router.password,
        router.port, router.use_ssl
    )

    if not conn:
        return {"error": f"Gagal koneksi ke {router.host}"}

    try:
        api = conn.get_api()
        logs = api.get_resource('/log').get(topics='account,info')
    except Exception as e:
        return {"error": f"Log error: {e}"}
    finally:
        try:
            conn.disconnect()
        except:
            pass

    ip_map = {}
    blocked_ips = []

    for log in logs:
        msg = log.get("message", "")

        if SUCCESS_KEYWORD in msg:
            continue

        match = LOG_PATTERN.search(msg)
        if not match:
            continue

        src_ip = match.group("ip")
        if not is_valid_ip(src_ip):
            continue

        log_time = parse_mikrotik_log_time(log, now)
        if log_time < cutoff:
            continue

        if src_ip not in ip_map:
            ip_map[src_ip] = {
                "count": 0,
                "last_seen": log_time,
                "sample_message": msg
            }

        ip_map[src_ip]["count"] += 1
        if log_time > ip_map[src_ip]["last_seen"]:
            ip_map[src_ip]["last_seen"] = log_time

    results = []

    for ip, info in ip_map.items():
        is_attack = info["count"] >= threshold

        if is_attack:
            api_conn = get_mikrotik_session(
                router.host, router.username, router.password,
                router.port, router.use_ssl
            )
            if api_conn:
                api2 = api_conn.get_api()
                if add_to_mikrotik_address_list(api2, ip, block_list_name,
                                                f"Bruteforce {info['count']}"):
                    blocked_ips.append(ip)

                try:
                    api_conn.disconnect()
                except:
                    pass

            exists = AttackLog.query.filter(
                AttackLog.router_id == router.id,
                AttackLog.src_ip == ip,
                AttackLog.attack_type == "bruteforce",
                AttackLog.timestamp >= cutoff
            ).first()

            if not exists:
                db.session.add(AttackLog(
                    router_id=router.id,
                    attack_type="bruteforce",
                    src_ip=ip,
                    detail=info["sample_message"],
                    timestamp=info["last_seen"]
                ))
                db.session.commit()

        results.append({
            "src_ip": ip,
            "count": info["count"],
            "is_blocked": is_attack and ip in blocked_ips,
            "last_seen": info["last_seen"].isoformat(),
            "sample_message": info["sample_message"]
        })

    return results
