from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from models.domain import Customer, Order, OrderItem, Product

DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "app_data.json"
)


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
    """Mengubah objek Customer menjadi dictionary yang siap
    disimpan ke JSON.
    """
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


def order_to_dict(order: Order) -> dict[str, Any]:
    """Mengubah objek Order beserta OrderItem ke dictionary."""
    items_data: list[dict[str, Any]] = [
        {
            "product_id": item.product.product_id,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
        }
        for item in order.items
    ]
    return {
        "order_id": order.order_id,
        "customer_id": order.customer.customer_id,
        "status": order.status,
        "items": items_data,
    }


def order_from_dict(
    data: dict[str, Any],
    customers_by_id: dict[str, Customer],
    products_by_id: dict[str, Product],
) -> Order:
    """Merekonstruksi objek Order dan OrderItem tanpa mengurangi stok ulang."""
    customer_id = str(data["customer_id"])
    if customer_id not in customers_by_id:
        raise KeyError(
            f"Customer dengan ID '{customer_id}' tidak ditemukan "
            "saat memuat data."
        )

    order = Order(
        order_id=str(data["order_id"]),
        customer=customers_by_id[customer_id],
    )
    order.status = str(data.get("status", "PENDING"))

    reconstructed_items: list[OrderItem] = []
    for raw_item in data.get("items", []):
        product_id = str(raw_item["product_id"])
        if product_id not in products_by_id:
            raise KeyError(
                f"Product dengan ID '{product_id}' tidak ditemukan "
                "saat memuat data."
            )

        product = products_by_id[product_id]
        quantity = int(raw_item["quantity"])
        unit_price = float(raw_item.get("unit_price", product.price))

        item = OrderItem(product=product, quantity=quantity)
        item.unit_price = unit_price
        reconstructed_items.append(item)

    order.items = reconstructed_items
    return order


class JsonPersistence:
    """Mengelola penyimpanan dan pembacaan status aplikasi ke berkas JSON."""

    def __init__(self, file_path: str | Path = DEFAULT_DATA_PATH) -> None:
        self.file_path = Path(file_path)

    def save_data(
        self,
        products: list[Product],
        customers: list[Customer],
        orders: list[Order],
    ) -> Path:
        """Menyimpan seluruh data produk, pelanggan, dan pesanan
        ke file JSON.
        """
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        payload = {
            "products": [product_to_dict(product) for product in products],
            "customers": [
                customer_to_dict(customer) for customer in customers
            ],
            "orders": [order_to_dict(order) for order in orders],
        }

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2, ensure_ascii=False)

        return self.file_path

    def load_data(self) -> tuple[list[Product], list[Customer], list[Order]]:
        """Membaca data dari file JSON; mengembalikan list kosong
        jika file belum ada.
        """
        if not self.file_path.exists():
            return [], [], []

        raw_text = self.file_path.read_text(encoding="utf-8").strip()
        if not raw_text:
            return [], [], []

        payload = json.loads(raw_text)
        if not isinstance(payload, dict):
            return [], [], []

        products = [
            product_from_dict(item) for item in payload.get("products", [])
        ]
        customers = [
            customer_from_dict(item) for item in payload.get("customers", [])
        ]

        products_by_id = {product.product_id: product for product in products}
        customers_by_id = {
            customer.customer_id: customer for customer in customers
        }

        orders = [
            order_from_dict(item, customers_by_id, products_by_id)
            for item in payload.get("orders", [])
        ]

        return products, customers, orders
