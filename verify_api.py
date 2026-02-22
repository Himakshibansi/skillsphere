import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("MEGALLM_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.megallm.io/v1")
)

try:
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": "Hi"}],
        max_tokens=10
    )
    print("API Response:", response.choices[0].message.content)
    print("✅ API Key is working.")
except Exception as e:
    print("❌ API Error:", str(e))
