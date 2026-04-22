from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from database import engine, Base, SessionLocal
from routers import auth, products, categories, cart, orders, admin as admin_router
from auth_utils import hash_password
import models


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Создаём таблицы при старте
    Base.metadata.create_all(bind=engine)

    # Создаём дефолтного админа, если нет ни одного
    db = SessionLocal()
    try:
        existing_admin = db.query(models.User).filter(models.User.role == "admin").first()
        if not existing_admin:
            admin_user = models.User(
                email="admin@techstore.com",
                username="admin",
                hashed_password=hash_password("admin123"),
                role="admin",
            )
            db.add(admin_user)
            db.commit()
            print("✅ Создан администратор по умолчанию:")
            print("   Email: admin@techstore.com")
            print("   Пароль: admin123")
    finally:
        db.close()

    yield


app = FastAPI(
    title="TechStore API",
    version="1.0.0",
    description="REST API для интернет-магазина TechStore",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

# ─── Роутеры ─────────────────────────────────────────────────────────────────
app.include_router(auth.router, prefix="/auth", tags=["Аутентификация"])
app.include_router(categories.router, prefix="/categories", tags=["Категории"])
app.include_router(products.router, prefix="/products", tags=["Товары"])
app.include_router(cart.router, tags=["Корзина"])
app.include_router(orders.router, tags=["Заказы"])
app.include_router(admin_router.router, prefix="/admin", tags=["Администратор"])


# ─── Страницы ─────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/admin-panel", response_class=HTMLResponse)
async def admin_panel(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})
