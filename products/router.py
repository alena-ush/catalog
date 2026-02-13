from fastapi import APIRouter, Request, Response, HTTPException
from typing import Optional
import json
from pydantic import BaseModel

from products.storage import products, find_product

products_router = APIRouter(prefix="/api/products", tags=["products"])

@products_router.get("/")
async def get_products(request: Request):
    cart = request.session.get("cart", [])
    filtered = [product for product in products if product.id not in cart]
    return [product.to_dict() for product in filtered]

@products_router.get("/{product_id}")
async def get_product(product_id: str, request: Request, response: Response):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    last_viewed = request.cookies.get("last_viewed")
    last_viewed_list = json.loads(last_viewed) if last_viewed else []

    if product_id in last_viewed_list:
        last_viewed_list.remove(product_id)

    last_viewed_list.insert(0, product_id)
    last_viewed_list = last_viewed_list[:5]

    response.set_cookie(key="last_viewed", value=json.dumps(last_viewed_list))

    return product.to_dict()

class ProductIn(BaseModel):
    name: str
    price: float

@products_router.post("/")
async def create_product(product_in: ProductIn):
    from .storage import Product, products
    new_product = Product(product_in.name, product_in.price)
    products.append(new_product)
    return new_product.to_dict()

@products_router.put("/{product_id}")
async def update_product(product_id: str, product_in: ProductIn):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    product.name = product_in.name.strip()
    product.price = product_in.price
    return product.to_dict()

@products_router.delete("/{product_id}")
async def delete_product(product_id: str):
    global products
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    products.remove(product)
    return {"detail": "Product deleted"}
