import os
import time
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# Initialize MongoDB connection
mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
mongo_db = os.getenv('MONGO_DB', 'mvc_demo')

client = MongoClient(mongo_uri)
db = client[mongo_db]

class Model:    
    def __init__(self, collection_name):
        self.db = db
        self.collection = getattr(db, collection_name)
    
    def create(self, data):
        if not data.get("timestamp"):
            data["timestamp"] = int(time.time() * 1000)
        
        result = self.collection.insert_one(data)
        return {"id": str(result.inserted_id)}
       
    def find_one(self, filter_criteria):
        """Find a single document"""
        return self.collection.find_one(filter_criteria)
    
    def find_many(self, filter_criteria):
        """Find multiple documents"""
        return list(self.collection.find(filter_criteria, {"_id": 0}))
