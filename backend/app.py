from flask import Flask, jsonify, request
from flask_migrate import Migrate
from flask_cors import CORS
from models import db, Router
from modules import resources, security
from routeros_api import RouterOsApiPool

import threading
from modules.poller import run_poller

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///routers.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
migrate = Migrate(app, db)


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
    except:
        return "offline"
    finally:
        try:
            api_pool.disconnect()
        except:
            pass

    return "online"


# ========== ADD ROUTER ==========
@app.route('/api/routers', methods=['POST'])
def add_router():
    data = request.json

    if not all(k in data for k in ['name', 'host', 'username', 'password']):
        return jsonify({"error": "Data tidak lengkap"}), 400

    new_router = Router(
        name=data['name'],
        host=data['host'],
        username=data['username'],
        password=data['password'],
        port=data.get('port', 8728),
        use_ssl=data.get('use_ssl', False),
        wa_number=data.get('wa_number')
    )

    db.session.add(new_router)
    db.session.commit()

    return jsonify({"message": "Router Berhasil Disimpan!", "id": new_router.id}), 201


# ========== GET ROUTERS ==========
@app.route('/api/routers', methods=['GET'])
def get_routers():
    routers = Router.query.all()
    result = []

    for r in routers:
        item = r.to_dict()
        item["status"] = check_router_status(r)
        result.append(item)

    return jsonify(result)


# ========== DELETE ROUTER ==========
@app.route('/api/routers/<int:router_id>', methods=['DELETE'])
def delete_router(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    db.session.delete(router)
    db.session.commit()

    return jsonify({"message": "Router berhasil dihapus"})


# ========== UPDATE ROUTER ==========
@app.route('/api/routers/<int:router_id>', methods=['PUT'])
def update_router(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    data = request.json

    router.name = data.get("name", router.name)
    router.host = data.get("host", router.host)
    router.username = data.get("username", router.username)
    router.password = data.get("password", router.password)
    router.port = data.get("port", router.port)
    router.use_ssl = data.get("use_ssl", router.use_ssl)
    router.wa_number = data.get("wa_number", router.wa_number)

    db.session.commit()

    return jsonify({"message": "Router berhasil diperbarui"}), 200


# ========== SYSTEM MONITOR ==========
@app.route('/api/monitor/<int:router_id>/system', methods=['GET'])
def monitor_system(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    data = resources.get_system_health(router)

    if "error" in data:
        return jsonify(data), 500

    return jsonify(data)


# ========== ATTACK (IDS/IPS) MONITOR ==========
@app.route('/api/monitor/<int:router_id>/attacks', methods=['GET'])
def monitor_attacks(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    data = security.get_threats(router)

    if isinstance(data, dict) and "error" in data:
        return jsonify(data), 500

    return jsonify(data), 200


# ========== POLLER THREAD ==========
def start_poller_background():
    t = threading.Thread(target=run_poller, args=(app,), daemon=True)
    t.start()
    print("[POLLING] Background poller started.")


if __name__ == '__main__':
    start_poller_background()   
    app.run(host='0.0.0.0', port=5000, debug=True)
