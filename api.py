from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import json
from products.storage import find_product
from products.router import products_router  # Импорт роутера
from starlette.middleware.sessions import SessionMiddleware
from cart import router as cart_router  # Импорт роутера корзины

app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key="your-secret-session-key")

# Подключаем папку со static и шаблонами
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Подключаем роутер
app.include_router(products_router)
app.include_router(cart_router)

# Корневой маршрут
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/last_viewed")
async def get_last_viewed(request: Request):
    last_viewed = request.cookies.get("last_viewed")
    if last_viewed:
        ids = json.loads(last_viewed)
        viewed_products = [find_product(pid).to_dict() for pid in ids if find_product(pid)]
        return {"last_viewed": viewed_products}
    else:
        return {"last_viewed": []}


# Запуск через uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8050, reload=True)

