"""Step 5 — Retrieval Configuration.

Builds the retrieval settings (search method, top-K, reranking, score
threshold) and persists them on the dataset.
"""

from __future__ import annotations

from typing import Any

from src.models.dataset import (
    RerankingModel,
    RetrievalConfig,
    SearchMethod,
)
from src.steps.base import PipelineStep


class RetrievalConfigStep(PipelineStep):
    """Configure retrieval strategy for the knowledge base."""

    @property
    def name(self) -> str:
        return "Retrieval Configuration"

    def run(self, context: dict[str, Any]) -> dict[str, Any]:
        cfg = context["config"].get("retrieval", {})

        reranking_cfg = cfg.get("reranking_model", {})
        reranking_model = RerankingModel(
            reranking_provider_name=reranking_cfg.get("reranking_provider_name", ""),
            reranking_model_name=reranking_cfg.get("reranking_model_name", ""),
        )

        weights = cfg.get("weights")
        retrieval_config = RetrievalConfig(
            search_method=SearchMethod(cfg.get("search_method", "hybrid_search")),
            top_k=cfg.get("top_k", 3),
            score_threshold_enabled=cfg.get("score_threshold_enabled", False),
            score_threshold=cfg.get("score_threshold", 0.5),
            reranking_enable=cfg.get("reranking_enable", False),
            reranking_model=reranking_model,
            weights=weights,
        )

        context["retrieval_config"] = retrieval_config
        context["retrieval_config_dict"] = retrieval_config.to_dict()

        self.logger.info(
            "Retrieval: method=%s, top_k=%d, threshold=%s (enabled=%s), rerank=%s",
            retrieval_config.search_method.value,
            retrieval_config.top_k,
            retrieval_config.score_threshold,
            retrieval_config.score_threshold_enabled,
            retrieval_config.reranking_enable,
        )

        # Persist retrieval settings on the dataset
        dataset_id = context.get("dataset_id")
        if dataset_id:
            try:
                self.client.update_dataset(
                    dataset_id,
                    {"retrieval_model": retrieval_config.to_dict()},
                )
                self.logger.info("Retrieval config saved to dataset %s", dataset_id)
            except Exception as exc:
                self.logger.warning("Could not update dataset retrieval config: %s", exc)

        return context
