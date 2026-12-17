import os
from dotenv import load_dotenv
import requests
import json
import pandas as pd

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

#Convert JSON-response in a python dictionary
result = response.json()

#Extract CSV-content from the API-response
csv_data = result["Object"]["Content"]

#Save raw data as a csv-file
with open("data/vpi_raw.csv", "w", encoding="utf-8") as file:
    file.write(csv_data)

print("Die Rohdaten wurdene erfolgreich gespeichert.")

#Save the table as a DataFrame
df = pd.read_csv("data/vpi_raw.csv", sep=";")

print(df.head())
