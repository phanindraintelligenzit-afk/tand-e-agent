"""Base HRIS integration."""

from abc import ABC, abstractmethod


class BaseHRISProvider(ABC):
    @abstractmethod
    async def get_employee(self, employee_id: str) -> dict:
        pass