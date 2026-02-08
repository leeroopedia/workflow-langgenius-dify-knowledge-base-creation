"""Step 6 — Knowledge Base Verification.

Runs test queries against the newly created knowledge base using the
hit-testing API and reports results.
"""

from __future__ import annotations

from typing import Any

from src.models.dataset import HitTestingResult
from src.steps.base import PipelineStep


class VerificationStep(PipelineStep):
    """Test the knowledge base with sample queries."""

    @property
    def name(self) -> str:
        return "Knowledge Base Verification"

    def run(self, context: dict[str, Any]) -> dict[str, Any]:
        dataset_id = context.get("dataset_id")
        if not dataset_id:
            self.logger.warning("No dataset_id in context — skipping verification")
            return context

        retrieval_dict = context.get("retrieval_config_dict", {})
        test_queries = context["config"].get("verification", {}).get("test_queries", [])

        if not test_queries:
            self.logger.info("No test queries configured — skipping verification")
            return context

        all_results: list[dict[str, Any]] = []

        for query in test_queries:
            self.logger.info("Hit testing: %r", query)
            try:
                response = self.client.hit_testing(dataset_id, query, retrieval_dict)
                records = response.get("records", [])
                self.logger.info("  → %d chunk(s) matched", len(records))

                parsed = []
                for i, record in enumerate(records, 1):
                    segment = record.get("segment") or record.get("content", {})
                    hit = HitTestingResult(
                        content=segment.get("content", ""),
                        score=record.get("score", 0.0),
                        word_count=segment.get("word_count", 0),
                        document_name=segment.get("document", {}).get("name", ""),
                    )
                    self.logger.info(
                        "  [%d] score=%.4f  words=%d  doc=%s",
                        i,
                        hit.score,
                        hit.word_count,
                        hit.document_name,
                    )
                    self.logger.info("      %s", hit.content[:120])
                    parsed.append(hit)

                all_results.append({"query": query, "results": parsed})

            except Exception as exc:
                self.logger.error("Hit testing failed for %r: %s", query, exc)
                all_results.append({"query": query, "error": str(exc)})

        context["verification_results"] = all_results
        return context
