"""Step 3 — Indexing Method Selection.

Chooses the indexing technique (high-quality embeddings vs. economy
keyword extraction) and records the embedding model settings.
"""

from __future__ import annotations

from typing import Any

from src.steps.base import PipelineStep

# Display labels matching web/hooks/use-knowledge.ts
_TECHNIQUE_LABELS = {
    "high_quality": "High Quality",
    "economy": "Economy",
}
_METHOD_LABELS = {
    "semantic_search": "Semantic Search",
    "full_text_search": "Full-Text Search",
    "hybrid_search": "Hybrid Search",
    "keyword_search": "Inverted Index",
}


class IndexingMethodStep(PipelineStep):
    """Select indexing technique and embedding model."""

    @property
    def name(self) -> str:
        return "Indexing Method Selection"

    def run(self, context: dict[str, Any]) -> dict[str, Any]:
        cfg = context["config"]["indexing"]

        technique = cfg.get("technique", "high_quality")
        doc_form = cfg.get("doc_form", "text_model")
        doc_language = cfg.get("doc_language", "English")

        context["indexing_technique"] = technique
        context["doc_form"] = doc_form
        context["doc_language"] = doc_language
        context["embedding_model"] = cfg.get("embedding_model", "")
        context["embedding_model_provider"] = cfg.get("embedding_model_provider", "")

        technique_label = _TECHNIQUE_LABELS.get(technique, technique)
        retrieval_cfg = context["config"].get("retrieval", {})
        method = retrieval_cfg.get("search_method", "hybrid_search")
        if technique == "economy":
            method_label = "Inverted Index"
        else:
            method_label = _METHOD_LABELS.get(method, method)

        self.logger.info(
            "Indexing: %s · %s  (doc_form=%s, language=%s)",
            technique_label,
            method_label,
            doc_form,
            doc_language,
        )

        if technique == "high_quality" and not context["embedding_model"]:
            self.logger.warning(
                "High-quality indexing selected but no embedding model configured. "
                "Set indexing.embedding_model and indexing.embedding_model_provider "
                "in the config or let the Dify server choose a default."
            )

        return context
