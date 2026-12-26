"""Generate the three-page internship report with ReportLab."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle

ROOT = Path(__file__).resolve().parent
INK = colors.HexColor("#27362B")
MUTED = colors.HexColor("#4B594D")
PALE = colors.HexColor("#E8EEE4")
styles = {
    "title": ParagraphStyle("title", fontName="Times-Roman", fontSize=34, leading=37, textColor=INK, spaceAfter=16),
    "sub": ParagraphStyle("sub", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=INK, spaceBefore=15, spaceAfter=6),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=11, leading=16, textColor=MUTED, spaceAfter=8, alignment=TA_LEFT),
    "label": ParagraphStyle("label", fontName="Helvetica-Bold", fontSize=9, leading=12, textColor=INK, spaceAfter=12),
}
story = []

def add(style, text):
    story.append(Paragraph(text, styles[style]))

def section(title, text):
    add("sub", title)
    add("body", text)

def page(number, title):
    if number > 1:
        story.append(PageBreak())
    add("label", f"STYLESENSE  /  AI AUTOMATION INTERNSHIP  /  0{number}")
    add("title", title)

def footer(canvas, doc):
    canvas.setStrokeColor(PALE)
    canvas.line(52, 53, 543, 53)
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(MUTED)
    canvas.drawString(52, 36, "STYLESENSE  /  INTERNSHIP PROJECT REPORT")
    canvas.drawRightString(543, 36, str(doc.page))

page(1, "A shopping assistant<br/>for STYLESENSE")
section("Introduction", "StyleSense is a fictional Indian fashion brand. The project combines a responsive online catalogue with SIA, the StyleSense Intelligent Assistant. Customers can browse 153 products and ask questions about sizes, prices, stock, delivery and store policies.")
section("Problem statement", "Customers can spend time searching several pages for a simple answer. A general chatbot can also guess about an item or policy, which is especially unhelpful when someone is deciding what to buy or return.")
section("Objectives", "Build a complete store with a usable shopping flow. Make support answers traceable to approved records. Support English, Hindi and Hinglish queries, retain context for follow-ups, and provide a clear offline demo for evaluation.")
section("Proposed solution", "The site retrieves relevant policy entries or filters the catalogue before it consults the language model. SIA validates the model's selected IDs and displays facts from those records. With a missing key or provider error, the same data powers the labelled offline mode.")
section("Technologies used", "HTML5, CSS3 and vanilla JavaScript provide the storefront. Python 3.13, FastAPI, Uvicorn and Pydantic run and validate the backend. JSON holds store data, SQLite holds conversation turns, and Groq hosts the Llama model. Pytest and Playwright exercise the application.")

page(2, "How the system works")
section("System architecture", "FastAPI serves the HTML and assets and exposes store and chat endpoints. The browser loads the catalogue from the API and persists its bag and wishlist locally. Backend modules handle retrieval, Groq communication and SQLite history.")
add("sub", "Chat workflow")
diagram = Table([[Paragraph(text, styles["body"])] for text in [
    "<b>01</b> &nbsp; Browser sends a chat message to FastAPI",
    "<b>02</b> &nbsp; Validate input and load the previous session filters",
    "<b>03</b> &nbsp; Retrieve product or policy records from JSON",
    "<b>04</b> &nbsp; Groq selects candidate IDs when configured",
    "<b>05</b> &nbsp; Validate IDs, render facts and save the turn in SQLite",
]], colWidths=[490])
diagram.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),PALE),("LINEBELOW",(0,0),(-1,-2),1,colors.white),("LEFTPADDING",(0,0),(-1,-1),13),("TOPPADDING",(0,0),(-1,-1),8)]))
story.append(diagram)
section("Implementation", "Product retrieval checks available stock and filters by garment, category, size, colour and budget. An outfit request combines a top and bottom within the budget. A follow-up such as 'something cheaper' inherits the last product filters and uses the previous displayed prices.")
section("Security measures", "The API key lives in a Git-ignored .env file. A private HttpOnly cookie scopes conversation history. The API rate limits chat requests, restricts cross-origin access and returns user-friendly errors. Chat bubbles use text nodes and the site sets a Content Security Policy. The demo checkout collects no payment or personal details.")

page(3, "Setup and verification")
section("Setup instructions", "On Windows, use PowerShell and Python 3.13. Create a virtual environment, install requirements and run Uvicorn from the project root. Then open 127.0.0.1:8000 in a browser.")
for command in [
    "python -m venv .venv",
    r".\.venv\Scripts\python -m pip install -r requirements.txt",
    r".\.venv\Scripts\python -m uvicorn backend.main:app --no-access-log",
]:
    add("body", f"<font name='Courier' size='9'>{command}</font>")
add("body", "Copy .env.example to .env if needed. For live mode, put the Groq key after GROQ_API_KEY= and restart Uvicorn. A blank key starts the offline demonstration.")
section("Testing results", "The suite passed 63 checks: 46 API and retrieval tests and 17 Edge browser tests against local Uvicorn. Tests covered response accuracy, recommendations, invalid input, session isolation, prompt injection handling, language support, product filtering, bag and wishlist actions, direct checkout, and mobile layout. Nine screenshots document the storefront and chat flows.")
add("body", "Provider success, timeouts, invalid credentials, rate limits and malformed selections were simulated. Real Groq traffic still needs to be verified with a configured key.")
section("Conclusion", "The project delivers a complete fictional store and a support assistant grounded in its own catalogue and policies. The demonstration shows how retrieval, provider integration and validated answers fit into a shopping experience. Future work includes variant-level imagery and inventory, broader multilingual retrieval and real fulfilment.")
doc = SimpleDocTemplate(str(ROOT / "Internship-Report.pdf"), pagesize=(595.28,841.89), leftMargin=52, rightMargin=52, topMargin=65, bottomMargin=65, title="STYLESENSE Internship Project Report", author="STYLESENSE")
doc.build(story, onFirstPage=footer, onLaterPages=footer)

