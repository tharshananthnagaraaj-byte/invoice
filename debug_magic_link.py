"""
Magic Link Debug Script
Tests the verify endpoint and displays actual errors
"""
import requests
import json
import sys

# Configuration
BACKEND_URL = "http://127.0.0.1:8000"
FRONTEND_URL = "http://localhost:3000"

# Test data
TEST_PAYLOAD = {
    "email": "test@hospital.com",
    "hospitalID": "AIGG",
    "patientID": "KSUSQAH4",
    "visitID": "001"
}

print("=" * 70)
print("MAGIC LINK DEBUG - Step by Step")
print("=" * 70)

# Step 1: Check backend connectivity
print("\n[1] Checking Backend Connectivity...")
try:
    response = requests.get(f"{BACKEND_URL}/docs", timeout=5)
    print(f"    ✓ Backend is running (status: {response.status_code})")
except requests.exceptions.ConnectionError:
    print(f"    ✗ CRITICAL: Cannot connect to {BACKEND_URL}")
    print(f"    Ensure backend is running: python -m uvicorn api:app --host 127.0.0.1 --port 8000")
    sys.exit(1)

# Step 2: Generate magic link
print("\n[2] Generating Magic Link...")
try:
    response = requests.post(
        f"{BACKEND_URL}/api/magic-link/send",
        json=TEST_PAYLOAD,
        timeout=10
    )
    print(f"    Status: {response.status_code}")
    
    data = response.json()
    print(f"    Response keys: {list(data.keys())}")
    
    if response.status_code != 200:
        print(f"    ✗ Error: {data}")
        sys.exit(1)
    
    token = data.get("token")
    if not token:
        print(f"    ✗ No token in response: {data}")
        sys.exit(1)
    
    print(f"    ✓ Token generated: {token[:50]}...")
    
except Exception as e:
    print(f"    ✗ Error: {e}")
    sys.exit(1)

# Step 3: Test verify endpoint
print("\n[3] Testing Verify Endpoint...")
try:
    response = requests.get(
        f"{BACKEND_URL}/api/magic-link/verify",
        params={"token": token},
        timeout=10
    )
    
    print(f"    Status: {response.status_code}")
    data = response.json()
    print(f"    Response: {json.dumps(data, indent=2)}")
    
    if response.status_code == 200:
        print(f"    ✓ Token verification successful!")
    else:
        print(f"    ✗ Verification failed")
    
except Exception as e:
    print(f"    ✗ Error: {e}")
    sys.exit(1)

# Step 4: Show the browser link
print("\n[4] Frontend Link to Test:")
frontend_link = f"{FRONTEND_URL}/?magicToken={token}"
print(f"    {frontend_link}")

print("\n" + "=" * 70)
print("INSTRUCTIONS:")
print("=" * 70)
print("1. Copy the link above")
print("2. Open it in browser")
print("3. Open DevTools (F12) → Console")
print("4. Look for any errors related to:")
print("   - API calls failing")
print("   - CORS errors")
print("   - 'verifyMagicToken' errors")
print("5. Share what you see in the console")
print("=" * 70)
