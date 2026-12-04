"""Modul domain.py — Hasil Hari 3 (Inheritance)
& Hari 4 (Composition/Aggregation).
"""

from __future__ import annotations

from models.base import PaymentGateway


class CreditCardPayment(PaymentGateway):
    """Implementasi pembayaran menggunakan kartu kredit (Hari 3)."""

    def __init__(self, card_number: str, expiry_date: str) -> None:
        super().__init__(gateway_name="Credit Card Gateway")
        self.card_number: str = card_number
        self.expiry_date: str = expiry_date

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            return False
        masked = f"****-{self.card_number[-4:]}"
        print(
            f"[{self.gateway_name}] Memproses Rp{amount:,.0f} "
            f"via kartu {masked} (exp {self.expiry_date})."
        )
        return True


class EWalletPayment(PaymentGateway):
    """Implementasi pembayaran menggunakan dompet digital (Hari 3)."""

    def __init__(self, wallet_provider: str, phone_number: str) -> None:
        super().__init__(gateway_name=f"E-Wallet ({wallet_provider})")
        self.wallet_provider: str = wallet_provider
        self.phone_number: str = phone_number

    def process_payment(self, amount: float) -> bool:
        if amount <= 0:
            return False
        print(
            f"[{self.gateway_name}] Memproses Rp{amount:,.0f} "
            f"ke nomor {self.phone_number}."
        )
        return True


class Product:
    """Entitas produk dengan enkapsulasi stok & harga,
    @classmethod, dan @staticmethod (Hari 4).
    """

    DEFAULT_TAX_RATE: float = 0.11  # PPN 11%

    def __init__(
        self, product_id: str, name: str, price: float, stock: int
    ) -> None:
        self.product_id: str = product_id
        self.name: str = name
        self.__price: float = 0.0
        self.__stock: int = 0
        self.price = price
        self.stock = stock

    @property
    def price(self) -> float:
        return self.__price

    @price.setter
    def price(self, value: float) -> None:
        if value < 0:
            raise ValueError("Harga produk tidak boleh negatif.")
        self.__price = float(value)

    @property
    def stock(self) -> int:
        return self.__stock

    @stock.setter
    def stock(self, value: int) -> None:
        if value < 0:
            raise ValueError("Stok barang tidak boleh negatif.")
        self.__stock = int(value)

    def reduce_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Jumlah pengurangan stok harus lebih dari 0.")
        if quantity > self.__stock:
            raise ValueError(
                f"Stok '{self.name}' tidak mencukupi "
                f"(tersedia: {self.__stock})."
            )
        self.stock = self.__stock - quantity

    @classmethod
    def create_discounted_product(
        cls,
        product_id: str,
        name: str,
        original_price: float,
        discount_percent: float,
        stock: int,
    ) -> Product:
        """Factory method untuk membuat produk dengan harga setelah diskon."""
        if not 0 <= discount_percent <= 100:
            raise ValueError("Persentase diskon harus antara 0 hingga 100.")
        final_price = original_price * (1 - discount_percent / 100)
        return cls(
            product_id=product_id, name=name, price=final_price, stock=stock
        )

    @staticmethod
    def calculate_tax(
        amount: float, tax_rate: float = DEFAULT_TAX_RATE
    ) -> float:
        """Menghitung pajak standar dari suatu nominal transaksi."""
        if amount < 0:
            raise ValueError(
                "Nominal untuk perhitungan pajak tidak boleh negatif."
                )
        return round(amount * tax_rate, 2)


class Customer:
    """Entitas pelanggan yang dibuat secara independen
    di luar Order (Aggregation).
    """

    def __init__(self, customer_id: str, name: str, email: str) -> None:
        self.customer_id: str = customer_id
        self.name: str = name
        self.email: str = email

    def get_info(self) -> str:
        return f"{self.name} ({self.email})"


class OrderItem:
    """Bagian internal dari Order yang dibuat saat
    transaksi berlangsung (Composition).
    """

    def __init__(self, product: Product, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Kuantitas item harus lebih dari 0.")
        self.product: Product = product
        self.quantity: int = quantity
        self.unit_price: float = product.price

    def get_subtotal(self) -> float:
        return self.unit_price * self.quantity


class Order:
    """Kelas utama yang mengintegrasikan Composition (OrderItem)
    dan Aggregation (Customer, Product).
    """

    def __init__(self, order_id: str, customer: Customer) -> None:
        self.order_id: str = order_id
        self.customer: Customer = customer  # Aggregation: objek dari luar
        self.items: list[OrderItem] = []    # Composition: dikelola internal
        self.status: str = "PENDING"

    def add_item(self, product: Product, quantity: int) -> None:
        """Membuat instance OrderItem secara internal (Composition)
        & mengurangi stok.
        """
        product.reduce_stock(quantity)
        item = OrderItem(product=product, quantity=quantity)
        self.items.append(item)

    def calculate_subtotal(self) -> float:
        return sum(item.get_subtotal() for item in self.items)

    def calculate_total(self) -> float:
        subtotal = self.calculate_subtotal()
        tax = Product.calculate_tax(subtotal)
        return subtotal + tax

    def checkout(self, gateway: PaymentGateway) -> bool:
        if not self.items:
            raise ValueError("Pesanan masih kosong.")
        total = self.calculate_total()
        success = gateway.process_payment(total)
        if success:
            self.status = "PAID"
        return success
