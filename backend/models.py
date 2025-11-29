from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pytz

db = SQLAlchemy()

# ===========================
# Helper Timezone Indonesia
# ===========================
def now_jkt():
    return datetime.now(pytz.timezone("Asia/Jakarta"))


# ===========================
# 1. ROUTER MODEL
# ===========================
class Router(db.Model):
    __tablename__ = 'routers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    host = db.Column(db.String(50), nullable=False)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(50), nullable=False)
    port = db.Column(db.Integer, default=8728)
    use_ssl = db.Column(db.Boolean, default=False)

    wa_number = db.Column(db.String(20), nullable=True)

    # Cascade FIX → jika router dihapus, semua log ikut terhapus
    attack_logs = db.relationship(
        "AttackLog", backref="router", lazy=True,
        cascade="all, delete-orphan"
    )

    blocked_ips = db.relationship(
        "BlockedIP", backref="router", lazy=True,
        cascade="all, delete-orphan"
    )

    notif_logs = db.relationship(
        "NotificationLog", backref="router", lazy=True,
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "host": self.host,
            "port": self.port,
            "ssl": self.use_ssl,
            "wa_number": self.wa_number
        }


# ===========================
# 2. ATTACK LOG MODEL
# ===========================
class AttackLog(db.Model):
    __tablename__ = "attack_logs"

    id = db.Column(db.Integer, primary_key=True)
    router_id = db.Column(db.Integer, db.ForeignKey('routers.id'), nullable=False)

    attack_type = db.Column(db.String(50), nullable=False)
    src_ip = db.Column(db.String(50), nullable=False)
    detail = db.Column(db.String(255))
    
    timestamp = db.Column(db.DateTime, default=now_jkt)

    blocked = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "router_id": self.router_id,
            "attack_type": self.attack_type,
            "src_ip": self.src_ip,
            "detail": self.detail,
            "timestamp": self.timestamp.isoformat(),
            "blocked": self.blocked
        }


# ===========================
# 3. BLOCKED IP MODEL
# ===========================
class BlockedIP(db.Model):
    __tablename__ = "blocked_ips"

    id = db.Column(db.Integer, primary_key=True)
    router_id = db.Column(db.Integer, db.ForeignKey('routers.id'), nullable=False)

    ip_address = db.Column(db.String(50), nullable=False)
    reason = db.Column(db.String(100), default="Detected attack")

    timestamp = db.Column(db.DateTime, default=now_jkt)

    def to_dict(self):
        return {
            "id": self.id,
            "router_id": self.router_id,
            "ip_address": self.ip_address,
            "reason": self.reason,
            "timestamp": self.timestamp.isoformat()
        }


# ===========================
# 4. NOTIFICATION LOG MODEL
# ===========================
class NotificationLog(db.Model):
    __tablename__ = "notification_logs"

    id = db.Column(db.Integer, primary_key=True)
    router_id = db.Column(db.Integer, db.ForeignKey('routers.id'))

    target_number = db.Column(db.String(20), nullable=False)
    message = db.Column(db.String(255))
    status = db.Column(db.String(20))  # success/failed

    timestamp = db.Column(db.DateTime, default=now_jkt)

    def to_dict(self):
        return {
            "id": self.id,
            "router_id": self.router_id,
            "target_number": self.target_number,
            "message": self.message,
            "status": self.status,
            "timestamp": self.timestamp.isoformat()
        }
