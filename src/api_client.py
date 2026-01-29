import requests
import time
from src.config import API_URL, API_KEY, TIMEOUT

def call_convert_api(address):
    headers = {"x-api-key": API_KEY, "Content-Type": "application/json"}
    payload = {"address": address}
    max_retries = 3
    
    for attempt in range(max_retries):
        start_time = time.time()
        try:
            response = requests.post(API_URL, json=payload, headers=headers, timeout=TIMEOUT)
            duration = round(time.time() - start_time, 2)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'new_address': data.get('address_new', ''),
                    'status': 'success',
                    'response_time': duration
                }
            
            last_error = f"Error {response.status_code}: {response.reason}"
            
        except Exception as e:
            duration = round(time.time() - start_time, 2)
            last_error = f"Exception: {str(e)}"
        
        if attempt < max_retries - 1:
            time.sleep(1)

    return {
        'new_address': last_error, 
        'status': last_error, 
        'response_time': duration
    }