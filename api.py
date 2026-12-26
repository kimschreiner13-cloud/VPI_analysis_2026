import os
from pathlib import Path
from dotenv import load_dotenv
import requests

BASE_URL = "https://genesis.destatis.de/genesisWS/rest/2020/"
RAW_FILE = Path(__file__).resolve().parent / "data" / "vpi_raw.csv"

#Name of the last created background task (see commented code at the bottom)
result_name = "61111-0004_500330341"


def fetch_raw_data():
    #Only call the API if the raw data file (vpi_raw.csv) is not cached yet
    if RAW_FILE.exists():
        print(f"Cached raw data already exists: {RAW_FILE}")
        return

    load_dotenv()
    username = os.getenv("GENESIS_USERNAME")
    password = os.getenv("GENESIS_PASSWORD")

    #Stop early if credentials are missing in .env
    if not username or not password:
        raise ValueError("Missing GENESIS_USERNAME or GENESIS_PASSWORD in .env")

    #HTTP-header with access data and Content-Type
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "username": username,
        "password": password,
    }

    #Call the result from the background task
    result_data = {
        "name": result_name,
        "area": "all",
        "language": "de",
    }

    result_response = requests.post(
        BASE_URL + "data/result", #API-endpoint to call a result
        headers=headers,
        data=result_data,
        timeout=30,
    )

    print("HTTP Status Code:", result_response.status_code) #HTTP status of the request
    result_response.raise_for_status()
    result_json = result_response.json()

    print("\nAPI Status:")
    print(result_json.get("Status")) #status included in the API response

    #Read data from the API-response
    api_object = result_json.get("Object")
    csv_data = api_object.get("Content") if isinstance(api_object, dict) else None

    #Only save the CSV if valid content was returned
    if isinstance(csv_data, str) and csv_data.strip():
        RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(RAW_FILE, "w", encoding="utf-8") as file:
            file.write(csv_data)
        print("Raw data successfully saved.")
    else:
        raise RuntimeError(f"No CSV content in API response. Status: {result_json.get('Status')}")


if __name__ == "__main__":
    fetch_raw_data()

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