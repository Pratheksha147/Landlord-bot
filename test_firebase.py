from firebase_config import db

data = {
    "message": "Hello Firebase",
    "type": "test"
}

db.collection("test_collection").add(data)

print("Data added successfully")