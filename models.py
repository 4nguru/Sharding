# This is order details

from pydantic import BaseModel

class OrderCreate(BaseModel):
    user_id: str
    items: str
    price_per_item: float
    total_cost: float