import os
import datetime
from dotenv import load_dotenv
import pymongo

load_dotenv()

MONGO_URI = os.getenv('MONGODB_URI')
db_client = pymongo.MongoClient(MONGO_URI)
a5_collection = db_client["UCI"]["CodeRed"]

current_log = datetime.datetime.now().strftime("%m_%d_%Y__%H_%M_%S")

log_val = { "log_id": current_log, "val": 69, "master": "73", "time_as_master": 5 }
a5_collection.insert_one(log_val)
