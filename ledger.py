from firebase_config import db
from datetime import datetime

def store_event(phone, message, event_type):

    data = {
        "phone": phone,
        "message": message,
        "event_type": event_type,
        "timestamp": datetime.utcnow()
    }

    db.collection("ledger_events").add(data)
    