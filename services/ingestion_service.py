from models.db import Model

class IngestionService:    
    def __init__(self):
        self.model = Model("userdata")

    def create_session(self, session_data: dict) -> dict:
        try:
            session_data["collection_type"] = "session"
            
            result = self.model.create(session_data)
            return {
                "ok": True,
                "created": True,
                "id": result["id"]
            }
        except Exception as e:
            raise Exception(f"Failed to create session: {str(e)}")

    def record_event(self, event_data: dict) -> dict:
        try:
            event_data["collection_type"] = "event"
            
            result = self.model.create(event_data)
            return {
                "ok": True,
                "eventId": result["id"]
            }
        except Exception as e:
            raise ValueError(f"Failed to record event: {str(e)}")
    
    def get_session_events(self, session_id: str) -> list:
        try:
            return self.model.find_many({"sessionId": session_id, "collection_type": "event"})
        except Exception as e:
            raise ValueError(f"Failed to retrieve events: {str(e)}")
        
    def get_analytics(self):
        try:
            records = self.model.find_many(({"collection_type":"event"}))
            counts = {}
            for record in records:
                if "event" in record and "key" in record["event"]:
                    key = record["event"]["key"]
                    counts[key] = counts.get(key, 0) + 1
            
            sorted_counts = sorted(counts.items(), key=lambda x:x[1], reverse=True)[:20]
            return {
                'labels': [item[0] for item in sorted_counts],
                'values': [item[1] for item in sorted_counts],
                'total_events': len(records)
            }
            
        except Exception as e:
            raise ValueError(f"Failed to retrieve events: {str(e)}")
    