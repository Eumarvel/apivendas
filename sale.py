from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field

class SaleItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class SaleCreate(BaseModel):
    customer_id: int
    items: list[SaleItemCreate] = Field(min_length=1)

class SaleItemOut(BaseModel):
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal
    model_config = {"from_attributes": True}

class SaleOut(BaseModel):
    id: int
    customer_id: int
    user_id: int
    status: str
    total: Decimal
    created_at: datetime
    items: list[SaleItemOut]
    model_config = {"from_attributes": True}
