from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="React Chatbot", version="1.0.0")
client = genai.Client()

system = "You are an AI assistant."

chat = client.chats.create(model="gemini-2.5-flash", config=types.GenerateContentConfig(
    system_instruction=system,
    temperature=0.3
))

# --- FIX 1: CORS Settings ---
# allow_credentials must be True (boolean), not ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace "*" with your React app URL (e.g. "http://localhost:3000")
    allow_credentials=True, 
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return "This is my chatbot landing page."

class Chat(BaseModel):
    prompt: str = Field(..., example="What are the basics of React?")

# --- FIX 2: The Streaming Logic ---
@app.post("/api/chat")
async def message(prompt: Chat):
    # 1. Get the stream object from Google
    response = chat.send_message_stream(prompt.prompt)

    # 2. Define an inner generator function
    # This function is passed INTO StreamingResponse. It runs "lazily".
    def stream_generator():
        for chunk in response:
            if chunk.text:
                # We yield the text directly
                yield chunk.text

    # 3. Return the StreamingResponse wrapper
    # Notice we call stream_generator() here, we do not use 'output' string
    return StreamingResponse(stream_generator(), media_type="text/plain")