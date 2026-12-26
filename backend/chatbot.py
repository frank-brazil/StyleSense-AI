
import httpx
from . import config
from .knowledge_base import retrieve, UNKNOWN, load
from .services import groq

HINGLISH = load("hinglish.json")

async def answer(message, previous):
    language, candidates, filters, outfit = retrieve(message, previous)
    mode = "offline" if not config.KEY else "store"
    notice = "" if config.KEY else "Offline demo · Groq API key is not configured."
    ids = list(candidates)[:3]
    if config.KEY and candidates:
        try:
            ids = await groq.select(message, candidates, outfit)
            mode = "live"
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            notice = ("Groq rejected the API credentials." if status in (401,403) else
                      "Groq is rate limiting requests." if status == 429 else "Groq is temporarily unavailable.")
        except httpx.TimeoutException:
            notice = "Groq took too long to respond."
        except (httpx.RequestError, ValueError, KeyError, IndexError, TypeError, AttributeError):
            notice = "Groq could not return a usable response."
        if notice:
            mode = "offline"
            notice += " Showing an offline store answer."
    cards = [candidates[key] for key in ids if key.startswith("SS-")]
    if cards:
        if outfit:
            total = f"₹{sum(p['price'] for p in cards):,}"
            reply = {"en":f"Try this outfit. The two pieces total {total}.",
                     "hi":f"यह आउटफिट देखें। दोनों कपड़ों की कुल कीमत {total} है।",
                     "hinglish":f"Yeh outfit try karein. Dono pieces ka total {total} hai."}[language]
        else:
            reply = {"en":"Here are available options from the catalogue.",
                     "hi":"कैटलॉग में ये विकल्प स्टॉक में हैं।",
                     "hinglish":"Yeh options catalogue mein stock mein hain."}[language]
        filters["reference_price"] = max(p["price"] for p in cards)
    elif ids:
        index = 2 if language == "hi" else 1
        reply = "\n\n".join((HINGLISH[key] if language == "hinglish" else candidates[key][index]) for key in ids)
    elif filters:
        reply = {"en":"I couldn't find an in-stock match for those filters.",
                 "hi":"इन फ़िल्टर के लिए स्टॉक में कोई विकल्प नहीं मिला।",
                 "hinglish":"In filters ke liye stock mein koi option nahi mila."}[language]
    else:
        reply = UNKNOWN
    return dict(text=reply, products=cards, mode=mode, notice=notice), filters


