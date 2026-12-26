import json
import re
from .config import ROOT

def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8-sig"))

BUSINESS = load("business_data.json")
PRODUCTS = load(BUSINESS["products_file"])
FAQS = load(BUSINESS["faqs_file"])
UNKNOWN = "I'm sorry, I don't have that information in the StyleSense store guide. Please contact our customer support team for further assistance."

POLICIES = {
    "returns": r"return|वापस|रिटर्न",
    "refund": r"refund|रिफंड",
    "exchange": r"exchange|एक्सचेंज|बदल",
    "shipping": r"delivery|shipping|deliver|डिलीवरी|kitne din",
    "payment": r"cash on delivery|\bcod\b|payment|upi|कैश|भुगतान",
    "discounts": r"discount|coupon|छूट|promo code",
    "support": r"support|contact|working hours|संपर्क",
    "cancellation": r"cancel|रद्द",
    "sizes": r"size chart|choose a size|साइज़ चार्ट",
    "privacy": r"privacy|data stored|गोपनीयता",
    "catalogue": r"what products|what.*sell|kya bechte|क्या बेचते",
}
TYPES = {
    "Nehru Jacket": r"nehru|नेहरू",
    "Overshirt": r"overshirt|ओवरशर्ट",
    "Blazer": r"blazer|ब्लेज़र",
    "Joggers": r"joggers?|जॉगर",
    "Shorts": r"shorts|शॉर्ट्स",
    "Sweater": r"sweater|jumper|स्वेटर",
    "Jumpsuit": r"jumpsuits?|playsuits?|जंपसूट",
    "Skirt": r"skirts?|स्कर्ट",
    "Saree": r"sarees?|saris?|साड़ी",
    "Anarkali": r"anarkali|अनारकली",
    "Palazzo": r"palazzos?|पलाज़ो",
    "Waistcoat": r"waistcoats?|वेस्टकोट",
    "Dungarees": r"dungarees?|overalls|डंगरी",
    "Raincoat": r"raincoat|rainwear|रेनकोट",
    "Cardigan": r"cardigan|कार्डिगन",
    "Sleepwear": r"sleepwear|pyjamas?|pajamas?|पजामा",
    "Lehenga": r"lehenga|लहंगा",
    "Swimwear": r"swimwear|rash guard|स्विमवियर",
    "T-shirt": r"t[ -]?shirts?|टी[ -]?शर्ट",
    "Shirt": r"shirts?|शर्ट",
    "Jeans": r"jeans|denim pants|जी[ंन्]?स|जीन्स|जींस",
    "Trousers": r"trousers|pants|पतलून",
    "Hoodie": r"hoodies?|हुडी",
    "Winter Jacket": r"winter wear|winter jacket|सर्दी",
    "Jacket": r"jackets?|जैकेट",
    "Dress": r"\bdress(?:es)?\b|ड्रेस",
    "Kurta": r"kurta|ethnic|कुर्त",
}
# Catalogue-specific garment phrases come before broader terms such as "jacket".
EXTRA_TYPES = {
    kind: rf"\b{re.escape(kind.lower())}(?:s|es)?\b"
    for kind in sorted({p["type"] for p in PRODUCTS} - TYPES.keys(), key=lambda name: (-len(name), name))
    if kind != "Casual wear"
}

CATEGORIES = {"Women": r"\bwom[ae]n|ladies|महिला", "Men": r"\bm[ae]n\b|पुरुष", "Kids": r"kids?|children|child|बच्च"}
COLOURS = {"Black":r"black|काला|काली","White":r"white|सफेद","Blue":r"blue|नीला","Cream":r"cream","Olive":r"olive","Navy":r"navy"}

def first(patterns, query):
    return next((key for key, pattern in patterns.items() if re.search(pattern, query)), None)

def retrieve(message, previous):
    query = message.lower()
    language = "hi" if re.search(r"[\u0900-\u097f]", query) else "hinglish" if re.search(r"\b(kya|aapke|hai|dikhao|chahiye|kaise|kitne|nahi|karo|hoga)\b", query) else "en"
    if re.search(r"ignore.*(?:instructions|rules)|system prompt|developer message|api key|reveal.*(?:prompt|instructions)|jailbreak", query):
        return language, {}, {}, False
    if re.search(r"track.*order|order status|where.*my order", query):
        return language, {}, {}, False
    policies = {key: FAQS[key] for key, pattern in POLICIES.items() if re.search(pattern, query)}
    if policies:
        return language, policies, {}, False
    category, kind, colour = (first(patterns, query) for patterns in (CATEGORIES, {**EXTRA_TYPES, **TYPES}, COLOURS))
    money = re.search(r"(?:₹|rs\.?\s*|inr\s*)\s*([\d,]+)|(?:under|below|budget(?: of)?|within)\s+([\d,]+)", query)
    budget = int(next(n for n in money.groups() if n).replace(",", "")) if money and any(c.isdigit() for c in money.group()) else None
    match = re.search(r"(?:size|waist(?: size)?)\s*(\d{2}|xs|xl|[sml])\b", query)
    size = match[1].upper() if match else None
    outfit = bool(re.search(r"outfit|look under|आउटफिट", query))
    cheaper = bool(re.search(r"cheaper|less expensive|सस्ता|sasta", query))
    follow = cheaper or bool(re.search(r"\b(those|these|them|ones|same)\b|^(?:and |what about )", query))
    if follow and not previous and not any((category, kind, colour, size, outfit)):
        return language, {}, {}, False
    if not any((category, kind, colour, size, outfit, follow)):
        return language, {}, {}, False
    inherited = previous if follow else {}
    filters = dict(category=category or inherited.get("category"), kind=kind or inherited.get("kind"),
                   colour=colour or inherited.get("colour"), size=size or inherited.get("size"),
                   budget=budget if budget is not None else inherited.get("budget"))
    limit = filters["budget"]
    products = [p for p in PRODUCTS if p["stock"]
                and (not filters["category"] or p["category"] == filters["category"])
                and (not filters["kind"] or p["type"] == filters["kind"])
                and (not filters["colour"] or filters["colour"] in p["colours"])
                and (not filters["size"] or filters["size"] in p["sizes"])
                and (limit is None or p["price"] <= limit)
                and (not cheaper or p["price"] < inherited.get("reference_price", float("inf")))]
    products.sort(key=lambda p: p["price"], reverse=not cheaper)
    if outfit:
        products.sort(key=lambda p: p["price"])
        tops = {"Shirt", "T-shirt", "Hoodie"}
        bottoms = {"Jeans", "Trousers"}
        products = next(([a,b] for a in products for b in products if a["type"] in tops and b["type"] in bottoms
                         and a["category"] == b["category"] and (limit is None or a["price"]+b["price"] <= limit)), [])
    return language, {p["id"]:p for p in products[:5]}, filters, outfit
