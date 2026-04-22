from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List
from dependencies import get_db, get_current_admin
import models
import schemas

router = APIRouter()


@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_admin),
):
    total_users = db.query(models.User).count()
    total_orders = db.query(models.Order).count()

    revenue_result = db.query(func.sum(models.Order.total_price)).scalar()
    total_revenue = round(revenue_result or 0, 2)

    # Топ-3 самых продаваемых товара
    top_products = (
        db.query(models.Product.name, func.sum(models.OrderItem.quantity).label("total_sold"))
        .join(models.OrderItem, models.Product.id == models.OrderItem.product_id)
        .group_by(models.Product.id, models.Product.name)
        .order_by(desc("total_sold"))
        .limit(3)
        .all()
    )

    return {
        "total_users": total_users,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "top_products": [{"name": p[0], "total_sold": int(p[1])} for p in top_products],
    }


@router.get("/inventory", response_model=List[schemas.ProductOut])
def get_low_inventory(
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_admin),
):
    """Товары с остатком меньше 5 штук."""
    return db.query(models.Product).filter(models.Product.stock < 5).all()


@router.get("/orders", response_model=List[schemas.OrderOut])
def get_all_orders(
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_admin),
):
    return db.query(models.Order).order_by(models.Order.created_at.desc()).all()


@router.get("/users", response_model=List[schemas.UserOut])
def get_all_users(
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_admin),
):
    return db.query(models.User).order_by(models.User.created_at.desc()).all()
