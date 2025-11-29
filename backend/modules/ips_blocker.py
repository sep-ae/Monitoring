# modules/ips_blocker.py
from routeros_api import RouterOsApiPool
from datetime import datetime
from models import db, BlockedIP

def _get_api(router):
    conn = RouterOsApiPool(
        router.host,
        username=router.username,
        password=router.password,
        port=router.port,
        plaintext_login=True,
        use_ssl=bool(router.use_ssl),
        ssl_verify=False
    )
    return conn

def block_ip(router, ip, reason="Detected attack", add_to_mikrotik=True, timeout_seconds=3600):
    """
    Block ip on MikroTik (address-list) and record in DB.
    - add_to_mikrotik: if False, only add to DB (useful for testing)
    - timeout_seconds: address-list timeout in seconds (if >0, adds timeout)
    """
    try:
        if add_to_mikrotik:
            conn = _get_api(router)
            api = conn.get_api()
            try:
                res = api.get_resource('/ip/firewall/address-list')
                # address-list add supports timeout like '1h' but routeros_api expects format as string
                timeout_str = None
                if timeout_seconds and timeout_seconds > 0:
                    # convert seconds to '1h' or '3600s' - we'll use seconds string
                    timeout_str = f"{timeout_seconds}s"
                    res.add(list="blocked_ips", address=ip, timeout=timeout_str)
                else:
                    res.add(list="blocked_ips", address=ip)
            finally:
                try:
                    conn.disconnect()
                except:
                    pass

        # Save to DB (always)
        entry = BlockedIP(
            router_id=router.id,
            ip_address=ip,
            reason=reason,
            timestamp=datetime.utcnow()
        )
        db.session.add(entry)
        db.session.commit()
        return {"ok": True, "ip": ip}
    except Exception as e:
        return {"error": str(e)}

def unblock_ip(router, ip):
    """
    Remove ip from MikroTik address-list blocked_ips and remove from DB (or mark).
    """
    try:
        conn = _get_api(router)
        api = conn.get_api()
        try:
            res = api.get_resource('/ip/firewall/address-list')
            # find entries with list=blocked_ips and matching address
            items = res.get()
            for it in items:
                if it.get('list') == 'blocked_ips' and it.get('address') == ip:
                    try:
                        res.remove({'numbers': it.get('.id')})
                    except:
                        # alternate remove by id
                        try:
                            res.remove(it.get('.id'))
                        except:
                            pass
        finally:
            try:
                conn.disconnect()
            except:
                pass

        # Option: delete from DB or keep as historical (we'll keep as historical, add timestamp)
        # For now we'll keep record (not delete)
        return {"ok": True, "ip": ip}
    except Exception as e:
        return {"error": str(e)}
