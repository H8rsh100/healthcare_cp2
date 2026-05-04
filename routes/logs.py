from flask import Blueprint, request, jsonify
from config import get_db

logs_bp = Blueprint('logs', __name__)
db = get_db()

@logs_bp.route('/', methods=['GET'])
def get_logs():
    query = {}
    
    user_id = request.args.get('user_id')
    if user_id:
        query['user_id'] = user_id
        
    action = request.args.get('action')
    if action:
        query['action'] = action
        
    logs = list(db.audit_logs.find(query).sort("timestamp", -1))
    for log in logs:
        log['_id'] = str(log['_id'])
        
    return jsonify(logs), 200
