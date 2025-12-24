import asyncio
import json
import random
from typing import AsyncGenerator
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from api import pdf
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pdf.router)

class ChatRequest(BaseModel):
    message: str

from dotenv import load_dotenv
from openai import AsyncOpenAI
import agent

load_dotenv()

client = AsyncOpenAI()

from queue_manager import queue

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    # Acquire slot in queue
    if queue.locked():
        # Ideally return 503 or wait, but for streaming we can wait
        pass
        
    await queue.acquire()
    
    try:
        # Wrap the generator to release on finish
        async def protected_stream():
            try:
                async for chunk in agent.stream_graph(request.message):
                    yield chunk
            finally:
                queue.release()
                
        return StreamingResponse(protected_stream(), media_type="text/event-stream")
    except Exception as e:
        queue.release()
        raise e

@app.get("/")
def read_root():
    return {"status": "ok"}
