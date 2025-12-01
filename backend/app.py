import threading
from flask import Flask, jsonify, request
from flask_migrate import Migrate
from flask_cors import CORS
from routeros_api import RouterOsApiPool
from models import db, Router, AttackLog, BlockedIP, NotificationLog
from modules import resources, security
from modules.poller import run_poller
from sqlalchemy import or_
from datetime import datetime, timedelta
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///routers.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
migrate = Migrate(app, db)


# ==========================================================
#  Helper Check Status
# ==========================================================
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


# ==========================================================
#  ADD ROUTER
# ==========================================================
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


# ==========================================================
#  GET ROUTERS
# ==========================================================
@app.route('/api/routers', methods=['GET'])
def get_routers():
    routers = Router.query.all()
    result = []

    for r in routers:
        item = r.to_dict()
        item["status"] = check_router_status(r)
        result.append(item)

    return jsonify(result)


# ==========================================================
#  DELETE ROUTER
# ==========================================================
@app.route('/api/routers/<int:router_id>', methods=['DELETE'])
def delete_router(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    db.session.delete(router)
    db.session.commit()

    return jsonify({"message": "Router berhasil dihapus"})


# ==========================================================
#  UPDATE ROUTER
# ==========================================================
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


# ==========================================================
#  SYSTEM HEALTH
# ==========================================================
@app.route('/api/monitor/<int:router_id>/system', methods=['GET'])
def monitor_system(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    data = resources.get_system_health(router)

    if "error" in data:
        return jsonify(data), 500

    return jsonify(data)


@app.route('/api/monitor/<int:router_id>/interfaces', methods=['GET'])
def monitor_interfaces(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    data = resources.get_interface_list(router)

    if "error" in data:
        return jsonify(data), 500

    return jsonify(data), 200

@app.route('/api/monitor/<int:router_id>/services', methods=['GET'])
def monitor_services(router_id):
    router = Router.query.get(router_id)
    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    data = resources.get_services(router)
    return jsonify(data), 200



# ==========================================================
#  OPTIONAL: FULL MONITOR DATA
# ==========================================================
@app.route('/api/monitor/<int:router_id>/full', methods=['GET'])
def monitor_full(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    return jsonify({
        "system": resources.get_system_health(router),
        "interfaces": resources.get_interface_list(router),
    })


# ==========================================================
#  IDS/IPS MONITOR
# ==========================================================
@app.route('/api/monitor/<int:router_id>/attacks', methods=['GET'])
def monitor_attacks(router_id):
    router = Router.query.get(router_id)

    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    data = security.get_threats(router)

    if isinstance(data, dict) and "error" in data:
        return jsonify(data), 500

    return jsonify(data), 200


# ==========================================================
#  DASHBOARD STATUS
# ==========================================================
@app.route('/api/status/dashboard', methods=['GET'])
def get_dashboard_status():
    routers = Router.query.all()

    total_routers = len(routers)
    online_count = sum(check_router_status(r) == "online" for r in routers)

    wa_gateway_status = "Active"

    notif_count = NotificationLog.query.count()

    latest_attacks = AttackLog.query.order_by(
        AttackLog.timestamp.desc()
    ).limit(10).all()

    latest_attacks_list = [a.to_dict() for a in latest_attacks]

    latest_blocked = BlockedIP.query.order_by(
        BlockedIP.timestamp.desc()
    ).limit(10).all()

    latest_blocked_list = [b.to_dict() for b in latest_blocked]

    return jsonify({
        "summary": {
            "totalRouters": total_routers,
            "onlineRouters": online_count,
            "waGatewayStatus": wa_gateway_status,
            "notificationLogCount": notif_count,
        },
        "latestAttacks": latest_attacks_list,
        "latestBlockedIPs": latest_blocked_list
    })


# ==========================================================
#  ATTACK LOGS
# ==========================================================
@app.route('/api/attacks', methods=['GET'])
def get_all_attacks():
    attacks = AttackLog.query.order_by(AttackLog.timestamp.desc()).all()

    data = []
    for a in attacks:
        item = a.to_dict()
        item["router_name"] = a.router.name if a.router else None
        data.append(item)

    return jsonify(data), 200


@app.route('/api/routers/<int:router_id>/attacks', methods=['GET'])
def get_attacks_by_router(router_id):
    router = Router.query.get(router_id)
    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    attacks = AttackLog.query.filter_by(router_id=router_id)\
        .order_by(AttackLog.timestamp.desc()).all()

    data = []
    for a in attacks:
        item = a.to_dict()
        item["router_name"] = router.name
        data.append(item)

    return jsonify(data), 200


# ==========================================================
#  BLOCKED IP
# ==========================================================
@app.route('/api/blocked', methods=['GET'])
def get_all_blocked():
    blocked_ips = BlockedIP.query.order_by(BlockedIP.timestamp.desc()).all()

    data = []
    for b in blocked_ips:
        item = b.to_dict()
        item["router_name"] = b.router.name if b.router else None
        data.append(item)

    return jsonify(data), 200


@app.route('/api/routers/<int:router_id>/blocked', methods=['GET'])
def get_blocked_by_router(router_id):
    router = Router.query.get(router_id)
    if not router:
        return jsonify({"error": "Router tidak ditemukan"}), 404

    blocked_ips = BlockedIP.query.filter_by(router_id=router_id)\
        .order_by(BlockedIP.timestamp.desc()).all()

    data = []
    for b in blocked_ips:
        item = b.to_dict()
        item["router_name"] = router.name
        data.append(item)

    return jsonify(data), 200


# ==========================================================
#  WA SEND COUNT
# ==========================================================
@app.route('/api/wa/count', methods=['GET'])
def get_wa_sent_count():
    total_count = NotificationLog.query.count()
    success_count = NotificationLog.query.filter_by(status="success").count()
    failed_count = NotificationLog.query.filter_by(status="failed").count()

    return jsonify({
        "success": True,
        "total_messages": total_count,
        "success_messages": success_count,
        "failed_messages": failed_count
    }), 200


# ==========================================================
#  POLLER BACKGROUND THREAD
# ==========================================================
def start_poller_background():
    t = threading.Thread(target=run_poller, args=(app,), daemon=True)
    t.start()
    print("[POLLING] Background poller started.")


if __name__ == '__main__':
    start_poller_background()
    app.run(host='0.0.0.0', port=5000, debug=True)
