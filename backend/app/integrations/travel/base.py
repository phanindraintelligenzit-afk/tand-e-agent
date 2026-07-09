"""Base travel API integration."""

from abc import ABC, abstractmethod


class BaseTravelProvider(ABC):
    @abstractmethod
    async def search_flights(self, origin: str, destination: str, date: str) -> list:
        pass