import routeros_api

def get_mikrotik_session(host, user, password, port, use_ssl):
    try:
        connection = routeros_api.RouterOsApiPool(
            host, 
            username=user, 
            password=password,
            port=port, 
            use_ssl=use_ssl, 
            ssl_verify=False, 
            plaintext_login=True
        )
        return connection
    except Exception as e:
        print(f"[ERROR CONNECT {host}] {e}")
        return None