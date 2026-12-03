"""
Custom exceptions untuk proyek Capstone PBO.

Berisi exception validasi data dan kondisi domain (harga, jumlah, stok).
"""


class DomainValidationError(Exception):
    """Base exception untuk kesalahan validasi data atau aturan domain."""

    def __init__(self, message: str = "Data domain tidak valid."):
        self.message = message
        super().__init__(self.message)


class InvalidPriceError(DomainValidationError):
    """Dilempar saat harga bernilai negatif atau tidak valid."""

    def __init__(self, price: float | int, message: str | None = None):
        self.price = price
        msg = (
            message
            or f"Harga tidak valid: {price}. Harga harus lebih dari atau sama dengan 0."
        )
        super().__init__(msg)


class InvalidQuantityError(DomainValidationError):
    """Dilempar saat jumlah/kuantitas item tidak valid (misalnya <= 0)."""

    def __init__(self, quantity: int, message: str | None = None):
        self.quantity = quantity
        msg = (
            message
            or f"Jumlah tidak valid: {quantity}. Jumlah harus lebih besar dari 0."
        )
        super().__init__(msg)


class InsufficientStockError(DomainValidationError):
    """Dilempar saat stok produk tidak mencukupi permintaan."""

    def __init__(
        self,
        product_name: str,
        requested: int,
        available: int,
        message: str | None = None,
    ):
        self.product_name = product_name
        self.requested = requested
        self.available = available
        msg = message or (
            f"Stok '{product_name}' tidak cukup: diminta {requested}, tersedia {available}."
        )
        super().__init__(msg)