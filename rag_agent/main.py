from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import json
import time

# Initialize FastAPI
app = FastAPI()

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Constants — match Streamlit app
API_BASE_URL = "http://localhost:8000"
APP_NAME = "rag_agent"
USER_ID = "web_user"  # Placeholder; replace with real user ID from auth later

def create_adk_session(session_id: str) -> bool:
    """Create a session in the ADK API Server."""
    session_url = f"{API_BASE_URL}/apps/{APP_NAME}/users/{USER_ID}/sessions/{session_id}"
    try:
        response = requests.post(session_url, json={}, timeout=10)
        return response.status_code in (200, 201, 409)  # 409 = already exists (acceptable)
    except Exception as e:
        print(f"⚠️ Failed to create ADK session: {e}")
        return False

@app.post("/api/session")
async def create_session():
    """
    Create a new session with the ADK agent.
    Returns a session_id for use in /api/query.
    """
    session_id = f"session-{int(time.time())}"
    success = create_adk_session(session_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to create session in ADK")
    return {"session_id": session_id, "user_id": USER_ID}

@app.post("/api/query")
async def query_agent(request: Request):
    """
    Send a query to the ADK agent using an existing session.
    Expects: {"session_id": "session-123", "query": "Hello"}
    """
    body = await request.json()
    session_id = body.get("session_id")
    query = body.get("query", "")

    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")
    if not query:
        raise HTTPException(status_code=400, detail="query is required")

    print(f"\n🟢 Received query: '{query}' for session: {session_id}")

    # Send to ADK /run endpoint
    run_payload = {
        "app_name": APP_NAME,
        "user_id": USER_ID,
        "session_id": session_id,
        "new_message": {"role": "user", "parts": [{"text": query}]},
    }

    try:
        print(f"📤 Sending to ADK /run: {run_payload}")
        adk_response = requests.post(
            f"{API_BASE_URL}/run",
            json=run_payload,
            timeout=530
        )
        print(f"📥 ADK /run status: {adk_response.status_code}")
        print(f"📄 ADK raw response: {adk_response.text}")

        if adk_response.status_code != 200:
            return {"response": f"ADK error: {adk_response.status_code} - {adk_response.text}"}

        # Extract assistant response
        events = adk_response.json()
        assistant_message = None
        for event in events:
            content = event.get("content", {})
            if content.get("role") == "model":
                parts = content.get("parts", [])
                if parts and "text" in parts[0]:
                    assistant_message = parts[0]["text"]
                    break

        return {"response": assistant_message or "No text response from agent."}

    except Exception as e:
        error_msg = f"Exception during ADK call: {str(e)}"
        print(f"❌ {error_msg}")
        return {"response": error_msg}