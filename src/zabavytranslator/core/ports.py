from abc import ABC, abstractmethod
from typing import Optional

from zabavytranslator.core.models import PipelinePayload


class IHandler(ABC):
    @abstractmethod
    def set_next(self, handler: "IHandler") -> "IHandler":
        raise NotImplementedError

    @abstractmethod
    def handle(self, payload: PipelinePayload) -> PipelinePayload:
        raise NotImplementedError


class AbstractHandler(IHandler):
    _next_handler: Optional[IHandler] = None
    
    def __init__(self, next_handler: IHandler | None = None) -> None:
        self._next_handler: IHandler | None = next_handler

    def set_next(self, handler: IHandler) -> IHandler:
        self._next_handler = handler
        return handler

    def handle(self, payload: PipelinePayload) -> PipelinePayload:
        updated_payload: PipelinePayload = self._run(payload=payload)
        if self._next_handler is not None:
            return self._next_handler.handle(payload=updated_payload)
        return updated_payload

    @abstractmethod
    def _run(self, payload: PipelinePayload) -> PipelinePayload:
        raise NotImplementedError