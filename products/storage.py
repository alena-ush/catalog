import uuid

# Модель продукта
class Product:
    def __init__(self, name: str, price: float, image_path: str):
        self.id = str(uuid.uuid4())
        self.name = name.strip()
        self.price = price
        self.image_path = image_path  # путь к картинке

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "image_path": self.image_path
        }

products = [
    Product("Хлеб подовый", 40.0, "/static/images/bread.jpg"),
    Product("Молоко 1л", 65.5, "/static/images/milk.jpg"),
    Product("Сыр гауда", 320.0, "/static/images/cheese.jpg"),
    Product("Яблоки", 90.0, "/static/images/apples.jpg"),
    Product("Шоколад", 110.0, "/static/images/chocolate.jpg"),
    Product("Минеральная вода", 45.0, "/static/images/water.jpg"),
]

# Поиск товара по id
def find_product(id: str):
    for product in products:
        if product.id == id:
            return product
    return None
