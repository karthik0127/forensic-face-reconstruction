
import requests
import json

API_KEY = "sk-XlxLX4aaoWyCPcaVkYhVrgab7XYS11chfNdZIXSuVwXJukKo"
BASE_URL = "https://apihub.agnes-ai.com/v1"

def test_generate():
    url = f"{BASE_URL}/images/generations"
    prompt = "realistic portrait of a cat"

    payload = {
        "model": "agnes-image-2.0-flash",
        "prompt": prompt,
        "size": "1024x1024",
        "extra_body": {
            "response_format": "url"
        }
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    print("Sending request...")
    response = requests.post(url, headers=headers, json=payload)

    print(f"Status code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    test_generate()
