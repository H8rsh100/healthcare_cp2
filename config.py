import os
from pymongo import MongoClient

class Config:
    # Use environment variable or default to local MongoDB
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    DATABASE_NAME = os.getenv("MONGO_DB", "healthcare_db")

def get_db():
    client = MongoClient(Config.MONGO_URI)
    return client[Config.DATABASE_NAME]
