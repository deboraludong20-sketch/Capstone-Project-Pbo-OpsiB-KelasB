"""Modul main.py - Hari 13: menu interaktif dan integrasi seluruh modul."""

from exceptions.custom_exceptions import DomainValidationError
from models.domain import (
    CreditCardPayment,
    Customer,
    EWalletPayment,
    Order,
    Product,
)
from models.services import CheckoutService
from storage.persistence import JsonPersistence


def read_text(prompt: str) -> str:
    return input(prompt).strip()


def read_int(prompt: str) -> int | None:
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("Input harus berupa angka bulat.")
        return None


class ShopApp:
    """Aplikasi toko online berbasis menu teks."""

    def __init__(self) -> None:
        self.storage = JsonPersistence()
        self.products: list[Product] = []
        self.customers: list[Customer] = []
        self.orders: list[Order] = []
        try:
            data = self.storage.load_data()
            self.products, self.customers, self.orders = data
        except (ValueError, KeyError) as err:
            print(f"Data tersimpan rusak, mulai dari kosong: {err}")
        if not self.products:
            self.products = [
                Product("P001", "Laptop Kerja", 10_400_000, 5),
                Product("P002", "Mouse", 150_000, 20),
            ]
        # Gateway awal hanya placeholder, diganti saat checkout.
        self.service = CheckoutService(EWalletPayment("OVO", "-"))

    def show_products(self) -> None:
        for p in self.products:
            print(
                f"{p.product_id} | {p.name} | "
                f"Rp{p.price:,.0f} | stok {p.stock}"
            )

    def add_customer(self) -> Customer:
        name = read_text("Nama pelanggan: ")
        email = read_text("Email: ")
        customer = Customer(f"C{len(self.customers) + 1:03d}", name, email)
        self.customers.append(customer)
        return customer

    def pick_customer(self) -> Customer:
        if not self.customers:
            return self.add_customer()
        for c in self.customers:
            print(f"{c.customer_id} | {c.get_info()}")
        cid = read_text("ID pelanggan (kosong = pelanggan baru): ")
        for c in self.customers:
            if c.customer_id == cid:
                return c
        return self.add_customer()

    def new_order(self) -> None:
        customer = self.pick_customer()
        order = Order(f"ORD-{len(self.orders) + 1:03d}", customer)
        self.orders.append(order)
        print(f"Pesanan {order.order_id} dibuat untuk {customer.name}.")

    def pick_order(self) -> Order | None:
        pending = [o for o in self.orders if o.status == "PENDING"]
        if not pending:
            print("Belum ada pesanan berstatus PENDING.")
            return None
        for o in pending:
            print(f"{o.order_id} | {o.customer.name} | {len(o.items)} item")
        oid = read_text("ID pesanan: ")
        for o in pending:
            if o.order_id == oid:
                return o
        print("ID pesanan tidak ditemukan.")
        return None

    def add_item(self) -> None:
        order = self.pick_order()
        if order is None:
            return
        self.show_products()
        pid = read_text("ID produk: ")
        product = next(
            (p for p in self.products if p.product_id == pid), None
        )
        if product is None:
            print("Produk tidak ditemukan.")
            return
        quantity = read_int("Jumlah: ")
        if quantity is None:
            return
        self.service.add_to_order(order, product, quantity)
        print(self.service.transaction_log[-1])

    def checkout(self) -> None:
        order = self.pick_order()
        if order is None:
            return
        print("1. Kartu kredit  2. E-Wallet")
        choice = read_text("Metode pembayaran: ")
        if choice == "1":
            gateway = CreditCardPayment(
                read_text("Nomor kartu: "), read_text("Masa berlaku: ")
            )
        elif choice == "2":
            gateway = EWalletPayment(
                read_text("Penyedia (OVO/GoPay): "), read_text("No. HP: ")
            )
        else:
            print("Metode pembayaran tidak valid.")
            return
        self.service.set_gateway(gateway)
        self.service.checkout(order)
        print(self.service.transaction_log[-1])

    def cancel_order(self) -> None:
        order = self.pick_order()
        if order is None:
            return
        self.service.cancel_order(order)
        print(self.service.transaction_log[-1])

    def show_orders(self) -> None:
        if not self.orders:
            print("Belum ada pesanan.")
        for o in self.orders:
            print(
                f"{o.order_id} | {o.customer.name} | {o.status} | "
                f"Rp{o.calculate_total():,.0f}"
            )

    def save(self) -> None:
        path = self.storage.save_data(
            self.products, self.customers, self.orders
        )
        print(f"Data disimpan ke {path}")

    def run(self) -> None:
        actions = {
            "1": self.show_products,
            "2": self.new_order,
            "3": self.add_item,
            "4": self.checkout,
            "5": self.show_orders,
            "6": self.save,
            "7": self.cancel_order,
        }
        while True:
            print(
                "\n=== TOKO ONLINE ===\n"
                "1. Lihat produk\n2. Buat pesanan\n3. Tambah item\n"
                "4. Checkout\n5. Lihat pesanan\n6. Simpan data\n"
                "7. Batalkan pesanan\n0. Keluar"
            )
            choice = read_text("Pilih menu: ")
            if choice == "0":
                self.save()
                print("Terima kasih.")
                break
            action = actions.get(choice)
            if action is None:
                print("Menu tidak tersedia.")
                continue
            try:
                action()
            except (DomainValidationError, ValueError) as err:
                print(f"Terjadi kesalahan: {err}")


def main() -> None:
    ShopApp().run()


if __name__ == "__main__":
    main()
