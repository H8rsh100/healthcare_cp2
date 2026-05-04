from flask import Blueprint, request, jsonify
from config import get_db
from helpers.audit import log_action
from bson.objectid import ObjectId
from datetime import datetime

notes_bp = Blueprint('notes', __name__)
db = get_db()

@notes_bp.route('/', methods=['POST'])
def add_note():
    data = request.json
    if 'visit_date' not in data:
        data['visit_date'] = datetime.utcnow()
    else:
        try:
            # Attempt to parse date if string is provided
            data['visit_date'] = datetime.fromisoformat(data['visit_date'].replace("Z", "+00:00"))
        except ValueError:
            data['visit_date'] = datetime.utcnow()
            
    if 'follow_up' in data and isinstance(data['follow_up'], str):
        try:
            data['follow_up'] = datetime.fromisoformat(data['follow_up'].replace("Z", "+00:00"))
        except ValueError:
            pass

    result = db.doctor_notes.insert_one(data)
    log_action(data.get('doctor_id'), 'doctor', 'CREATE', 'doctor_notes', data.get('patient_id'))
    return jsonify({"message": "Note added", "id": str(result.inserted_id)}), 201

@notes_bp.route('/<patient_id>', methods=['GET'])
def get_notes(patient_id):
    notes = list(db.doctor_notes.find({"patient_id": patient_id}))
    for n in notes:
        n['_id'] = str(n['_id'])
    
    log_action("system", "system", "READ", "doctor_notes", patient_id)
    return jsonify(notes), 200

@notes_bp.route('/search', methods=['GET'])
def search_notes():
    query = request.args.get('q', '')
    if not query:
        return jsonify([]), 200
        
    # Use MongoDB $text index for searching
    results = list(db.doctor_notes.find({"$text": {"$search": query}}))
    for r in results:
        r['_id'] = str(r['_id'])
        
    log_action("system", "system", "READ", "doctor_notes_search", None)
    return jsonify(results), 200

@notes_bp.route('/<id>', methods=['PUT'])
def update_note(id):
    data = request.json
    # Only allow updating diagnosis and prescription per requirements
    update_data = {}
    if 'diagnosis' in data:
        update_data['diagnosis'] = data['diagnosis']
    if 'prescription' in data:
        update_data['prescription'] = data['prescription']
        
    result = db.doctor_notes.update_one({"_id": ObjectId(id)}, {"$set": update_data})
    
    if result.modified_count > 0:
        log_action("system", "system", "UPDATE", "doctor_notes", None)
        return jsonify({"message": "Note updated"}), 200
    return jsonify({"message": "Note not found or not modified"}), 404

@notes_bp.route('/<id>', methods=['DELETE'])
def delete_note(id):
    result = db.doctor_notes.delete_one({"_id": ObjectId(id)})
    if result.deleted_count > 0:
        log_action("system", "system", "DELETE", "doctor_notes", None)
        return jsonify({"message": "Note deleted"}), 200
    return jsonify({"message": "Note not found"}), 404
