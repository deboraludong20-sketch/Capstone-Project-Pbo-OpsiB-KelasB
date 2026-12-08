"""Modul services.py - Hari 9 & 10: alur bisnis checkout
+ penanganan eksepsi.
"""

from datetime import datetime

from exceptions.custom_exceptions import (
    DomainValidationError,
    InsufficientStockError,
    InvalidQuantityError,
    PaymentFailedError,
)
from models.base import PaymentGateway
from models.domain import Order, Product


class CheckoutService:
    """Mengoordinasikan transaksi antara Order, Product, dan PaymentGateway.

    Gateway diterima lewat konstruktor (Aggregation), sehingga service tidak
    perlu tahu apakah pembayarannya kartu kredit atau e-wallet (polimorfisme).
    """

    def __init__(self, gateway: PaymentGateway) -> None:
        self.__gateway = gateway
        self.__transaction_log: list[str] = []

    @property
    def transaction_log(self) -> list[str]:
        """Salinan log transaksi, agar log asli tidak bisa diubah dari luar."""
        return list(self.__transaction_log)

    def set_gateway(self, gateway: PaymentGateway) -> None:
        """Ganti metode pembayaran, misalnya untuk mencoba ulang pembayaran."""
        self.__gateway = gateway

    def add_to_order(
        self, order: Order, product: Product, quantity: int
    ) -> bool:
        """Tambah produk ke order dengan validasi jumlah dan stok."""
        success = False
        message = ""
        try:
            if order.status != "PENDING":
                raise DomainValidationError(
                    f"Order {order.order_id} berstatus {order.status}, "
                    "tidak bisa ditambah item."
                )
            if quantity <= 0:
                raise InvalidQuantityError(quantity)
            if product.stock < quantity:
                raise InsufficientStockError(
                    product.name, quantity, product.stock
                )
            order.add_item(product, quantity)
        except InsufficientStockError as err:
            message = f"GAGAL (stok): {err}"
        except DomainValidationError as err:
            message = f"GAGAL (validasi): {err}"
        except ValueError as err:  # ValueError bawaan dari domain.py
            message = f"GAGAL (data): {err}"
        else:
            success = True
            message = f"ITEM DITAMBAH: {quantity} x {product.name}"
        finally:
            self.__log(order, message)
        return success

    def checkout(self, order: Order) -> bool:
        """Proses pembayaran order.
        Return True jika sukses, False jika gagal.
        """
        success = False
        message = ""
        try:
            self.__validate_order(order)
            total = order.calculate_total()
            if not order.checkout(self.__gateway):
                raise PaymentFailedError(
                    method=self.__gateway.gateway_name, amount=total
                )
        except PaymentFailedError as err:
            message = f"GAGAL (pembayaran): {err}"
        except DomainValidationError as err:
            message = f"GAGAL (validasi): {err}"
        except ValueError as err:  # ValueError bawaan dari domain.py
            message = f"GAGAL (data): {err}"
        else:
            success = True
            message = (
                f"SUKSES: total Rp{total:,.0f} "
                f"via {self.__gateway.gateway_name}"
            )
        finally:
            self.__log(order, message or "GAGAL: kesalahan tak terduga")
        return success

    def cancel_order(self, order: Order) -> None:
        """Batalkan order PENDING dan kembalikan stok produknya."""
        if order.status != "PENDING":
            self.__log(order, f"BATAL DITOLAK: status order {order.status}")
            return
        for item in order.items:
            item.product.stock = item.product.stock + item.quantity
        order.status = "CANCELLED"
        self.__log(order, "ORDER DIBATALKAN, stok dikembalikan")

    @staticmethod
    def __validate_order(order: Order) -> None:
        if order.status != "PENDING":
            raise DomainValidationError(
                f"Order {order.order_id} berstatus {order.status}, "
                "tidak bisa di-checkout."
            )
        if not order.items:
            raise DomainValidationError("Order kosong, tidak ada item.")

    def __log(self, order: Order, message: str) -> None:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.__transaction_log.append(f"[{stamp}] {order.order_id}: {message}")
