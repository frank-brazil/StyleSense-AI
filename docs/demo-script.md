# STYLESENSE demonstration script

**0:00–0:25** — Open the homepage. “StyleSense is a fictional Indian fashion store with 153 products. My internship objective was to build a shopping assistant whose prices and policies come from the store’s own data.” Open the Men, Women and Kids collections from the navigation.

**0:25–0:50** — In Men, filter to shirts below ₹1,000. Open an item, choose a size, and add it to the bag. Increase its quantity and point out the updated shipping and total. Show that checkout is simulated.

**0:50–1:30** — Open SIA. Point out the current mode. Send “Show me men's shirts under ₹1000,” then “Show me something cheaper.” Open one of the product cards. Explain that SIA recalls the previous filters and uses the store catalogue to check price and stock.

**1:30–1:55** — Ask “मुझे ₹1500 के अंदर जीन्स दिखाओ।” Then ask “Can I exchange my product?” Explain that Store Guide responses use approved policy text. Ask “Who invented the telescope?” and show the fallback. Send an empty message to show input validation.

**1:55–2:30** — Open the folder tree and show the three JSON files, FastAPI routes, Groq client and SQLite layer. “The model selects records and the server validates its selection. This lets us use Llama without letting it set a price or invent a store policy.” End with the test report and screenshots.

## Viva notes

- **Frontend.** Each URL serves its own HTML page. Shared JavaScript loads store data, builds the page, and mounts SIA. Cart and wishlist stay in browser local storage.
- **Backend.** FastAPI serves both pages and JSON. Pydantic checks input before the chatbot reads it. The server limits chat requests and restricts cross-origin access.
- **Retrieval.** Recognised phrases map to policy records. Product requests map to catalogue filters such as price, stock, garment and size.
- **Model integration.** Groq receives only the current question and retrieved candidate records. The server accepts known IDs and renders authoritative facts. If the provider fails, SIA labels the deterministic fallback as offline.
- **Memory.** A private HttpOnly cookie identifies the current session. SQLite queries are scoped to that cookie. Clear chat deletes the session's conversation rows.
- **Checkout.** Quantity changes use catalogue stock limits. The bag calculates shipping from business settings. The demo completes in the browser without charging a customer.
- **Testing.** API tests verify retrieval, boundaries, security controls and simulated provider failures. Browser tests exercise the real UI and local server. A real Groq call needs a configured key.

