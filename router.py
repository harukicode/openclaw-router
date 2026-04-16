import os
from fastapi import FastAPI, Request, Response
import httpx
import uvicorn
from dotenv import load_dotenv

# Initialize environment variables
load_dotenv()

app = FastAPI()

# Configuration from .env
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Model definitions
PRIMARY_MODEL = "llama3-70b-8192"
FALLBACK_MODEL = "meta-llama/llama-3.1-8b-instruct:free"

@app.post("/v1/chat/completions")
async def handle_request(request: Request):
    payload = await request.json()

    # Strategy 1: Attempt Groq (High performance)
    payload["model"] = PRIMARY_MODEL
    print(f"DEBUG: Attempting Groq with model {PRIMARY_MODEL}")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                json=payload,
                headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
                timeout=15.0
            )

            if response.status_code == 200:
                print("DEBUG: Groq Success")
                return Response(content=response.content, media_type="application/json")

            print(f"DEBUG: Groq failed with status {response.status_code}. Switching...")

    except Exception as e:
        print(f"DEBUG: Groq connection error: {str(e)}")

    # Strategy 2: Fallback to OpenRouter (Reliability)
    payload["model"] = FALLBACK_MODEL
    print(f"DEBUG: Attempting OpenRouter fallback with {FALLBACK_MODEL}")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                json=payload,
                headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"},
                timeout=30.0
            )
            print("DEBUG: OpenRouter Success")
            return Response(content=response.content, media_type="application/json")
    except Exception as e:
        return {"error": "All backend providers are currently unreachable."}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
