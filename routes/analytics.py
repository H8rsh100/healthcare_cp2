from flask import Blueprint, jsonify
from config import get_db
from helpers.audit import log_action
from datetime import datetime, timedelta

analytics_bp = Blueprint('analytics', __name__)
db = get_db()

@analytics_bp.route('/avg-vitals', methods=['GET'])
def get_avg_vitals():
    # Last 24 hours
    last_24h = datetime.utcnow() - timedelta(hours=24)
    
    pipeline = [
        {"$match": {"timestamp": {"$gte": last_24h}}},
        {"$group": {
            "_id": "$patient_id",
            "avg_heart_rate": {"$avg": "$vitals.heart_rate"},
            "max_heart_rate": {"$max": "$vitals.heart_rate"},
            "total_readings": {"$sum": 1}
        }},
        {"$sort": {"avg_heart_rate": -1}}
    ]
    
    result = list(db.patient_vitals.aggregate(pipeline))
    log_action("system", "system", "READ", "patient_vitals_analytics", None)
    return jsonify(result), 200

@analytics_bp.route('/top-diagnoses', methods=['GET'])
def get_top_diagnoses():
    pipeline = [
        {"$group": {
            "_id": "$diagnosis",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    
    result = list(db.doctor_notes.aggregate(pipeline))
    log_action("system", "system", "READ", "doctor_notes_analytics", None)
    return jsonify(result), 200

@analytics_bp.route('/doctor-workload', methods=['GET'])
def get_doctor_workload():
    pipeline = [
        {"$group": {
            "_id": "$doctor_id",
            "total_visits": {"$sum": 1},
            "total_medicines": {
                "$sum": {
                    "$cond": {
                        "if": {"$isArray": "$prescription"},
                        "then": {"$size": "$prescription"},
                        "else": 0
                    }
                }
            }
        }},
        {"$sort": {"total_medicines": -1}}
    ]
    
    result = list(db.doctor_notes.aggregate(pipeline))
    log_action("system", "system", "READ", "doctor_workload_analytics", None)
    return jsonify(result), 200

@analytics_bp.route('/alert-summary', methods=['GET'])
def get_alert_summary():
    pipeline = [
        {"$group": {
            "_id": "$patient_id",
            "total_readings": {"$sum": 1},
            "alert_readings": {
                "$sum": {
                    "$cond": [{"$eq": ["$alert", True]}, 1, 0]
                }
            }
        }},
        {"$addFields": {
            "alert_rate_percentage": {
                "$multiply": [
                    {"$divide": ["$alert_readings", "$total_readings"]},
                    100
                ]
            }
        }}
    ]
    
    result = list(db.patient_vitals.aggregate(pipeline))
    log_action("system", "system", "READ", "alert_summary_analytics", None)
    return jsonify(result), 200
