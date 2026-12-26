"""Tests: run with  pytest -q   (uses a temporary test database)"""
import os
os.environ["DATABASE_URL"] = "sqlite:///./test_mamas.db"
os.environ["ADMIN_PIN"] = "test-pin"
os.environ.pop("GOOGLE_SHEET_ID", None)
os.environ.pop("GOOGLE_SHEETS_CREDENTIALS_JSON", None)
from fastapi.testclient import TestClient
from app.main import app
from app import sheets

client = TestClient(app)
ADMIN = {"X-Admin-Pin": "test-pin"}

def test_health():
    r = client.get("/health"); assert r.status_code == 200 and r.json()["status"] == "ok"

def test_menu_and_plans():
    menu = client.get("/menu").json(); assert any("Thali" in m["name"] for m in menu)
    plans = client.get("/plans").json(); assert {p["id"] for p in plans} == {"daily", "weekly", "monthly"}

def test_order_flow_and_whatsapp():
    r = client.post("/orders", json={"customer_name": "Test User", "phone": "9876543210",
        "area": "Tarabai Park", "meal_type": "veg", "quantity": 2, "plan_type": "daily"})
    assert r.status_code == 201; oid = r.json()["id"]
    assert r.json()["estimated_amount"] == 92  # 2 x Rs.46
    assert client.get("/orders").status_code == 401  # admin PIN required
    assert any(o["id"] == oid for o in client.get("/orders", headers=ADMIN).json())
    r = client.patch(f"/orders/{oid}/status", json={"status": "confirmed"}, headers=ADMIN)
    assert r.json()["status"] == "confirmed"
    link = client.get(f"/orders/{oid}/whatsapp-link").json()["whatsapp_link"]
    assert link.startswith("https://wa.me/91XXXXXXXXXX?text=")

def test_validation_rejects_bad_phone():
    r = client.post("/orders", json={"customer_name": "Ab", "phone": "123",
        "area": "Kolhapur", "meal_type": "veg"})
    assert r.status_code == 422

def test_enquiry():
    r = client.post("/enquiries", json={"name": "Test", "phone": "9876543210", "message": "Monthly plan details?"})
    assert r.status_code == 201

def test_sheets_sync_disabled_is_graceful():
    assert sheets.sheets_enabled() is False
    assert sheets.append_row("Orders", [1, "x"]) is False  # skipped, no crash

def test_dashboard_and_stats():
    r = client.get("/dashboard"); assert r.status_code == 200 and "Owner Dashboard" in r.text
    assert client.get("/admin/stats").status_code == 401
    s = client.get("/admin/stats", headers=ADMIN).json()
    assert s["total_orders"] >= 1 and "revenue_estimate" in s
