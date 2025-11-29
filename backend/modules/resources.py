# modules/resources.py
from modules.connection import get_mikrotik_session

def get_system_health(router):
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
        res = api.get_resource('/system/resource').get()
        conn.disconnect()
    except Exception as e:
        return {"error": f"API error: {e}"}

    if not res:
        return {"error": "Data tidak tersedia"}

    data = res[0]

    return {
        "router_name": router.name,
        "cpu_load": f"{data.get('cpu-load')}%",
        "free_memory": f"{int(data.get('free-memory', 0)) // 1024 // 1024} MB",
        "uptime": data.get("uptime"),
        "version": data.get("version")
    }
