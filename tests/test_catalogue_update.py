import pytest
from backend.knowledge_base import retrieve

@pytest.mark.parametrize("question,kind", [
    ("Men's Nehru jackets", "Nehru Jacket"),
    ("Show me women's sarees", "Saree"),
    ("Kids rainwear under ₹1500", "Raincoat"),
    ("Show me women’s cape coats", "Cape Coat"),
    ("Show me kids ski bibs", "Ski Bibs"),
    ("Men’s bomber jacket", "Bomber Jacket"),
])
def test_sia_retrieves_new_garments(question, kind):
    _, products, _, _ = retrieve(question, {})
    assert products
    assert all(p["type"] == kind for p in products.values())
