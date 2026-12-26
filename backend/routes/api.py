import re
import secrets
from collections import OrderedDict, deque
from threading import Lock
from time import monotonic
from fastapi import APIRouter, HTTPException, Request, Response
from .. import config, database
from ..chatbot import answer
from ..knowledge_base import BUSINESS, PRODUCTS, FAQS
from ..schemas import ChatInput

router = APIRouter(prefix="/api")
buckets = OrderedDict()
lock = Lock()

def session(request, response):
    token = request.cookies.get("sia_session", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        token = secrets.token_urlsafe(32)
        response.set_cookie("sia_session", token, httponly=True, samesite="strict",
                            secure=request.url.scheme == "https")
    return token

def throttle(request):
    now = monotonic()
    ip = request.client.host if request.client else "unknown"
    with lock:
        while buckets and next(iter(buckets.values()))[-1] <= now - 60:
            buckets.popitem(last=False)
        bucket = buckets.get(ip)
        if bucket is None:
            if len(buckets) >= 4096:
                raise HTTPException(429, "Chat is busy. Please try again in a minute.")
            bucket = buckets[ip] = deque()
        while bucket and bucket[0] <= now - 60:
            bucket.popleft()
        if len(bucket) >= 24:
            raise HTTPException(429, "Too many messages. Please wait a minute.")
        bucket.append(now)
        buckets.move_to_end(ip)

@router.get("/store")
def store():
    return {"business": BUSINESS, "products": PRODUCTS, "faqs": FAQS}

@router.get("/chat")
def chat_history(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store"
    return {"turns": database.history(session(request,response)), "configured": bool(config.KEY)}

@router.delete("/chat")
def clear_chat(request: Request, response: Response):
    database.clear(session(request,response))
    return {"cleared": True}

@router.post("/chat")
async def chat(message: ChatInput, request: Request, response: Response):
    throttle(request)
    token = session(request,response)
    turns = database.history(token)
    previous = next((turn["context"] for turn in reversed(turns) if turn["context"]), {})
    result, context = await answer(message.message, previous)
    database.save(token, message.message, result, context)
    response.headers["Cache-Control"] = "no-store"
    return result
