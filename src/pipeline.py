"""Pipeline orchestrator that runs all six knowledge-base creation steps."""

from __future__ import annotations

import logging
from typing import Any

from src.client.api import DifyClient
from src.steps.data_source import DataSourceStep
from src.steps.document_processing import DocumentProcessingStep
from src.steps.embedding import EmbeddingStep
from src.steps.indexing_method import IndexingMethodStep
from src.steps.retrieval import RetrievalConfigStep
from src.steps.verification import VerificationStep

logger = logging.getLogger(__name__)


class KnowledgeBasePipeline:
    """Orchestrates the end-to-end knowledge base creation workflow.

    The six steps are executed sequentially.  Each step reads from and
    writes to a shared *context* dictionary that accumulates state.

    Args:
        client:       Authenticated Dify API client.
        config:       Parsed YAML configuration.
        dataset_name: Name for the new knowledge base.
    """

    def __init__(
        self,
        client: DifyClient,
        config: dict[str, Any],
        dataset_name: str = "My Knowledge Base",
    ) -> None:
        self.client = client
        self.config = config
        self.dataset_name = dataset_name

        self.steps = [
            DataSourceStep(client),
            DocumentProcessingStep(client),
            IndexingMethodStep(client),
            RetrievalConfigStep(client),
            EmbeddingStep(client),
            VerificationStep(client),
        ]

    def run(self) -> dict[str, Any]:
        """Execute all pipeline steps and return the final context."""
        context: dict[str, Any] = {
            "config": self.config,
            "dataset_name": self.dataset_name,
        }

        for i, step in enumerate(self.steps, 1):
            logger.info(
                "═══ Step %d/%d: %s ═══",
                i,
                len(self.steps),
                step.name,
            )
            try:
                context = step.run(context)
            except Exception:
                logger.exception("Step %d (%s) failed", i, step.name)
                raise

        logger.info("═══ Pipeline complete ═══")
        dataset_id = context.get("dataset_id", "unknown")
        logger.info("Knowledge base ID: %s", dataset_id)
        return context

    def __repr__(self) -> str:
        return (
            f"KnowledgeBasePipeline(steps={len(self.steps)}, "
            f"dataset_name={self.dataset_name!r})"
        )
