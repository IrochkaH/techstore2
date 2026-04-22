from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import get_db, get_current_user
import models
import schemas

router = APIRouter()


@router.post("/cart", response_model=schemas.CartItemOut, status_code=201)
def add_to_cart(
    data: schemas.CartItemCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    product = db.query(models.Product).filter(models.Product.id == data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    if product.stock < data.quantity:
        raise HTTPException(status_code=400, detail=f"Недостаточно товара на складе (есть: {product.stock})")

    # Если товар уже в корзине — увеличим количество
    existing = (
        db.query(models.CartItem)
        .filter(
            models.CartItem.user_id == current_user.id,
            models.CartItem.product_id == data.product_id,
        )
        .first()
    )
    if existing:
        existing.quantity += data.quantity
        db.commit()
        db.refresh(existing)
        return existing

    item = models.CartItem(
        user_id=current_user.id,
        product_id=data.product_id,
        quantity=data.quantity,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/cart", response_model=schemas.CartOut)
def get_cart(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    items = db.query(models.CartItem).filter(models.CartItem.user_id == current_user.id).all()
    total = sum(item.product.price * item.quantity for item in items)
    return {"items": items, "total": round(total, 2)}


@router.delete("/cart/{item_id}")
def remove_from_cart(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    item = (
        db.query(models.CartItem)
        .filter(
            models.CartItem.id == item_id,
            models.CartItem.user_id == current_user.id,
        )
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Позиция не найдена в корзине")
    db.delete(item)
    db.commit()
    return {"message": "Товар удалён из корзины"}
