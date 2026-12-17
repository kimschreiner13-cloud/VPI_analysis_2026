import os
from dotenv import load_dotenv
import requests
import json

load_dotenv()

BASE_URL = "https://genesis.destatis.de/genesisWS/rest/2020/"

#HTTP-header mit with access data and Content-Type
headers = {
    "Content-Type":"application/x-www-form-urlencoded",
    "username":os.getenv("TOKEN"),
    "password":""
}

#Information for the data
data = {
    "name":"61111-0004",
    "area":"all",
    "language":"de"
}

#The actual request
response = requests.post(
    BASE_URL+"data/table",
    headers=headers,
    data=data
)

print("HTTP Status Code:", response.status_code)
print("API Response:")
print(response.text)
