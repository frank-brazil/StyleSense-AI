# STYLESENSE
## AI-Powered Fashion Shopping Assistant

STYLESENSE is a fictional Indian clothing store built for an AI Automation internship. It has 15 pages, 153 products and SIA, the StyleSense Intelligent Assistant. The project demonstrates catalogue retrieval, grounded AI-assisted answers and a complete shopping flow with simulated checkout.

### Features

- Men, Women, Kids, New Arrivals and Best Sellers collections
- Product search, garment and category filters, budget and size filters, and sorting
- Size selection, Buy Now, wishlist, bag quantities, shipping calculation and demo checkout
- SIA on every page with English, Hindi and Hinglish queries, clickable recommendations and private conversation history
- Clearly labelled offline mode, plus a separate label for Groq-assisted answers

### Stack and architecture

The browser uses HTML, CSS and vanilla JavaScript. Uvicorn runs FastAPI, which serves both the storefront and the API on one origin. Pydantic validates the chat body and python-dotenv reads backend settings. SQLite retains the latest 20 turns per session. JSON is the source for the catalogue, business settings and policies.

SIA identifies policy keywords and product filters, then retrieves candidates from the store data. In live mode, Groq receives the question and the matching records. The Llama model returns selected record IDs. The server validates those IDs and renders the answer using stored policy text or product cards. Unavailable information gets a fixed fallback. Follow-ups can inherit the previous category, garment, size, colour and budget, and “cheaper” uses the previous recommendation prices.

| Location | Purpose |
| --- | --- |
| `frontend/` | HTML pages, CSS, JS and local photography |
| `backend/` | FastAPI, validators, search, chat logic and SQLite |
| `backend/routes/` | Store and chat endpoints |
| `backend/services/` | Groq client |
| `data/` | Business settings, FAQs and 153 products |
| `tests/` | API and browser checks |
| `docs/` | PDF report, test report and demo script |
| `screenshots/` | Browser-generated screenshots |

### Getting started (from GitHub)

You need Python 3.13 and Git installed. On Windows 11, open PowerShell and run the following from the folder where you want the project:

```powershell
git clone https://github.com/frank-brazil/StyleSense-AI.git
cd StyleSense-AI
```

Alternatively, on the GitHub repository page click **Code → Download ZIP**, extract it, and open that folder in VS Code.

Then create a virtual environment, install the dependencies and start the app:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open [the storefront](http://127.0.0.1:8000) or [API documentation](http://127.0.0.1:8000/docs). Use **Ask SIA** on any page. Leaving the API key blank enables offline demonstration mode. Stop the server with `Ctrl+C`, and activate the virtual environment in later sessions with `.\.venv\Scripts\Activate.ps1`.

### Configure Groq

Create a key in the [Groq console](https://console.groq.com/keys). Edit the local `.env` file and paste it after `GROQ_API_KEY=`. Keep the key in that file and restart Uvicorn. `.env` is Git-ignored. The default model is `llama-3.1-8b-instant`. Check Groq for current limits and free-plan availability. [Groq models](https://console.groq.com/docs/models) · [Groq rate limits](https://console.groq.com/docs/rate-limits)

| Method and path | Purpose |
| --- | --- |
| GET `/api/store` | Catalogue, company settings and FAQs |
| GET `/api/chat` | Start or restore a browser session and load history |
| POST `/api/chat` | Accept a JSON body such as `{"message":"What is your return policy?"}` |
| DELETE `/api/chat` | Delete the current session's conversation |

### Run tests

```powershell
.\.venv\Scripts\python -m pytest -q tests/test_api.py tests/test_catalogue_update.py
# Keep Uvicorn running in the first terminal. Run this in a second terminal.
$env:STYLESENSE_BROWSER = '1'
.\.venv\Scripts\python -m pytest -q tests/test_browser.py
```

Browser tests default to Microsoft Edge. The screenshot suite expects offline demo configuration. To verify real Groq separately, configure a key, restart and ask for the return policy. A successful provider response is labelled **Groq-assisted answer**. Follow that with the Hindi jeans query and check that the cards link to the catalogue.

### Evidence and submission

- [Internship report](docs/Internship-Report.pdf)
- [Testing report](docs/testing.md)
- [2–3 minute demonstration script and viva notes](docs/demo-script.md)
- [Homepage](screenshots/homepage.png) · [Men](screenshots/men.png) · [Women](screenshots/women.png) · [Kids](screenshots/kids.png)
- [Chat](screenshots/chatbot-conversation.png) · [Recommendations](screenshots/product-recommendation.png) · [Hindi](screenshots/hindi-conversation.png) · [Unknown question](screenshots/unknown-question.png) · [Input error](screenshots/error-handling.png)

### Future improvements

Add variant-specific imagery and inventory. Add account-based history retention, a shared production rate limiter, fulfilment integration and broader multilingual search coverage. Each product has its own generated editorial image. The homepage also uses local Unsplash editorial photography. [Unsplash license](https://unsplash.com/license)


### Catalogue research

The additional garment types were researched using [Myntra's ethnic wear categories](https://www.myntra.com/ethnic-wear), [H&M's jumpsuit collection](https://www2.hm.com/en_gb/ladies/shop-by-product/jumpsuits-playsuits.html) and [H&M's kidswear categories](https://www2.hm.com/en_gb/kids.html). STYLESENSE uses its own fictional product names, descriptions, prices and generated fashion imagery.
