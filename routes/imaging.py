from flask import Blueprint, request, jsonify
from config import get_db
from helpers.audit import log_action
from bson.objectid import ObjectId
from datetime import datetime

imaging_bp = Blueprint('imaging', __name__)
db = get_db()

@imaging_bp.route('/', methods=['POST'])
def add_imaging():
    data = request.json
    if 'scan_date' not in data:
        data['scan_date'] = datetime.utcnow()
    else:
        try:
            data['scan_date'] = datetime.fromisoformat(data['scan_date'].replace("Z", "+00:00"))
        except ValueError:
            data['scan_date'] = datetime.utcnow()

    result = db.medical_imaging.insert_one(data)
    log_action(data.get('radiologist'), 'radiologist', 'CREATE', 'medical_imaging', data.get('patient_id'))
    return jsonify({"message": "Imaging record added", "id": str(result.inserted_id)}), 201

@imaging_bp.route('/<patient_id>', methods=['GET'])
def get_imaging(patient_id):
    scans = list(db.medical_imaging.find({"patient_id": patient_id}))
    for s in scans:
        s['_id'] = str(s['_id'])
    
    log_action("system", "system", "READ", "medical_imaging", patient_id)
    return jsonify(scans), 200

@imaging_bp.route('/<id>', methods=['PUT'])
def update_imaging(id):
    data = request.json
    update_data = {}
    if 'findings' in data:
        update_data['findings'] = data['findings']
        
    result = db.medical_imaging.update_one({"_id": ObjectId(id)}, {"$set": update_data})
    
    if result.modified_count > 0:
        log_action("system", "system", "UPDATE", "medical_imaging", None)
        return jsonify({"message": "Imaging updated"}), 200
    return jsonify({"message": "Imaging not found or not modified"}), 404

@imaging_bp.route('/<id>', methods=['DELETE'])
def delete_imaging(id):
    result = db.medical_imaging.delete_one({"_id": ObjectId(id)})
    if result.deleted_count > 0:
        log_action("system", "system", "DELETE", "medical_imaging", None)
        return jsonify({"message": "Imaging deleted"}), 200
    return jsonify({"message": "Imaging not found"}), 404
