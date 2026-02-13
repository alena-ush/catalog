from fastapi import APIRouter, Request, Response, HTTPException
from products.storage import products, find_product  # Абсолютный импорт

router = APIRouter(prefix="/cart", tags=["cart"])


@router.post("/add/{product_id}")
async def add_to_cart(request: Request, response: Response, product_id: str):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    cart = request.session.get("cart", [])
    if product_id in cart:
        return {"message": "Товар уже в корзине"}

    cart.append(product_id)
    request.session["cart"] = cart

    return {"message": "Товар добавлен в корзину"}

@router.get("/view")
async def view_cart(request: Request):
    cart = request.session.get("cart", [])
    cart_items = []

    for product_id in cart:
        product = next((p for p in products if p.id == product_id), None)
        if product:
            cart_items.append(product.to_dict())

    return {"cart": cart_items}

@router.delete("/remove/{product_id}")
async def remove_from_cart(request: Request, response: Response, product_id: str):
    cart = request.session.get("cart", [])
    if product_id in cart:
        cart.remove(product_id)
        request.session["cart"] = cart

        product = find_product(product_id)
        if product and product not in products:
            products.append(product)

        return {"message": f"Товар с ID {product_id} удалён из корзины и возвращён в общий список"}
    else:
        raise HTTPException(status_code=404, detail="Товар не найден в корзине")

@router.post("/clear")
async def clear_cart(request: Request):
    global products  # объявляем сразу, чтобы использовать products в функции
    cart = request.session.get("cart", [])

    # Вернуть товары обратно в products
    for product_id in cart:
        product = find_product(product_id)
        if product and product not in products:
            products.append(product)


    products[:] = [p for p in products if p.id not in cart]

    # Очистить корзину
    request.session.pop("cart", None)
    return {"message": "Корзина очищена"}
