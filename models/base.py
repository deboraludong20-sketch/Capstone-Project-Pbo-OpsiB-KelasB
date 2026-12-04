"""Modul base.py — Hasil Hari 2: Base & Abstract Class Implementation."""

from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Kelas induk abstrak yang mendefinisikan kontrak pembayaran."""

    def __init__(self, gateway_name: str) -> None:
        self.gateway_name: str = gateway_name

    @abstractmethod
    def process_payment(self, amount: float) -> bool:
        """Memproses pembayaran sejumlah amount dan mengembalikan
        status sukses.
        """
        raise NotImplementedError
