from .fedex import FedExAdapter
from .delhivery import DelhiveryAdapter
from .bluedart import BlueDartAdapter
from .dtdc import DTDCAdapter
from .indiapost import IndiaPostAdapter
from .base import BaseCourierAdapter
from typing import Dict, Type

class AdapterFactory:
    _adapters: Dict[str, Type[BaseCourierAdapter]] = {
        "FEDEX": FedExAdapter,
        "DELHIVERY": DelhiveryAdapter,
        "BLUEDART": BlueDartAdapter,
        "DTDC": DTDCAdapter,
        "INDIAPOST": IndiaPostAdapter
    }

    @classmethod
    def get_adapter(cls, provider_code: str) -> BaseCourierAdapter:
        adapter_class = cls._adapters.get(provider_code.upper())
        if not adapter_class:
            raise ValueError(f"No adapter found for provider: {provider_code}")
        return adapter_class()
