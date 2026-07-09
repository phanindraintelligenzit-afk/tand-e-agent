"""Base payment gateway integration."""

from abc import ABC, abstractmethod


class BasePaymentGateway(ABC):
    @abstractmethod
    async def submit_payment(self, amount: float, currency: str, destination: str) -> dict:
        pass