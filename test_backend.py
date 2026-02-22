import requests # type: ignore
import json

API_BASE = "http://127.0.0.1:5000"

def test_endpoint(name, method, endpoint, data=None):
    print(f"Testing {name} ({endpoint})...")
    try:
        if method == "POST":
            response = requests.post(f"{API_BASE}{endpoint}", json=data)
        else:
            response = requests.get(f"{API_BASE}{endpoint}")
        
        if response.status_code in [200, 201]:
            print(f"✅ Success: {response.status_code}")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"❌ Failed: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ Error: {e}")
    print("-" * 30)

if __name__ == "__main__":
    # Test Sign Up
    test_endpoint("Sign Up", "POST", "/api/signup", {
        "firstName": "Real", "lastName": "User", "email": "real@example.com", "role": "Student", "password": "pass"
    })
    
    # Test Sign In
    test_endpoint("Sign In", "POST", "/api/signin", {
        "email": "real@example.com", "password": "pass"
    })
    
    # Test Parse Skills
    test_endpoint("Parse Skills", "POST", "/api/parse-skills", {
        "history": "I worked as a Python developer at Google.", "skills": "JavaScript, React", "email": "real@example.com"
    })
    
    # Test Entropy Analysis
    test_endpoint("Entropy Analysis", "POST", "/api/entropy-analysis", {
        "profile": {"skills": "Python, JavaScript, AI", "email": "real@example.com"}
    })
    
    # Test Career Recommend
    test_endpoint("Career Recommend", "POST", "/api/career-recommend", {"profile": {"email": "real@example.com"}})
    
    # Test Scholarship Match
    test_endpoint("Scholarship Match", "POST", "/api/scholarship-match", {"profile": {"email": "real@example.com"}})
    
    # Test Counselor Match
    test_endpoint("Counselor Match", "POST", "/api/counselor-match", {"geo": {"lat": 12.9716, "lng": 77.5946}, "email": "real@example.com"})
    
    # Test Chat
    test_endpoint("Chat", "POST", "/api/chat", {"message": "hello"})
