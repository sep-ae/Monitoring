from routeros_api import RouterOsApiPool
import time

_last_stats = {}


# ============================
#  Helper koneksi
# ============================
def get_api(router):
    return RouterOsApiPool(
        router.host,
        username=router.username,
        password=router.password,
        port=router.port,
        plaintext_login=True,
        use_ssl=bool(router.use_ssl),
        ssl_verify=False
    )


# ============================
# 1. SYSTEM HEALTH
# ============================
def get_system_health(router):
    try:
        api_pool = get_api(router)
        api = api_pool.get_api()

        # --- System Resource ---
        resource = api.get_resource("/system/resource").get()[0]

        # --- Health (opsional, tidak semua router punya) ---
        try:
            health_data = api.get_resource("/system/health").get()
            health = health_data[0] if health_data else {}
        except:
            health = {}

        api_pool.disconnect()

        return {
            "uptime": resource.get("uptime"),
            "version": resource.get("version"),
            "cpu_load": int(resource.get("cpu-load")),
            "cpu_count": resource.get("cpu-count"),
            "architecture": resource.get("architecture-name"),
            "board_name": resource.get("board-name"),

            "free_memory": int(resource.get("free-memory")),
            "total_memory": int(resource.get("total-memory")),

            "free_hdd": int(resource.get("free-hdd-space")),
            "total_hdd": int(resource.get("total-hdd-space")),
        }

    except Exception as e:
        return {"error": str(e)}


def get_interface_list(router):
    try:
        api_pool = get_api(router)
        api = api_pool.get_api()

        # GET interface basic
        iface_res = api.get_resource("/interface")
        interfaces = iface_res.get()

        # GET IP address list
        ip_res = api.get_resource("/ip/address")
        ip_addrs = ip_res.get()

        # GET TX/RX stats (cukup pakai get())
        stats_res = api.get_resource("/interface")
        stats = stats_res.get()

        api_pool.disconnect()

        results = []

        for iface in interfaces:
            name = iface.get("name")

            # cari IP berdasarkan interface
            ip_item = next((ip for ip in ip_addrs if ip.get("interface") == name), None)
            ip_address = ip_item.get("address") if ip_item else "-"

            # cari statistik RX/TX
            stat_item = next((s for s in stats if s.get("name") == name), {})
            rx_total = int(stat_item.get("rx-byte", 0))
            tx_total = int(stat_item.get("tx-byte", 0))

            results.append({
                "name": name,
                "type": iface.get("type"),
                "running": iface.get("running") == "true",
                "disabled": iface.get("disabled") == "true",
                "mac": iface.get("mac-address"),
                "ip": ip_address,
                "rx_total": rx_total,
                "tx_total": tx_total,
            })

        return results

    except Exception as e:
        return {"error": str(e)}


# ============================
# 3. SERVICES
# ============================
def get_services(router):
    try:
        api_pool = get_api(router)
        api = api_pool.get_api()

        res = api.get_resource("/ip/service")
        services = res.get()

        api_pool.disconnect()

        result = []
        for s in services:
            result.append({
                "name": s.get("name"),
                "port": s.get("port"),
                "disabled": s.get("disabled") == "true"
            })

        return result

    except Exception as e:
        return {"error": str(e)}
