from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
load_dotenv()


app = FastAPI(title="React Chatbot", version="1.0.0")
client = genai.Client()
system = """
You are an AI assistant.
"""
chat = client.chats.create(model="gemini-2.5-flash", config=types.GenerateContentConfig(
    system_instruction=system,
    temperature=0.3
))

app.add_middleware(
    CORSMiddleware,

    allow_headers=["*"],
    allow_methods=["*"],
    allow_credentials=["*"],
    allow_origins=["*"],
)
@app.get("/")
def home():
    return "This is my chatbot landing page."


class Chat(BaseModel):
    prompt: str= Field(..., example="What are the basics of React?")
    
@app.post("/api/chat")
async def message(prompt: Chat):
    response = chat.send_message_stream(prompt.prompt)
    
    output = ""
    for chunk in response:
        if chunk.text:
            print(chunk.text)
            output += chunk.text
            return {"reply": output}
    # print(response.text)
    # return {
    #     "reply": response.text
    # }