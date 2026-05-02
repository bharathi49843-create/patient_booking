from pymongo import MongoClient

def reset_collections():
    try:
        client = MongoClient("mongodb://localhost:27017/")
        db = client["medibook_db"]
        
        # Clear doctors to re-seed with hashed passwords
        print("Clearing doctors collection...")
        db["doctors"].delete_many({})
        
        # Clear users (patients) to ensure new ones have hashed passwords
        print("Clearing users collection...")
        db["users"].delete_many({})
        
        print("Reset complete. Restart the app to re-seed.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    reset_collections()
