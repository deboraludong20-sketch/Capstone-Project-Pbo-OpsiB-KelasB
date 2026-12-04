# =====================================================================
# HARI 8: Error Validasi Data & Kondisi Domain (Harga, Jumlah, Stok)
# =====================================================================


class DomainValidationError(Exception):
    """Base exception untuk kesalahan validasi data atau aturan domain."""

    def _init_(self, message: str = "Data domain tidak valid."):
        self.message = message
        super()._init_(self.message)


class InvalidPriceError(DomainValidationError):
    """Dilempar saat harga bernilai negatif atau tidak valid."""

    def _init_(self, price: float | int, message: str | None = None):
        self.price = price
        msg = (
            message
            or f"Harga tidak valid: {price}. Harga harus lebih dari atau sama dengan 0."
        )
        super()._init_(msg)


class InvalidQuantityError(DomainValidationError):
    """Dilempar saat jumlah/kuantitas item tidak valid (misalnya <= 0)."""

    def _init_(self, quantity: int, message: str | None = None):
        self.quantity = quantity
        msg = (
            message
            or f"Jumlah tidak valid: {quantity}. Jumlah harus lebih besar dari 0."
        )
        super()._init_(msg)


class InsufficientStockError(DomainValidationError):
    """Dilempar saat stok produk tidak mencukupi permintaan."""

    def _init_(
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
        super()._init_(msg)


# =====================================================================
# HARI 11: Error Proses Pembayaran & Transaksi
# =====================================================================


class TransactionError(Exception):
    """Base exception untuk kesalahan saat proses transaksi atau pembayaran."""

    def _init_(self, message: str = "Terjadi kesalahan pada transaksi."):
        self.message = message
        super()._init_(self.message)


class EmptyOrderError(TransactionError):
    """Dilempar saat checkout dilakukan pada pesanan yang kosong."""

    def _init_(
        self, message: str = "Pesanan kosong, tidak bisa melakukan checkout."
    ):
        super()._init_(message)


class PaymentFailedError(TransactionError):
    """Dilempar saat proses pembayaran gagal diproses oleh payment gateway."""

    def _init_(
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
        super()._init_(msg)


class InsufficientFundsError(PaymentFailedError):
    """Dilempar saat saldo e-wallet atau limit kartu kredit tidak mencukupi."""

    def _init_(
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
            reason = f"Saldo/limit tidak mencukupi untuk nominal {required_amount}."
        super()._init_(method=method, reason=reason, amount=required_amount)