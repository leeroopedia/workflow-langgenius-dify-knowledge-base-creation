"""Base class for pipeline steps."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

from src.client.api import DifyClient


class PipelineStep(ABC):
    """Abstract base for each step in the knowledge-base creation pipeline.

    Each concrete step receives the shared ``DifyClient`` and a mutable
    *context* dictionary that accumulates results across steps.
    """

    def __init__(self, client: DifyClient) -> None:
        self.client = client
        self.logger = logging.getLogger(self.__class__.__name__)

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable step name shown in logs."""

    @abstractmethod
    def run(self, context: dict[str, Any]) -> dict[str, Any]:
        """Execute the step, reading from and writing to *context*.

        Returns:
            The (potentially mutated) context dictionary.
        """

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"
