"""Uji skenario error (Hari 12/14): jalankan dengan python test_scenarios.py

Setiap skenario mencetak LULUS atau GAGAL. Data uji memakai file
sementara, jadi data/app_data.json tidak tersentuh.
"""

import tempfile
from pathlib import Path

from exceptions.custom_exceptions import (
    EmptyOrderError,
    InsufficientFundsError,
    InvalidPriceError,
)
from models.base import PaymentGateway
from models.domain import (
    CreditCardPayment,
    Customer,
    EWalletPayment,
    Order,
    Product,
)
from models.services import CheckoutService
from storage.persistence import JsonPersistence


class FailingGateway(PaymentGateway):
    """Gateway palsu yang selalu gagal, untuk menguji pembayaran gagal."""

    def __init__(self) -> None:
        super().__init__("Gateway Gagal")

    def process_payment(self, amount: float) -> bool:
        return False


def new_product(stock: int = 5) -> Product:
    return Product("P1", "Mouse", 100_000, stock)


def new_order() -> Order:
    return Order("O1", Customer("C1", "Budi", "budi@mail.com"))


def new_service(gateway: PaymentGateway | None = None) -> CheckoutService:
    return CheckoutService(gateway or EWalletPayment("OVO", "0812"))


def last_log(service: CheckoutService) -> str:
    return service.transaction_log[-1]


# Setiap fungsi uji mengembalikan (lulus, keterangan).
def expects_error(action, error_type) -> tuple[bool, str]:
    try:
        action()
    except error_type as err:
        return True, f"{type(err).__name__}: {err}"
    except Exception as err:
        return False, f"Error tak sesuai: {type(err).__name__}: {err}"
    return False, "Tidak ada error, data salah diterima"


def check(condition: bool, detail: str) -> tuple[bool, str]:
    return condition, detail


def test_negative_price():
    return expects_error(lambda: Product("P", "A", -1, 5), ValueError)


def test_negative_stock():
    return expects_error(lambda: Product("P", "A", 1000, -1), ValueError)


def test_discount_over_100():
    return expects_error(
        lambda: Product.create_discounted_product("P", "A", 1000, 150, 1),
        ValueError,
    )


def test_discount_negative():
    return expects_error(
        lambda: Product.create_discounted_product("P", "A", 1000, -50, 1),
        ValueError,
    )


def test_negative_tax():
    return expects_error(lambda: Product.calculate_tax(-1), ValueError)


def test_abstract_gateway():
    return expects_error(lambda: PaymentGateway("Tes"), TypeError)


def test_quantity_zero():
    service = new_service()
    ok = service.add_to_order(new_order(), new_product(), 0)
    msg = last_log(service)
    return check(not ok and "GAGAL (validasi)" in msg, msg)


def test_quantity_negative():
    service = new_service()
    ok = service.add_to_order(new_order(), new_product(), -3)
    msg = last_log(service)
    return check(not ok and "GAGAL (validasi)" in msg, msg)


def test_quantity_over_stock():
    service, product = new_service(), new_product()
    ok = service.add_to_order(new_order(), product, 99)
    msg = last_log(service)
    good = not ok and "GAGAL (stok)" in msg and product.stock == 5
    return check(good, msg)


def test_valid_item_reduces_stock():
    service, product = new_service(), new_product()
    ok = service.add_to_order(new_order(), product, 2)
    return check(ok and product.stock == 3, f"stok sisa {product.stock}")


def test_add_item_to_paid_order():
    service, product, order = new_service(), new_product(), new_order()
    service.add_to_order(order, product, 1)
    service.checkout(order)
    ok = service.add_to_order(order, product, 1)
    return check(not ok, last_log(service))


def test_empty_order_checkout():
    service = new_service()
    ok = service.checkout(new_order())
    msg = last_log(service)
    return check(not ok and "Order kosong" in msg, msg)


def test_checkout_twice():
    service, product, order = new_service(), new_product(), new_order()
    service.add_to_order(order, product, 1)
    service.checkout(order)
    ok = service.checkout(order)
    msg = last_log(service)
    return check(not ok and "berstatus PAID" in msg, msg)


def test_failed_payment():
    service, product, order = (
        new_service(FailingGateway()), new_product(), new_order()
    )
    service.add_to_order(order, product, 1)
    ok = service.checkout(order)
    msg = last_log(service)
    good = (
        not ok
        and "GAGAL (pembayaran)" in msg
        and "Gateway Gagal" in msg
        and order.status == "PENDING"
    )
    return check(good, msg)


def test_credit_card_success():
    service = new_service(CreditCardPayment("1234567812345678", "12/28"))
    product, order = new_product(), new_order()
    service.add_to_order(order, product, 1)
    ok = service.checkout(order)
    return check(ok and order.status == "PAID", last_log(service))


def test_cancel_pending_restores_stock():
    service, product, order = new_service(), new_product(), new_order()
    service.add_to_order(order, product, 2)
    service.cancel_order(order)
    good = order.status == "CANCELLED" and product.stock == 5
    return check(good, f"status {order.status}, stok {product.stock}")


def test_cancel_paid_rejected():
    service, product, order = new_service(), new_product(), new_order()
    service.add_to_order(order, product, 1)
    service.checkout(order)
    service.cancel_order(order)
    msg = last_log(service)
    good = order.status == "PAID" and "BATAL DITOLAK" in msg
    return check(good, msg)


def test_custom_exception_messages():
    price = str(InvalidPriceError(-5))
    empty = str(EmptyOrderError())
    funds = str(InsufficientFundsError("OVO", 5000))
    good = (
        "Harga tidak valid: -5" in price
        and "Pesanan kosong" in empty
        and "OVO" in funds
        and "5000" in funds
    )
    return check(good, f"{price} | {empty} | {funds}")


def with_json(content: str | None, action):
    """Jalankan action(JsonPersistence) pada file JSON sementara."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "uji.json"
        if content is not None:
            path.write_text(content, encoding="utf-8")
        return action(JsonPersistence(path))


def test_json_missing():
    result = with_json(None, lambda store: store.load_data())
    return check(result == ([], [], []), "file tidak ada -> data kosong")


def test_json_empty():
    result = with_json("", lambda store: store.load_data())
    return check(result == ([], [], []), "file kosong -> data kosong")


def test_json_corrupt():
    return expects_error(
        lambda: with_json("{rusak", lambda store: store.load_data()),
        ValueError,
    )


def test_json_missing_field():
    content = '{"products": [{"product_id": "P1", "name": "A"}]}'
    return expects_error(
        lambda: with_json(content, lambda store: store.load_data()),
        KeyError,
    )


def test_json_unknown_customer():
    content = (
        '{"orders": [{"order_id": "O1", "customer_id": "X", "items": []}]}'
    )
    return expects_error(
        lambda: with_json(content, lambda store: store.load_data()),
        KeyError,
    )


def test_json_round_trip():
    def action(store: JsonPersistence):
        product, order = new_product(), new_order()
        order.add_item(product, 2)
        store.save_data([product], [order.customer], [order])
        products, customers, orders = store.load_data()
        return products, customers, orders

    products, customers, orders = with_json(None, action)
    good = (
        products[0].stock == 3
        and customers[0].name == "Budi"
        and len(orders[0].items) == 1
    )
    return check(good, "simpan lalu baca: data sama")


SCENARIOS = [
    ("Produk", "Harga negatif ditolak", test_negative_price),
    ("Produk", "Stok negatif ditolak", test_negative_stock),
    ("Produk", "Diskon 150% ditolak", test_discount_over_100),
    ("Produk", "Diskon -50% ditolak", test_discount_negative),
    ("Produk", "Pajak negatif ditolak", test_negative_tax),
    ("Abstrak", "PaymentGateway tidak bisa dibuat langsung",
     test_abstract_gateway),
    ("Pesanan", "Jumlah 0 ditolak", test_quantity_zero),
    ("Pesanan", "Jumlah negatif ditolak", test_quantity_negative),
    ("Pesanan", "Jumlah melebihi stok ditolak", test_quantity_over_stock),
    ("Pesanan", "Item valid mengurangi stok", test_valid_item_reduces_stock),
    ("Pesanan", "Tambah item ke order PAID ditolak",
     test_add_item_to_paid_order),
    ("Checkout", "Order kosong ditolak", test_empty_order_checkout),
    ("Checkout", "Checkout ulang order PAID ditolak", test_checkout_twice),
    ("Checkout", "Pembayaran gagal ditangani", test_failed_payment),
    ("Checkout", "Kartu kredit berhasil", test_credit_card_success),
    ("Batal", "Batal PENDING mengembalikan stok",
     test_cancel_pending_restores_stock),
    ("Batal", "Batal order PAID ditolak", test_cancel_paid_rejected),
    ("Exception", "Pesan custom exception informatif",
     test_custom_exception_messages),
    ("JSON", "File tidak ada -> data kosong", test_json_missing),
    ("JSON", "File kosong -> data kosong", test_json_empty),
    ("JSON", "JSON rusak memicu ValueError", test_json_corrupt),
    ("JSON", "Field hilang memicu KeyError", test_json_missing_field),
    ("JSON", "Pelanggan tak dikenal memicu KeyError",
     test_json_unknown_customer),
    ("JSON", "Simpan lalu baca konsisten", test_json_round_trip),
]


def main() -> None:
    passed = 0
    print(f"{'No':<3} {'Bagian':<10} {'Skenario':<42} Hasil")
    print("-" * 70)
    for number, (group, name, test) in enumerate(SCENARIOS, start=1):
        try:
            ok, detail = test()
        except Exception as err:
            ok, detail = False, f"Crash: {type(err).__name__}: {err}"
        passed += ok
        status = "LULUS" if ok else "GAGAL"
        print(f"{number:<3} {group:<10} {name:<42} {status}")
        print(f"      -> {detail}")
    print("-" * 70)
    print(f"Total: {passed}/{len(SCENARIOS)} lulus")


if __name__ == "__main__":
    main()
