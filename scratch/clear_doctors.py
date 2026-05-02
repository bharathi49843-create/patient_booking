from pymongo import MongoClient

try:
    client = MongoClient("mongodb://localhost:27017/")
    db = client["medibook_db"]
    doctors_collection = db["doctors"]
    
    result = doctors_collection.delete_many({})
    print(f"Successfully deleted {result.deleted_count} doctor records from MongoDB.")
    
    # Also clear reviews related to doctors
    reviews_collection = db["reviews"]
    result_reviews = reviews_collection.delete_many({})
    print(f"Successfully deleted {result_reviews.deleted_count} review records.")
    
except Exception as e:
    print(f"Error: {e}")
