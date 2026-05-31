from pymongo import MongoClient
from decouple import config
ConnectionString=config('CONNECTION_STRING')
client=MongoClient("mongodb://localhost:27017/")
# client=MongoClient(ConnectionString)
db=client['pharmacy']