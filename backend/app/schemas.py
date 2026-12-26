"""Request/response validation with Pydantic."""
from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, field_validator

class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=80)
    phone: str
    area: str = Field(min_length=2, max_length=80)
    meal_type: Literal["veg", "non-veg"]
    quantity: int = Field(default=1, ge=1, le=100)
    order_date: date | None = None
    plan_type: Literal["daily", "weekly", "monthly"] = "daily"

    @field_validator("phone")
    @classmethod
    def phone_ok(cls, v: str) -> str:
        digits = "".join(c for c in v if c.isdigit())
        if len(digits) < 10:
            raise ValueError("phone must have at least 10 digits")
        return v

class StatusUpdate(BaseModel):
    status: Literal["pending", "confirmed", "delivered", "paid", "cancelled"]

class EnquiryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str
    message: str = Field(min_length=3, max_length=1000)
