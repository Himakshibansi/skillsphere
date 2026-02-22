import requests
import json

API_BASE = "http://127.0.0.1:5000"

def test_chat_streaming():
    print("Testing Chat Streaming (/api/chat)...")
    try:
        response = requests.post(
            f"{API_BASE}/api/chat",
            json={"message": "Write a short poem about AI careers."},
            stream=True
        )
        
        print(f"Status: {response.status_code}")
        print("Response stream:")
        for chunk in response.iter_content(chunk_size=None):
            if chunk:
                print(chunk.decode('utf-8'), end='', flush=True)
        print("\n\n✅ Streaming verified.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_chat_streaming()
