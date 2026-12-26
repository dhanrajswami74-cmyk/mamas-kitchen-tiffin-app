"""Database tables (SQLAlchemy models)."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Boolean
from .database import Base

class MenuItem(Base):
    __tablename__ = "menu_items"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String, default="veg")  # veg / non-veg
    description = Column(String, default="")
    # Only confirmed price: meals start at Rs.46. Other prices are SAMPLE, configurable.
    price = Column(Float, nullable=False)
    is_sample_price = Column(Boolean, default=True)
    available = Column(Boolean, default=True)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    customer_name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    area = Column(String, nullable=False)
    meal_type = Column(String, nullable=False)       # veg / non-veg
    quantity = Column(Integer, default=1)
    order_date = Column(Date, default=date.today)
    plan_type = Column(String, default="daily")      # daily / weekly / monthly
    status = Column(String, default="pending")       # pending/confirmed/delivered/paid/cancelled
    estimated_amount = Column(Float, default=0)      # estimate from Rs.46 base
    created_at = Column(DateTime, default=datetime.utcnow)

class Enquiry(Base):
    __tablename__ = "enquiries"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    message = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
