import requests
import json

API_BASE = "http://127.0.0.1:5000"

def test_persona_behavior():
    print("Testing Persona Behavior...")
    
    messages = [
        "Hi, I'm a student interested in AI careers.",
        "I'm 19 and have some Python skills.",
        "Give me some career recommendations."
    ]
    
    for msg in messages:
        print(f"\nUser: {msg}")
        response = requests.post(
            f"{API_BASE}/api/chat",
            json={"message": msg},
            stream=True
        )
        print("Bot: ", end="", flush=True)
        for chunk in response.iter_content(chunk_size=None):
            if chunk:
                print(chunk.decode('utf-8'), end='', flush=True)
        print("\n" + "-"*20)

if __name__ == "__main__":
    test_persona_behavior()
