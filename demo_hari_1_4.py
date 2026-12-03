"""Skrip uji cepat untuk memastikan hasil Hari 1–4 berjalan tanpa error."""

from models.domain import (
    CreditCardPayment,
    Customer,
    EWalletPayment,
    Order,
    Product,
)


def run_demo() -> None:
    # 1. Membuat objek di luar Order (Aggregation)
    customer = Customer("CUST-01", "Andi Pratama", "andi@unsrat.ac.id")
    laptop = Product("PRD-01", "Laptop Kerja", 10_000_000, 5)
    mouse = Product.create_discounted_product(
        product_id="PRD-02",
        name="Mouse Wireless (Diskon 20%)",
        original_price=250_000,
        discount_percent=20,
        stock=10,
    )

    # 2. Membuat Order & menambahkan OrderItem secara internal (Composition)
    order = Order("ORD-001", customer)
    order.add_item(laptop, 1)
    order.add_item(mouse, 2)

    print(f"Pelanggan : {customer.get_info()}")
    print(f"Subtotal  : Rp{order.calculate_subtotal():,.0f}")
    print(f"Total+PPN : Rp{order.calculate_total():,.0f}")

    # 3. Menguji Polymorphism & Inheritance pada PaymentGateway
    ewallet = EWalletPayment("OVO", "081234567890")
    paid = order.checkout(ewallet)
    print(f"Status    : {order.status} (Sukses: {paid})")
    print(f"Sisa stok {laptop.name}: {laptop.stock}")


if __name__ == "__main__":
    run_demo()
