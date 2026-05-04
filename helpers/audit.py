from datetime import datetime
from config import get_db

db = get_db()

def log_action(user_id, role, action, collection_accessed, patient_id=None, status="success"):
    """
    Automatically inserts an audit log into the database.
    """
    log_entry = {
        "timestamp": datetime.utcnow(),
        "user_id": user_id,
        "role": role,
        "action": action,
        "collection_accessed": collection_accessed,
        "patient_id": patient_id,
        "status": status
    }
    
    try:
        db.audit_logs.insert_one(log_entry)
    except Exception as e:
        print(f"Failed to write audit log: {e}")
