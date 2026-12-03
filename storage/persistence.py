from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from models.domain import Customer, Order, OrderItem, Product

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "app_data.json"


def product_to_dict(product: Product) -> dict[str, Any]:
    """Mengubah objek Product menjadi dictionary yang siap disimpan ke JSON."""
    return {
        "product_id": product.product_id,
        "name": product.name,
        "price": product.price,
        "stock": product.stock,
    }


def product_from_dict(data: dict[str, Any]) -> Product:
    """Merekonstruksi objek Product dari dictionary hasil baca JSON."""
    return Product(
        product_id=str(data["product_id"]),
        name=str(data["name"]),
        price=float(data["price"]),
        stock=int(data["stock"]),
    )


def customer_to_dict(customer: Customer) -> dict[str, Any]:
    """Mengubah objek Customer menjadi dictionary yang siap disimpan ke JSON."""
    return {
        "customer_id": customer.customer_id,
        "name": customer.name,
        "email": customer.email,
    }


def customer_from_dict(data: dict[str, Any]) -> Customer:
    """Merekonstruksi objek Customer dari dictionary hasil baca JSON."""
    return Customer(
        customer_id=str(data["customer_id"]),
        name=str(data["name"]),
        email=str(data["email"]),
    )