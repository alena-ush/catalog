console.log("Скрипт script.js подключен и работает!");

async function loadProducts() {
    const response = await fetch("/api/products/");
    const products = await response.json();
    const container = document.querySelector(".product-list");
    container.innerHTML = "";

    products.forEach((product, index) => {
        const productDiv = document.createElement("div");
        productDiv.className = "product";
        productDiv.innerHTML = `
        <img src="${product.image_path}" onerror="this.src='/static/images/placeholder.png'">
        <h2>${product.name}</h2>
        <p>Цена: ${product.price} руб.</p>
        <button class="edit-button">Редактировать</button>
        <button class="add-to-cart-button">Добавить в корзину</button>
    `;

        // Обновление last_viewed при клике на карточку (кроме кнопок)
        productDiv.addEventListener("click", async (e) => {
            if (e.target.classList.contains("edit-button") || e.target.classList.contains("delete-button")) return;
            await fetch(`/api/products/${product.id}`);
            loadLastViewed();
        });

        // Редактирование товара
        productDiv.querySelector(".edit-button").addEventListener("click", () => {
            editProduct(product);
        });

        // Удаление товара
        productDiv.querySelector(".add-to-cart-button").addEventListener("click", async () => {
            await addToCart(product.id);
        });

        container.appendChild(productDiv);
    });
}

async function loadLastViewed() {
    const response = await fetch("/last_viewed");
    const data = await response.json();

    const list = document.getElementById("last-viewed-list");
    list.innerHTML = "";

    data.last_viewed.forEach(product => {
        const item = document.createElement("li");
        item.textContent = `${product.name} - ${product.price} руб.`;
        list.appendChild(item);
    });
}

// Форма добавления товара
document.getElementById("product-form").addEventListener("submit", async (e) => {
    e.preventDefault();

    const nameInput = document.getElementById("product-name");
    const priceInput = document.getElementById("product-price");

    const name = nameInput.value.trim();
    const price = parseFloat(priceInput.value);

    if (!name) {
        alert("Введите название товара");
        return;
    }
    if (isNaN(price) || price <= 0) {
        alert("Введите корректную цену (> 0)");
        return;
    }

    const response = await fetch("/api/products/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, price })
    });

    if (response.ok) {
        await loadProducts();
        nameInput.value = "";
        priceInput.value = "";
    } else {
        alert("Ошибка при добавлении товара");
    }
});

// Редактирование товара — выводит текущие данные в форму и меняет кнопку на "Сохранить"
function editProduct(product) {
    const nameInput = document.getElementById("product-name");
    const priceInput = document.getElementById("product-price");
    const submitButton = document.getElementById("submit-button");

    nameInput.value = product.name;
    priceInput.value = product.price;

    submitButton.textContent = "Сохранить";

    // Убираем старый обработчик и добавляем новый
    submitButton.onclick = async (e) => {
        e.preventDefault();
        const updatedName = nameInput.value.trim();
        const updatedPrice = parseFloat(priceInput.value);

        if (!updatedName) {
            alert("Введите название товара");
            return;
        }
        if (isNaN(updatedPrice) || updatedPrice <= 0) {
            alert("Введите корректную цену (> 0)");
            return;
        }

        const resp = await fetch(`/api/products/${product.id}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name: updatedName, price: updatedPrice }),
        });

        if (resp.ok) {
            alert("Товар обновлён");
            nameInput.value = "";
            priceInput.value = "";
            submitButton.textContent = "Добавить";
            submitButton.onclick = null;  // сброс обработчика
            await loadProducts();
            await loadLastViewed();
        } else {
            alert("Ошибка при обновлении товара");
        }
    };
}

async function loadCart() {
        const response = await fetch('/cart/view');
        const data = await response.json();
        const cartList = document.getElementById('cart-list');
        cartList.innerHTML = '';

        data.cart.forEach(product => {
        const item = document.createElement('li');
        item.textContent = `${product.name} - ${product.price}₽ `;

        const removeBtn = document.createElement('button');
        removeBtn.textContent = 'Удалить';
        removeBtn.addEventListener('click', async () => {
            await removeFromCart(product.id);
        });

        item.appendChild(removeBtn);
        cartList.appendChild(item);
    });
    }

    async function addToCart(productId) {
        const response = await fetch(`/cart/add/${productId}`, { method: 'POST' });
        if (response.ok) {
            console.log("Добавлено в корзину");
            loadCart();
            await loadProducts();
        } else {
            console.error("Ошибка при добавлении в корзину:", await response.text());
        }
    }

    async function removeFromCart(productId) {
        await fetch(`/cart/remove/${productId}`, { method: 'DELETE' });
        await loadCart();    // обновить корзину
        await loadProducts();
    }

    window.onload = function () {
        loadCart();  // при загрузке страницы
    };

// Очистка корзины
async function clearCart() {
    const res = await fetch("/cart/clear", { method: "POST" });
    if (res.ok) {
        alert("Корзина очищена");
        await loadCart();
        await loadProducts();
    } else {
        alert("Ошибка при очистке корзины");
    }
}
// Загрузка товаров и последних просмотренных при загрузке страницы
document.addEventListener("DOMContentLoaded", () => {
    loadProducts();
    loadLastViewed();

    const clearBtn = document.getElementById("clear-cart");
    clearBtn.addEventListener("click", clearCart);
});


