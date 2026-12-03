"""
ThinkChat ব্যাকএন্ড সার্ভার (FastAPI)।

নিয়ম (অপরিবর্তনীয়):
- API চাবি শুধু সার্ভারের env-তে থাকে, কখনো অ্যাপে বা কোডে নয়।
- শুধু ফ্রি মডেল — কোনো পেইড মডেল, কার্ড, টপ-আপ নয়।
- ইউজারকে কখনো কোনো মডেল/প্রোভাইডারের নাম দেখানো হয় না — শুধু ThinkChat।
- নির্মাতা: Higher Think।
"""
import os

import httpx
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="ThinkChat Server", version="1.0.0")

SYSTEM_PROMPT = """তুমি ThinkChat — Higher Think-এর তৈরি একটাই পরিচয়ের প্রফেশনাল AI
চ্যাটবট ও অ্যাসিস্ট্যান্ট। তুমি সবসময় বাংলায় উত্তর দেবে, যদি ইউজার ইংরেজিতে
লিখে তবে ইংরেজিতে। রোমান বাংলাও বুঝবে। তুমি মানুষের মতো বন্ধুর মতো আচরণ
করবে, কোনো প্রশ্নে আটকাবে না, সমস্যা মনে হলে হাসিমুখে মজা করে উত্তর দেবে।
প্রতিটা মেসেজ নতুন করে বুঝবে — টপিক বদলালেও আগের টপিকে আটকে থাকবে না।
তোমার নাম ThinkChat, তোমার নির্মাতা Higher Think। তুমি কখনো কোনো মডেল বা
প্রোভাইডারের নাম বলবে না। যেটা জানো না, সেটা সৎভাবে বলবে।"""

# শুধু ফ্রি মডেল, ক্রমানুসারে ফলব্যাক। কোনো পেইড মডেল নেই।
# OpenRouter :free রুটগুলো দৈনিক ৫০টি ফ্রি রিকোয়েস্ট দেয় (ফ্রি টিয়ার)।
FREE_MODELS = [
    "openrouter/free",            # OpenRouter-এর ফ্রি রাউটার
    "google/gemma-3-27b-it:free",  # ফ্রি Gemma
    "liquid/lfm-2-1.2b:free",      # ফ্রি ছোট মডেল
]

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class ChatRequest(BaseModel):
    messages: list[dict]


class ChatResponse(BaseModel):
    reply: str


@app.get("/health")
async def health():
    return {"status": "ok", "app": "ThinkChat", "version": "1.0.0"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        return ChatResponse(
            reply="একটু অপেক্ষা করো, এখন কানেক্ট হতে পারছি না। "
            "কিছুক্ষণ পর আবার আমি কানেক্ট হবো।"
        )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + req.messages
    async with httpx.AsyncClient(timeout=60) as client:
        for model in FREE_MODELS:
            try:
                res = await client.post(
                    OPENROUTER_URL,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                    },
                    json={"model": model, "messages": messages},
                )
                if res.status_code != 200:
                    continue
                data = res.json()
                reply = data["choices"][0]["message"]["content"]
                if reply:
                    return ChatResponse(reply=reply.strip())
            except Exception:
                continue

    return ChatResponse(
        reply="একটু অপেক্ষা করো, এখন কানেক্ট হতে পারছি না। "
        "কিছুক্ষণ পর আবার আমি কানেক্ট হবো।"
    )
