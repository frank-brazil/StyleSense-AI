import os
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BASE = os.getenv("STYLESENSE_URL", "http://127.0.0.1:8000")
SCREENSHOTS = ROOT / "screenshots"
pytestmark = pytest.mark.skipif(os.getenv("STYLESENSE_BROWSER") != "1", reason="Set STYLESENSE_BROWSER=1 with Uvicorn running")

@pytest.fixture
def browser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv("STYLESENSE_BROWSER_CHANNEL", "msedge"))
        yield browser
        browser.close()

def capture(page, name):
    SCREENSHOTS.mkdir(exist_ok=True)
    page.screenshot(path=SCREENSHOTS / (name+".png"), animations="disabled")

@pytest.mark.parametrize("slug,heading", [("","Wear Your Personality."),("men","Men"),("women","Women"),("kids","Kids")])
def test_page(browser, slug, heading):
    page=browser.new_page(viewport={"width":1440,"height":990})
    page.goto(BASE+("/"+slug+".html" if slug else "/"))
    expect(page.get_by_role("heading",level=1,name=heading,exact=True)).to_be_visible()
    if slug:
        expect(page.locator(".card")).to_have_count(51)
        page.wait_for_function("() => document.querySelector('.card img').naturalWidth > 0")
    else:
        page.wait_for_load_state("networkidle")
    capture(page,slug or "homepage")

def test_filters(browser):
    page=browser.new_page()
    page.goto(BASE+"/men.html")
    page.locator("#type").select_option("Shirt")
    page.locator("#budget").fill("900")
    page.locator("#size").select_option("M")
    page.locator("#sort").select_option("low")
    expect(page.locator("#result-count")).to_have_text("2 products")
    expect(page.locator(".product-name").first).to_have_text("Checked Shirt")
    page.locator("#search").fill("Oxford")
    expect(page.locator("#result-count")).to_have_text("1 product")

def test_bag_and_wishlist(browser):
    page=browser.new_page()
    page.goto(BASE+"/product.html?id=SS-101")
    page.locator("#variant-size").select_option("M")
    page.get_by_role("button",name="Add to bag").click()
    expect(page.locator("#bag-status")).to_have_text("Added to your bag.")
    page.locator("[data-wish]").click()
    page.goto(BASE+"/wishlist.html")
    expect(page.locator(".product-name")).to_have_text("Oxford Shirt")
    page.goto(BASE+"/cart.html")
    expect(page.locator(".total")).to_contain_text("₹978")
    page.get_by_role("button",name="Increase quantity").click()
    expect(page.locator(".total")).to_contain_text("₹1,798")
    page.reload()
    expect(page.locator(".total")).to_contain_text("₹1,798")
    page.get_by_role("button",name="Remove").click()
    expect(page.get_by_text("Your bag is empty.")).to_be_visible()
    page.goto(BASE+"/product.html?id=SS-101")
    page.locator("#variant-size").select_option("M")
    page.get_by_role("button",name="Add to bag").click()
    page.goto(BASE+"/cart.html")
    page.get_by_role("button",name="Simulate checkout").click()
    expect(page.locator("#checkout-note")).to_contain_text("Demo order complete")

@pytest.mark.parametrize("question,expected,name", [
    ("What is your return policy?","14 days","chatbot-conversation"),
    ("Show me men's shirts under ₹1000","Oxford Shirt","product-recommendation"),
    ("मुझे ₹1500 के अंदर जीन्स दिखाओ।","कैटलॉग","hindi-conversation"),
    ("Who invented the telescope?","store guide","unknown-question"),
    ("","between 1 and 500","error-handling"),
])
def test_chat(browser, question, expected, name):
    page=browser.new_page(viewport={"width":1440,"height":990})
    page.goto(BASE+"/")
    page.get_by_role("button",name="Ask SIA").click()
    expect(page.locator("#chat-mode")).not_to_have_text("Connecting…")
    page.locator("#chat-input").fill(question)
    page.locator("#chat-input").press("Enter")
    expect(page.locator("#chat-log")).to_contain_text(expected)
    if name=="product-recommendation":
        expect(page.locator(".chat-card").first).to_have_attribute("href", "/product.html?id=SS-104")
    capture(page,name)

def test_mobile(browser):
    page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    page.goto(BASE+"/")
    page.get_by_role("button",name="Menu").click()
    page.locator("#links").get_by_text("Kids").click()
    expect(page.get_by_role("heading",name="Kids",exact=True)).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.get_by_role("button",name="Ask SIA").click()
    expect(page.locator("#chat-panel")).to_be_visible()
    page.get_by_role("button",name="Maximise chat").click()
    expect(page.get_by_role("button",name="Restore chat size")).to_be_visible()
    page.get_by_role("button",name="Minimise chat").click()
    expect(page.locator("#chat-panel")).not_to_be_visible()



def test_more_categories(browser):
    page=browser.new_page()
    page.goto(BASE+"/")
    page.get_by_text("More categories",exact=True).click()
    page.get_by_role("link",name="Sarees",exact=True).click()
    expect(page.locator("#type")).to_have_value("Saree")
    expect(page.locator(".product-name")).to_have_text("Teal Handloom Saree")
    image=page.locator(".card img")
    assert image.evaluate("(img) => img.decode().then(() => img.naturalWidth > 0)")

def test_buy_now_keeps_existing_bag(browser):
    page=browser.new_page()
    page.goto(BASE+"/product.html?id=SS-101")
    expect(page.locator("#variant-colour")).to_have_count(0)
    page.locator("#variant-size").select_option("M")
    page.get_by_role("button",name="Add to bag").click()
    page.goto(BASE+"/product.html?id=SS-209")
    page.get_by_role("button",name="Buy now").click()
    expect(page.locator("#variant-size")).to_be_focused()
    page.locator("#variant-size").select_option("M")
    page.get_by_role("button",name="Buy now").click()
    expect(page.get_by_role("heading",name="Buy now",exact=True)).to_be_visible()
    expect(page.locator(".line")).to_contain_text("Fleece Hoodie")
    page.get_by_role("button",name="Place demo order").click()
    expect(page.locator("#checkout-note")).to_contain_text("Demo order complete")
    page.goto(BASE+"/cart.html")
    expect(page.locator(".line")).to_have_count(1)
    expect(page.locator(".line")).to_contain_text("Oxford Shirt")

@pytest.mark.parametrize("slug,category", [("men","Men"),("women","Women"),("kids","Kids")])
def test_collection_stays_in_its_department(browser,slug,category):
    page=browser.new_page()
    page.goto(BASE+f"/{slug}.html?all=1")
    expect(page.locator("#result-count")).to_have_text("51 products")
    labels=page.locator(".card .eyebrow").all_text_contents()
    assert len(labels)==51
    assert all(label.startswith(category+" / ") for label in labels)
    first_type=page.locator(".garment-shortcuts button").nth(1)
    first_type.click()
    expect(first_type).to_have_attribute("aria-pressed","true")
    assert 0 < page.locator(".card").count() < 51
