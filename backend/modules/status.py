from routeros_api import RouterOsApiPool

def check_router_status(router):
    try:
        api_pool = RouterOsApiPool(
            router.host,
            username=router.username,
            password=router.password,
            port=router.port,
            plaintext_login=True
        )
        api_pool.get_api()
        api_pool.disconnect()
        return "online"
    except:
        return "offline"
