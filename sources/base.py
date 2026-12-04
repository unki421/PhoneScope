from abc import ABC, abstractmethod


class ReputationSource(ABC):
    """Interface for public spam/reputation feeds; never return subscriber identity data."""

    @abstractmethod
    async def check(self, e164: str) -> dict:
        raise NotImplementedError
