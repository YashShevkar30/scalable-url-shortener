from fastapi.testclient import TestClient
from app.main import app
from src.base62 import encode, decode

client = TestClient(app)

def test_base62():
    assert encode(125) == "cb"
    assert decode("cb") == 125
    assert decode(encode(999999)) == 999999

def test_shorten_flow():
    # Attempt shorten
    resp = client.post("/shorten", json={"target_url": "https://google.com/path"})
    assert resp.status_code == 201
    short = resp.json()
    assert "short_url" in short
    
    # Extract slug
    slug = short["short_url"].split("/")[-1]
    
    # Redirect check
    redirect_resp = client.get(f"/{slug}", follow_redirects=False)
    assert redirect_resp.status_code == 307
    assert redirect_resp.headers["location"] == "https://google.com/path"
    
    # Stats check
    stats_resp = client.get(f"/api/stats/{slug}")
    assert stats_resp.status_code == 200
    assert stats_resp.json()["clicks"] == 1
