from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from dependencies import get_db, get_current_user, get_current_admin
import models
import schemas

router = APIRouter()

VALID_STATUSES = ["new", "paid", "shipped", "completed", "cancelled"]


@router.post("/orders/checkout", response_model=schemas.OrderOut, status_code=201)
def checkout(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # 1. Проверяем корзину
    cart_items = (
        db.query(models.CartItem).filter(models.CartItem.user_id == current_user.id).all()
    )
    if not cart_items:
        raise HTTPException(status_code=400, detail="Корзина пуста")

    # 2. Проверяем наличие на складе
    for item in cart_items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not product or product.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Недостаточно товара '{product.name if product else item.product_id}' на складе",
            )

    # 3. Считаем итоговую сумму
    total = sum(item.product.price * item.quantity for item in cart_items)

    # 4. Создаём заказ
    order = models.Order(user_id=current_user.id, total_price=round(total, 2))
    db.add(order)
    db.flush()  # Получаем order.id

    # 5. Переносим товары, фиксируем цену, уменьшаем склад
    for item in cart_items:
        db.add(
            models.OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price_at_purchase=item.product.price,
            )
        )
        item.product.stock -= item.quantity

    # 6. Очищаем корзину
    for item in cart_items:
        db.delete(item)

    db.commit()
    db.refresh(order)
    return order


@router.get("/my-orders", response_model=List[schemas.OrderOut])
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Order)
        .filter(models.Order.user_id == current_user.id)
        .order_by(models.Order.created_at.desc())
        .all()
    )


@router.patch("/orders/{order_id}/status", response_model=schemas.OrderOut)
def update_order_status(
    order_id: int,
    data: schemas.OrderStatusUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_admin),
):
    if data.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Недопустимый статус. Допустимые: {VALID_STATUSES}",
        )
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    order.status = data.status
    db.commit()
    db.refresh(order)
    return order
