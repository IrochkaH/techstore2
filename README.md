# 🛒 TechStore — REST API + Frontend

Учебный проект интернет-магазина на **FastAPI + PostgreSQL**.

## 📁 Структура проекта

```
techstore/
├── main.py              # Точка входа, FastAPI app
├── database.py          # Подключение к PostgreSQL
├── models.py            # SQLAlchemy модели (таблицы)
├── schemas.py           # Pydantic схемы (валидация)
├── auth_utils.py        # JWT-токены, хеширование паролей
├── dependencies.py      # FastAPI DI: get_db, get_current_user
├── routers/
│   ├── auth.py          # /auth/register, /auth/login, /auth/me
│   ├── products.py      # /products (CRUD + поиск/фильтр/пагинация)
│   ├── categories.py    # /categories (CRUD)
│   ├── cart.py          # /cart (корзина)
│   ├── orders.py        # /orders/checkout, /my-orders
│   └── admin.py         # /admin/stats, /admin/inventory, /admin/orders
├── templates/
│   ├── index.html       # Главная страница магазина
│   └── admin.html       # Панель администратора
├── requirements.txt
└── .env.example
```

## ⚡ Быстрый старт

### 1. Создайте базу данных PostgreSQL
```sql
CREATE DATABASE techstore;
```

### 2. Настройте переменные окружения
```bash
cp .env.example .env
# Откройте .env и укажите DATABASE_URL
```

### 3. Установите зависимости
```bash
pip install -r requirements.txt
```

### 4. Запустите сервер
```bash
uvicorn main:app --reload
```

### 5. Откройте браузер
- 🏪 Магазин: http://localhost:8000
- 🔧 Админка: http://localhost:8000/admin-panel
- 📖 API Docs: http://localhost:8000/docs

## 🔑 Дефолтный администратор

При первом запуске автоматически создаётся:
- **Email:** `admin@techstore.com`
- **Пароль:** `admin123`

## 📡 Эндпоинты API

### Аутентификация
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Вход (получение JWT) |
| GET | `/auth/me` | Профиль текущего пользователя |

### Товары (публичные)
| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/products` | Список товаров (поиск, фильтр, пагинация) |
| GET | `/products/{id}` | Один товар |
| POST | `/products` | Создать товар (🔒 admin) |
| PATCH | `/products/{id}` | Обновить товар (🔒 admin) |
| DELETE | `/products/{id}` | Удалить товар (🔒 admin) |

### Параметры GET /products
- `?search=iphone` — поиск по названию
- `?category=1` — фильтр по категории
- `?sort=price_asc` или `price_desc` — сортировка
- `?page=1&limit=12` — пагинация

### Категории
| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/categories` | Все категории |
| POST | `/categories` | Создать (🔒 admin) |
| PUT | `/categories/{id}` | Обновить (🔒 admin) |
| DELETE | `/categories/{id}` | Удалить (🔒 admin) |

### Корзина (🔒 авторизован)
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/cart` | Добавить в корзину |
| GET | `/cart` | Моя корзина (с итогом) |
| DELETE | `/cart/{id}` | Удалить позицию |

### Заказы (🔒 авторизован)
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/orders/checkout` | Оформить заказ из корзины |
| GET | `/my-orders` | Мои заказы |
| PATCH | `/orders/{id}/status` | Изменить статус (🔒 admin) |

### Аналитика (🔒 admin)
| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/admin/stats` | Выручка, пользователи, топ товары |
| GET | `/admin/inventory` | Товары с остатком < 5 |
| GET | `/admin/orders` | Все заказы |
| GET | `/admin/users` | Все пользователи |

## 🗃 Модели базы данных

```
users: id, email, username, hashed_password, role, created_at
categories: id, name, description
products: id, name, description, price, stock, image_url, category_id, created_at
cart_items: id, user_id, product_id, quantity
orders: id, user_id, total_price, status, created_at
order_items: id, order_id, product_id, quantity, price_at_purchase
```

## 🧪 Тестирование в Postman

1. Зарегистрируйтесь: `POST /auth/register`
2. Войдите: `POST /auth/login` → скопируйте `access_token`
3. Добавьте в Postman заголовок: `Authorization: Bearer <token>`
4. Тестируйте корзину и заказы
5. Для admin-запросов войдите под `admin@techstore.com`
