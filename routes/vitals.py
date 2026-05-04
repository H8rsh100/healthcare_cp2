from flask import Blueprint, request, jsonify
from config import get_db
from helpers.audit import log_action
from bson.objectid import ObjectId
from datetime import datetime

vitals_bp = Blueprint('vitals', __name__)
db = get_db()

@vitals_bp.route('/', methods=['POST'])
def add_vitals():
    data = request.json
    data['timestamp'] = datetime.utcnow()
    
    # Auto-calculate alert if any reading is abnormal
    vitals = data.get('vitals', {})
    hr = vitals.get('heart_rate', 0)
    sys = vitals.get('blood_pressure', {}).get('systolic', 0)
    dia = vitals.get('blood_pressure', {}).get('diastolic', 0)
    spo2 = vitals.get('spo2', 100)
    temp = vitals.get('temperature', 98.6)
    
    alert = hr > 100 or hr < 60 or sys > 140 or sys < 90 or dia > 90 or dia < 60 or spo2 < 95 or temp > 100.4
    data['alert'] = alert

    result = db.patient_vitals.insert_one(data)
    log_action(data.get('recorded_by'), 'user', 'CREATE', 'patient_vitals', data.get('patient_id'))
    
    return jsonify({"message": "Vitals added", "id": str(result.inserted_id)}), 201

@vitals_bp.route('/<patient_id>', methods=['GET'])
def get_vitals(patient_id):
    vitals = list(db.patient_vitals.find({"patient_id": patient_id}))
    for v in vitals:
        v['_id'] = str(v['_id'])
    
    # Simple hardcoded user for audit log in GET
    log_action("system", "system", "READ", "patient_vitals", patient_id)
    return jsonify(vitals), 200

@vitals_bp.route('/<id>', methods=['PUT'])
def update_vitals(id):
    data = request.json
    result = db.patient_vitals.update_one({"_id": ObjectId(id)}, {"$set": data})
    
    if result.modified_count > 0:
        log_action("system", "system", "UPDATE", "patient_vitals", None)
        return jsonify({"message": "Vitals updated"}), 200
    return jsonify({"message": "Vitals not found or not modified"}), 404

@vitals_bp.route('/<id>', methods=['DELETE'])
def delete_vitals(id):
    result = db.patient_vitals.delete_one({"_id": ObjectId(id)})
    if result.deleted_count > 0:
        log_action("system", "system", "DELETE", "patient_vitals", None)
        return jsonify({"message": "Vitals deleted"}), 200
    return jsonify({"message": "Vitals not found"}), 404
