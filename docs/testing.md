# STYLESENSE verification

**Environment** Windows 11, Python 3.13.7, FastAPI/Uvicorn and Microsoft Edge through Playwright.

| Suite | Checks | Execution |
| --- | ---: | --- |
| API and data | 46 | FastAPI test client with temporary SQLite databases |
| Storefront and integration | 17 | Actual Edge browser against a running local Uvicorn server |
| Groq provider scenarios | 7 included in the API count | Simulated provider responses and network failures |
| Real Groq requests | Pending | Requires a key in the local backend environment |

The API suite covers policy accuracy, catalogue consistency, product prices and stock, outfit budget, Hindi and Hinglish, empty and oversized requests, prompt injection, unrelated questions, memory, clearing history, session isolation, rate limiting and CORS.

The Edge suite covers the homepage and all three main collections with 51 isolated products each, garment shortcuts, filtering and sorting, the More Categories menu, Buy Now with bag preservation, wishlist, bag quantities, shipping totals, persistence, demo checkout, five chatbot flows and mobile navigation and chat sizing. It captures nine actual browser screenshots.

## Screenshot evidence

| Screenshot | Demonstrates |
| --- | --- |
| [Homepage](../screenshots/homepage.png) | Store navigation and first screen |
| [Men](../screenshots/men.png), [Women](../screenshots/women.png), [Kids](../screenshots/kids.png) | Collection pages and product cards |
| [Conversation](../screenshots/chatbot-conversation.png) | Store return policy from the chatbot |
| [Product recommendations](../screenshots/product-recommendation.png) | Retrieved shirts and clickable product cards |
| [Hindi conversation](../screenshots/hindi-conversation.png) | Hindi prompt and response |
| [Unknown question](../screenshots/unknown-question.png) | Required fallback text |
| [Error handling](../screenshots/error-handling.png) | Visible empty-message validation |

The screenshot error is a real UI validation interaction. Invalid credentials, provider rate limiting, network failure, timeout, service failure and invented model IDs are simulated in the API suite. The tests use a fake key in process memory only. The installed Starlette version emits a deprecation warning about the TestClient HTTP transport.

