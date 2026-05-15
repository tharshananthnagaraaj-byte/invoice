"""
Magic Link Test Script
Tests the full billing flow with magic link generation
"""
import requests
import json
from urllib.parse import urlencode

# Configuration
BACKEND_URL = "http://127.0.0.1:8000"
FRONTEND_URL = "http://localhost:3000"

# Test data
MAGIC_LINK_PAYLOAD = {
    "email": "tharshananth969@gmail.com",
    "hospitalID": "AIGG",
    "patientID": "KSUSQAH4",
    "visitID": "001"
}

print("=" * 70)
print("MAGIC LINK GENERATION & FLOW TEST")
print("=" * 70)

print("\n[STEP 1] Sending magic link generation request...")
print(f"URL: POST {BACKEND_URL}/api/magic-link/send")
print(f"Payload: {json.dumps(MAGIC_LINK_PAYLOAD, indent=2)}")

try:
    response = requests.post(
        f"{BACKEND_URL}/api/magic-link/send",
        json=MAGIC_LINK_PAYLOAD,
        timeout=10
    )
    
    print(f"\n[RESPONSE] Status Code: {response.status_code}")
    
    # Display response
    try:
        response_json = response.json()
        print(f"Response: {json.dumps(response_json, indent=2)}")
        
        # Extract magic token
        if response.status_code == 200:
            magic_token = response_json.get("magicToken") or response_json.get("token")
            
            if magic_token:
                print("\n" + "=" * 70)
                print("[STEP 2] Magic link generated successfully! ✓")
                print("=" * 70)
                print(f"\nMagic Token: {magic_token}")
                
                # Build the frontend link
                frontend_link = f"{FRONTEND_URL}/?magicToken={magic_token}"
                
                print("\n" + "=" * 70)
                print("[STEP 3] Frontend Link (Open in Browser)")
                print("=" * 70)
                print(f"\n{frontend_link}\n")
                
                print("=" * 70)
                print("NEXT STEPS:")
                print("=" * 70)
                print("1. Copy the link above")
                print("2. Open it in your browser")
                print("3. You should be logged in and see the billing flow")
                print("=" * 70)
            else:
                print("\n✗ ERROR: No magic token in response")
                print("Available keys:", list(response_json.keys()))
        else:
            print(f"\n✗ ERROR: Status code {response.status_code}")
            
    except json.JSONDecodeError:
        print(f"Response (text): {response.text}")
        
except requests.exceptions.ConnectionError as e:
    print(f"\n✗ CONNECTION ERROR")
    print(f"   Cannot connect to {BACKEND_URL}")
    print(f"   Ensure backend is running: python -m uvicorn api:app --host 127.0.0.1 --port 8000")
    print(f"   Error: {e}")
    
except requests.exceptions.Timeout:
    print(f"\n✗ TIMEOUT: Backend took too long to respond")
    print(f"   Ensure backend server is running on {BACKEND_URL}")
    
except Exception as e:
    print(f"\n✗ ERROR: {type(e).__name__}: {e}")

print("\n")
