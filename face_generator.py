import requests
import os
import time
import base64

API_KEY = "sk-XlxLX4aaoWyCPcaVkYhVrgab7XYS11chfNdZIXSuVwXJukKo"
BASE_URL = "https://apihub.agnes-ai.com/v1"

def generate_face(description):
    url = f"{BASE_URL}/images/generations"
    prompt = f"realistic portrait of {description}, ultra detailed face, front view, natural lighting, 4k, sharp focus"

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

    try:
        print("Generating image...")

        response = requests.post(url, headers=headers, json=payload)

        print("Status:", response.status_code)

        if response.status_code == 200:
            os.makedirs("generated", exist_ok=True)

            data = response.json()
            image_url = data["data"][0]["url"]
            
            # Download the image from the URL
            image_response = requests.get(image_url)
            image_bytes = image_response.content

            filename = f"face_{int(time.time())}.jpg"
            filepath = os.path.join("generated", filename)

            with open(filepath, "wb") as f:
                f.write(image_bytes)

            print("Saved:", filepath)
            return filename

        else:
            print("Error:", response.text)
            return None

    except Exception as e:
        print("Exception:", e)
        return None