from config import get_db
import pymongo
from datetime import datetime, timedelta

db = get_db()

def setup_indexes():
    print("Dropping existing collections to reset state...")
    db.patient_vitals.drop()
    db.doctor_notes.drop()
    db.medical_imaging.drop()
    db.audit_logs.drop()

    print("Creating indexes...")
    # Single field indexes
    db.patient_vitals.create_index("patient_id")
    db.doctor_notes.create_index("patient_id")

    # Compound index
    db.patient_vitals.create_index([("patient_id", pymongo.ASCENDING), ("timestamp", pymongo.DESCENDING)])

    # Text index
    db.doctor_notes.create_index([("notes", pymongo.TEXT), ("diagnosis", pymongo.TEXT)])

    # TTL index
    db.audit_logs.create_index("timestamp", expireAfterSeconds=7776000)

    print("Indexes created successfully.")

def seed_data():
    print("Seeding data...")
    
    # 1. Patient Vitals
    vitals_data = [
        {
            "patient_id": "P001",
            "recorded_by": "N101",
            "timestamp": datetime.utcnow() - timedelta(hours=2),
            "vitals": {"heart_rate": 72, "blood_pressure": {"systolic": 120, "diastolic": 80}, "spo2": 98, "temperature": 98.6},
            "alert": False
        },
        {
            "patient_id": "P001",
            "recorded_by": "N101",
            "timestamp": datetime.utcnow() - timedelta(hours=1),
            "vitals": {"heart_rate": 105, "blood_pressure": {"systolic": 130, "diastolic": 85}, "spo2": 96, "temperature": 99.1},
            "alert": True # high heart rate
        },
        {
            "patient_id": "P002",
            "recorded_by": "D202",
            "timestamp": datetime.utcnow() - timedelta(minutes=30),
            "vitals": {"heart_rate": 65, "blood_pressure": {"systolic": 110, "diastolic": 70}, "spo2": 99, "temperature": 98.2},
            "alert": False
        },
        {
            "patient_id": "P003",
            "recorded_by": "N102",
            "timestamp": datetime.utcnow() - timedelta(hours=5),
            "vitals": {"heart_rate": 110, "blood_pressure": {"systolic": 145, "diastolic": 95}, "spo2": 94, "temperature": 101.2},
            "alert": True # multiple abnormal readings
        },
        {
            "patient_id": "P003",
            "recorded_by": "D205",
            "timestamp": datetime.utcnow(),
            "vitals": {"heart_rate": 85, "blood_pressure": {"systolic": 135, "diastolic": 88}, "spo2": 97, "temperature": 99.5},
            "alert": False
        }
    ]
    db.patient_vitals.insert_many(vitals_data)
    for v in vitals_data:
        db.audit_logs.insert_one({"timestamp": datetime.utcnow(), "user_id": "system_seed", "role": "admin", "action": "CREATE", "collection_accessed": "patient_vitals", "patient_id": v["patient_id"], "status": "success"})

    # 2. Doctor Notes
    notes_data = [
        {
            "patient_id": "P001",
            "doctor_id": "D201",
            "visit_date": datetime.utcnow() - timedelta(days=1),
            "diagnosis": "Viral Fever",
            "notes": "Patient experiencing high temperature and fatigue.",
            "prescription": [
                {"medicine": "Paracetamol 500mg", "dose": "1 tablet", "frequency": "3 times a day", "duration": "5 days"},
                {"medicine": "Vitamin C", "dose": "1 tablet", "frequency": "1 time a day", "duration": "10 days"}
            ],
            "follow_up": datetime.utcnow() + timedelta(days=5)
        },
        {
            "patient_id": "P002",
            "doctor_id": "D202",
            "visit_date": datetime.utcnow() - timedelta(days=10),
            "diagnosis": "Routine Checkup",
            "notes": "All vitals normal. Patient is healthy.",
            "prescription": [],
            "follow_up": datetime.utcnow() + timedelta(days=180)
        },
        {
            "patient_id": "P003",
            "doctor_id": "D205",
            "visit_date": datetime.utcnow() - timedelta(days=2),
            "diagnosis": "Hypertension",
            "notes": "Elevated blood pressure observed. Advised low salt diet.",
            "prescription": [
                {"medicine": "Amlodipine 5mg", "dose": "1 tablet", "frequency": "1 time a day", "duration": "30 days"},
                {"medicine": "Lisinopril 10mg", "dose": "1 tablet", "frequency": "1 time a day", "duration": "30 days"}
            ],
            "follow_up": datetime.utcnow() + timedelta(days=14)
        },
        {
            "patient_id": "P003",
            "doctor_id": "D205",
            "visit_date": datetime.utcnow() - timedelta(days=1),
            "diagnosis": "Hypertension and Mild Anxiety",
            "notes": "Patient complains of stress. BP slightly high.",
            "prescription": [
                {"medicine": "Amlodipine 5mg", "dose": "1 tablet", "frequency": "1 time a day", "duration": "30 days"},
                {"medicine": "Diazepam 2mg", "dose": "1 tablet", "frequency": "As needed", "duration": "10 days"}
            ],
            "follow_up": datetime.utcnow() + timedelta(days=7)
        }
    ]
    db.doctor_notes.insert_many(notes_data)
    for n in notes_data:
        db.audit_logs.insert_one({"timestamp": datetime.utcnow(), "user_id": "system_seed", "role": "admin", "action": "CREATE", "collection_accessed": "doctor_notes", "patient_id": n["patient_id"], "status": "success"})


    # 3. Medical Imaging
    imaging_data = [
        {
            "patient_id": "P001",
            "scan_type": "X-Ray",
            "body_part": "Chest",
            "scan_date": datetime.utcnow() - timedelta(days=1),
            "radiologist": "R301",
            "findings": "Clear lungs, no signs of infection or pneumonia.",
            "tags": ["chest", "xray", "clear"]
        },
        {
            "patient_id": "P003",
            "scan_type": "MRI",
            "body_part": "Brain",
            "scan_date": datetime.utcnow() - timedelta(days=7),
            "radiologist": "R302",
            "findings": "Normal brain scan, no abnormalities detected.",
            "tags": ["mri", "brain", "normal"]
        },
        {
            "patient_id": "P002",
            "scan_type": "Ultrasound",
            "body_part": "Abdomen",
            "scan_date": datetime.utcnow() - timedelta(days=3),
            "radiologist": "R301",
            "findings": "Mild fatty liver. Other organs appear normal.",
            "tags": ["ultrasound", "abdomen", "fatty liver"]
        }
    ]
    db.medical_imaging.insert_many(imaging_data)
    for i in imaging_data:
        db.audit_logs.insert_one({"timestamp": datetime.utcnow(), "user_id": "system_seed", "role": "admin", "action": "CREATE", "collection_accessed": "medical_imaging", "patient_id": i["patient_id"], "status": "success"})


    print("Seed data inserted.")

if __name__ == "__main__":
    setup_indexes()
    seed_data()
    print("Database initialization complete.")
