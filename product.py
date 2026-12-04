from decimal import Decimal
from pydantic import BaseModel, Field

class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    sku: str = Field(min_length=1, max_length=60)
    description: str | None = Field(default=None, max_length=500)
    price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    stock: int = Field(ge=0)

class ProductOut(ProductCreate):
    id: int
    is_active: bool
    model_config = {"from_attributes": True}
