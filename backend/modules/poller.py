import time
from models import Router
from modules.security import get_threats

POLL_INTERVAL = 5

def run_poller(app):
    while True:
        try:
            with app.app_context():
                routers = Router.query.all()
                for r in routers:
                    get_threats(r)
        except Exception:
            pass
        
        time.sleep(POLL_INTERVAL)