"""Base ERP integration class."""

from abc import ABC, abstractmethod


class BaseERPIntegration(ABC):
    @abstractmethod
    async def sync_journal_entry(self, entry: dict) -> dict:
        pass