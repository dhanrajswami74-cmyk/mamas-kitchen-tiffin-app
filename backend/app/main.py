"""Mama's Kitchen Kolhapur - Python backend (FastAPI).

Run:  uvicorn app.main:app --reload
Docs: http://127.0.0.1:8000/docs   Dashboard: http://127.0.0.1:8000/dashboard
"""
import os
from datetime import date
from urllib.parse import quote
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from . import models, sheets
from .schemas import OrderCreate, StatusUpdate, EnquiryCreate
from .dashboard import DASHBOARD_HTML

app = FastAPI(title="Mama's Kitchen API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
Base.metadata.create_all(bind=engine)

BASE_MEAL_PRICE = 46  # confirmed: meals starting Rs.46. Plan prices below are SAMPLE/configurable.
PLANS = [
    {"id": "daily", "name": "Daily Plan", "meals": 1, "price": 46, "is_sample_price": False,
     "note": "Meals starting Rs.46. Confirm final price on WhatsApp."},
    {"id": "weekly", "name": "Weekly Plan", "meals": 7, "price": 46 * 7, "is_sample_price": True,
     "note": "Sample price (7 x Rs.46). Configurable."},
    {"id": "monthly", "name": "Monthly Plan", "meals": 30, "price": 46 * 30, "is_sample_price": True,
     "note": "Sample price (30 x Rs.46). Configurable."},
]
# Real menu items. Prices other than Rs.46 starting meal are SAMPLE/configurable.
SEED_MENU = [
    ("Chapati / Bhakri", "veg", "Fresh chapati or bhakri", 46, False),
    ("Dal", "veg", "Home-style dal", 46, True),
    ("Seasonal Sabzi", "veg", "Seasonal vegetable sabzi", 46, True),
    ("Rice", "veg", "Steamed rice", 46, True),
    ("Salad", "veg", "Fresh salad", 46, True),
    ("Veg Thali", "veg", "Chapati/bhakri, dal, sabzi, rice, salad", 46, False),
    ("Non-Veg Thali", "non-veg", "Non-veg thali (ask for today's option)", 46, True),
]

def seed_menu(db: Session):
    if db.query(models.MenuItem).count() == 0:
        for name, cat, desc, price, sample in SEED_MENU:
            db.add(models.MenuItem(name=name, category=cat, description=desc, price=price, is_sample_price=sample))
        db.commit()

def require_admin(x_admin_pin: str = Header(default="")):
    if x_admin_pin != os.getenv("ADMIN_PIN", "change-me-1234"):
        raise HTTPException(401, "Invalid admin PIN")

def order_dict(o: models.Order) -> dict:
    return {c.name: str(getattr(o, c.name)) if c.name in ("order_date", "created_at") else getattr(o, c.name)
            for c in o.__table__.columns}

@app.get("/health")
def health():
    return {"status": "ok", "service": "mamas-kitchen-api", "sheets_sync": sheets.sheets_enabled()}

@app.get("/menu")
def get_menu(db: Session = Depends(get_db)):
    seed_menu(db)
    return [{"id": m.id, "name": m.name, "category": m.category, "description": m.description,
             "price": m.price, "is_sample_price": m.is_sample_price, "available": m.available}
            for m in db.query(models.MenuItem).filter_by(available=True).all()]

@app.get("/plans")
def get_plans():
    return PLANS

@app.post("/orders", status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    meals = {"daily": 1, "weekly": 7, "monthly": 30}[payload.plan_type]
    data = payload.model_dump()
    data["order_date"] = payload.order_date or date.today()
    order = models.Order(**data, estimated_amount=BASE_MEAL_PRICE * payload.quantity * meals)
    db.add(order); db.commit(); db.refresh(order)
    sheets.append_row("Orders", [order.id, order.customer_name, order.phone, order.area,
        order.meal_type, order.quantity, order.plan_type, order.order_date, order.status, order.estimated_amount])
    return order_dict(order)

@app.get("/orders", dependencies=[Depends(require_admin)])
def list_orders(db: Session = Depends(get_db)):
    return [order_dict(o) for o in db.query(models.Order).order_by(models.Order.id.desc()).all()]

@app.patch("/orders/{order_id}/status", dependencies=[Depends(require_admin)])
def update_status(order_id: int, payload: StatusUpdate, db: Session = Depends(get_db)):
    order = db.get(models.Order, order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    order.status = payload.status; db.commit(); db.refresh(order)
    return order_dict(order)

@app.get("/orders/{order_id}/whatsapp-link")
def whatsapp_link(order_id: int, db: Session = Depends(get_db)):
    order = db.get(models.Order, order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    msg = (f"Hello Mama's Kitchen, I want to order. Name: {order.customer_name}, "
           f"Area: {order.area}, Meal: {order.meal_type}, Quantity: {order.quantity}, "
           f"Plan: {order.plan_type}, Date: {order.order_date}")
    number = os.getenv("WHATSAPP_NUMBER", "91XXXXXXXXXX")
    return {"order_id": order.id, "whatsapp_link": f"https://wa.me/{number}?text={quote(msg)}"}

@app.post("/enquiries", status_code=201)
def create_enquiry(payload: EnquiryCreate, db: Session = Depends(get_db)):
    e = models.Enquiry(**payload.model_dump())
    db.add(e); db.commit(); db.refresh(e)
    sheets.append_row("Enquiries", [e.id, e.name, e.phone, e.message, e.created_at])
    return {"id": e.id, "name": e.name, "phone": e.phone, "message": e.message}

@app.get("/admin/stats", dependencies=[Depends(require_admin)])
def admin_stats(db: Session = Depends(get_db)):
    orders = db.query(models.Order).all()
    return {"total_orders": len(orders),
            "today_orders": sum(1 for o in orders if o.order_date == date.today()),
            "revenue_estimate": sum(o.estimated_amount or 0 for o in orders if o.status != "cancelled"),
            "pending": sum(1 for o in orders if o.status == "pending"),
            "confirmed": sum(1 for o in orders if o.status == "confirmed"),
            "delivered": sum(1 for o in orders if o.status == "delivered")}

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return DASHBOARD_HTML
