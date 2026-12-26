from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .config import ROOT, ORIGINS
from .routes.api import router

app = FastAPI(title="StyleSense Store")
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_credentials=True,
                   allow_methods=["GET","POST","DELETE"], allow_headers=["Content-Type"])

@app.middleware("http")
async def secure(request: Request, call_next):
    if request.url.path == "/api/chat" and request.method in {"POST","DELETE"}:
        origin = request.headers.get("origin")
        if origin and origin not in ORIGINS:
            return JSONResponse({"detail":"This origin is not allowed."}, 403)
    try:
        response = await call_next(request)
    except Exception:
        response = JSONResponse({"detail":"The store is temporarily unavailable. Try again shortly."}, 500)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' https://images.unsplash.com; object-src 'none'; frame-ancestors 'none'; base-uri 'self'"
    return response

@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"detail":"Enter a message between 1 and 500 characters."}, 422)

app.include_router(router)
app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="website")
