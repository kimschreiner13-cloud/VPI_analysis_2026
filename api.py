import os
from dotenv import load_dotenv
import requests
import pandas as pd

load_dotenv()
USERNAME = os.getenv("GENESIS_USERNAME")
PASSWORD = os.getenv("GENESIS_PASSWORD")
BASE_URL = "https://genesis.destatis.de/genesisWS/rest/2020/"

#HTTP-header with access data and Content-Type
headers = {
    "Content-Type":"application/x-www-form-urlencoded",
    "username":USERNAME,
    "password": PASSWORD
}

print("Benutzername vorhanden:", USERNAME is not None)
print("Passwort vorhanden:", PASSWORD is not None)

#Name of the last created background task (see commented code at the bottom)
result_name = "61111-0004_500330341"

#Call the result from the background task
result_data = {
    "name": result_name,
    "area": "all",
    "language": "de"
}

result_response = requests.post(
    BASE_URL + "data/result", #API-endpoint to call a result
    headers=headers,
    data=result_data
)

print("HTTP Status Code:", result_response.status_code) #HTTP status of the request
result_response.raise_for_status()
result_json = result_response.json()

print("\nAPI Status:")
print(result_json.get("Status")) #status included in the API response

#Read data from the API-response
api_object = result_json.get("Object")

if isinstance(api_object, dict):

    csv_data = api_object.get("Content")

    #Save CSV-file
    with open("data/vpi_raw.csv", "w", encoding="utf-8") as file:
        file.write(csv_data)

        print("Raw data successfully saved.")

'''
#Request call
#Information for the data
data = {
    "name":"61111-0004",
    "area":"all",
    "language":"de",
    "startyear":"1991",
    "endyear":"2026",
    "job":"true"
}

#The actual request
response = requests.post(
    BASE_URL + "data/table", #API-endpoint to request a table
    headers=headers,
    data=data
)

result = response.json()
'''