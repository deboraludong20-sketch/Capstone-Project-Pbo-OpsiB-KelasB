# =====================================================================
# HARI 8: Error Validasi Data & Kondisi Domain (Harga, Jumlah, Stok)
# =====================================================================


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
            or f"Harga tidak valid: {price}. "
            "Harga harus lebih dari atau sama dengan 0."
        )
        super().__init__(msg)


class InvalidQuantityError(DomainValidationError):
    """Dilempar saat jumlah/kuantitas item tidak valid (misalnya <= 0)."""

    def __init__(self, quantity: int, message: str | None = None):
        self.quantity = quantity
        msg = (
            message
            or f"Jumlah tidak valid: {quantity}. "
            "Jumlah harus lebih besar dari 0."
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
            f"Stok '{product_name}' tidak cukup: "
            f"diminta {requested}, tersedia {available}."
        )
        super().__init__(msg)


# =====================================================================
# HARI 11: Error Proses Pembayaran & Transaksi
# =====================================================================


class TransactionError(Exception):
    """Base exception untuk kesalahan saat proses transaksi atau pembayaran."""

    def __init__(self, message: str = "Terjadi kesalahan pada transaksi."):
        self.message = message
        super().__init__(self.message)


class EmptyOrderError(TransactionError):
    """Dilempar saat checkout dilakukan pada pesanan yang kosong."""

    def __init__(
        self, message: str = "Pesanan kosong, tidak bisa melakukan checkout."
    ):
        super().__init__(message)


class PaymentFailedError(TransactionError):
    """Dilempar saat proses pembayaran gagal diproses oleh payment gateway."""

    def __init__(
        self,
        method: str = "Unknown",
        reason: str = "Pembayaran gagal diproses.",
        amount: float | int | None = None,
    ):
        self.method = method
        self.reason = reason
        self.amount = amount
        if amount is not None:
            msg = f"Pembayaran via {method} sebesar {amount} gagal: {reason}"
        else:
            msg = f"Pembayaran via {method} gagal: {reason}"
        super().__init__(msg)


class InsufficientFundsError(PaymentFailedError):
    """Dilempar saat saldo e-wallet atau limit kartu tidak mencukupi."""

    def __init__(
        self,
        method: str,
        required_amount: float | int,
        available_balance: float | int | None = None,
        message: str | None = None,
    ):
        self.required_amount = required_amount
        self.available_balance = available_balance
        if message:
            reason = message
        elif available_balance is not None:
            reason = (
                f"Saldo/limit kurang (dibutuhkan {required_amount}, "
                f"tersedia {available_balance})."
            )
        else:
            reason = (
                "Saldo/limit tidak mencukupi "
                f"untuk nominal {required_amount}."
            )
        super().__init__(
            method=method, reason=reason, amount=required_amount
        )
