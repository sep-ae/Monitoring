import re
from datetime import datetime, timedelta
from modules.connection import get_mikrotik_session

# Regex sudah benar sesuai screenshot
LOG_PATTERN = re.compile(
    r"login failure.*? from\s+(?P<ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})",
    re.IGNORECASE
)
SUCCESS_KEYWORD = "logged in"

def parse_time(date_str, time_str):
    now = datetime.now()
    year = now.year
    try:
        # Format Mikrotik: "nov/29 10:35:24"
        dt = datetime.strptime(f"{date_str} {time_str}/{year}", "%b/%d %H:%M:%S/%Y")
        if dt > now + timedelta(days=1):
            dt = dt.replace(year=year - 1)
        return dt
    except:
        return now

def detect_bruteforce(router, window_minutes=10, threshold=5):
    conn = get_mikrotik_session(
        router.host, router.username, router.password,
        router.port, router.use_ssl
    )

    if not conn:
        return {"error": f"Connection failed to {router.host}"}

    try:
        api = conn.get_api()
        
        # --- PERBAIKAN DI SINI ---
        # HAPUS filter topics='account,info' karena log error ssh masuknya ke 'system,critical'
        # Kita ambil semua log buffer memory, nanti difilter pakai regex di bawah
        logs = api.get_resource('/log').get() 
        
    except Exception as e:
        return {"error": str(e)}
    finally:
        conn.disconnect()

    ip_counts = {}
    now = datetime.now()
    cutoff = now - timedelta(minutes=window_minutes)

    for log in logs:
        msg = log.get("message", "")
        
        # Lewati log sukses
        if SUCCESS_KEYWORD in msg:
            continue

        # Cek apakah pesan log cocok dengan pola "login failure... from IP"
        match = LOG_PATTERN.search(msg)
        if not match:
            continue

        ip = match.group("ip")
        
        # Validasi waktu log (Hanya ambil yg X menit terakhir)
        log_dt = parse_time(log.get("date", ""), log.get("time", ""))
        if log_dt < cutoff:
            continue

        # Hitung frekuensi serangan
        if ip not in ip_counts:
            ip_counts[ip] = {
                "count": 0, 
                "first_seen": log_dt, 
                "last_seen": log_dt,
                "msg": msg
            }
        
        ip_counts[ip]["count"] += 1
        if log_dt > ip_counts[ip]["last_seen"]:
            ip_counts[ip]["last_seen"] = log_dt

    detected_threats = []

    for ip, data in ip_counts.items():
        if data["count"] >= threshold:
            detected_threats.append({
                "src_ip": ip,
                "count": data["count"],
                "last_seen": data["last_seen"],
                "sample_message": data["msg"]
            })

    return detected_threats