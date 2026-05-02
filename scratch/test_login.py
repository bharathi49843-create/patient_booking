import requests

BASE_URL = "http://127.0.0.1:5000"

def test_login(role, username, password):
    print(f"Testing login for {role} ({username})...")
    session = requests.Session()
    data = {
        "role": role,
        "username": username,
        "password": password
    }
    response = session.post(f"{BASE_URL}/login", data=data, allow_redirects=False)
    
    if response.status_code == 302:
        print(f"SUCCESS: Redirected to {response.headers.get('Location')}")
        # Verify session
        session_res = session.get(f"{BASE_URL}/api/session")
        print(f"Session data: {session_res.json()}")
    else:
        print(f"FAILED: Status Code {response.status_code}")
        if response.status_code == 200:
            print("Response contains error message (likely invalid credentials)")

if __name__ == "__main__":
    # Test Admin
    test_login("admin", "admin", "password123")
    
    # Test Doctor (Seeded)
    test_login("doctor", "sneha", "doc123")
    
    # Test Patient (Auto-registered)
    test_login("patient", "test@example.com", "pass123")
