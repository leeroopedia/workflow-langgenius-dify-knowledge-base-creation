"""Step 4 — Embedding and Indexing Execution.

Submits documents for processing and polls until indexing completes
(or times out).
"""

from __future__ import annotations

import time
from typing import Any

from src.models.dataset import DocumentIndexingStatus
from src.steps.base import PipelineStep

#: Seconds between polling attempts
POLL_INTERVAL = 5
#: Maximum total seconds to wait for indexing
MAX_WAIT = 600

#: Terminal indexing states
_TERMINAL_STATES = {
    DocumentIndexingStatus.COMPLETED.value,
    DocumentIndexingStatus.ERROR.value,
    DocumentIndexingStatus.PAUSED.value,
}


class EmbeddingStep(PipelineStep):
    """Create documents and monitor their indexing progress."""

    @property
    def name(self) -> str:
        return "Embedding & Indexing Execution"

    def run(self, context: dict[str, Any]) -> dict[str, Any]:
        dataset_id = context["dataset_id"]
        process_rule = context["process_rule"]

        # Build the document creation request
        body: dict[str, Any] = {
            "data_source": context["data_source"],
            "indexing_technique": context["indexing_technique"],
            "doc_form": context["doc_form"],
            "doc_language": context["doc_language"],
            "process_rule": process_rule.to_dict(),
            "retrieval_model": context.get("retrieval_config_dict", {}),
        }

        if context.get("embedding_model"):
            body["embedding_model"] = context["embedding_model"]
        if context.get("embedding_model_provider"):
            body["embedding_model_provider"] = context["embedding_model_provider"]

        # Request an indexing estimate first
        try:
            estimate_body = {**body, "dataset_id": dataset_id}
            estimate = self.client.get_file_indexing_estimate(estimate_body)
            self.logger.info(
                "Estimate: %d tokens, %d segments, cost=%s %s",
                estimate.get("tokens", 0),
                estimate.get("total_segments", 0),
                estimate.get("total_price", 0),
                estimate.get("currency", "USD"),
            )
            context["indexing_estimate"] = estimate
        except Exception as exc:
            self.logger.debug("Could not fetch indexing estimate: %s", exc)

        # Create the document(s)
        self.logger.info("Submitting documents for indexing...")
        result = self.client.create_document(dataset_id, body)

        batch_id = result.get("batch", "")
        documents = result.get("documents", [])
        context["batch_id"] = batch_id
        context["documents"] = documents
        self.logger.info(
            "Batch %s created with %d document(s)", batch_id, len(documents)
        )

        # Poll for completion
        if batch_id:
            self._poll_batch(dataset_id, batch_id)
        elif documents:
            for doc in documents:
                self._poll_document(dataset_id, doc["id"])

        return context

    def _poll_batch(self, dataset_id: str, batch_id: str) -> None:
        """Poll batch indexing status until all documents finish."""
        elapsed = 0.0
        while elapsed < MAX_WAIT:
            status_resp = self.client.get_indexing_status_batch(dataset_id, batch_id)
            docs = status_resp.get("data", [])
            if not docs:
                break

            all_done = all(
                d.get("indexing_status") in _TERMINAL_STATES for d in docs
            )
            completed = sum(
                1 for d in docs
                if d.get("indexing_status") == DocumentIndexingStatus.COMPLETED.value
            )
            self.logger.info(
                "Indexing progress: %d/%d completed (%.0fs elapsed)",
                completed,
                len(docs),
                elapsed,
            )

            if all_done:
                errors = [
                    d for d in docs
                    if d.get("indexing_status") == DocumentIndexingStatus.ERROR.value
                ]
                if errors:
                    self.logger.warning(
                        "%d document(s) encountered errors during indexing",
                        len(errors),
                    )
                else:
                    self.logger.info("All documents indexed successfully")
                return

            time.sleep(POLL_INTERVAL)
            elapsed += POLL_INTERVAL

        self.logger.warning("Indexing poll timed out after %.0fs", MAX_WAIT)

    def _poll_document(self, dataset_id: str, document_id: str) -> None:
        """Poll a single document's indexing status."""
        elapsed = 0.0
        while elapsed < MAX_WAIT:
            status = self.client.get_indexing_status(dataset_id, document_id)
            idx_status = status.get("indexing_status", "")
            self.logger.info(
                "Document %s: %s (%d/%d segments, %.0fs elapsed)",
                document_id,
                idx_status,
                status.get("completed_segments", 0),
                status.get("total_segments", 0),
                elapsed,
            )

            if idx_status in _TERMINAL_STATES:
                if idx_status == DocumentIndexingStatus.ERROR.value:
                    self.logger.error(
                        "Document %s failed: %s", document_id, status.get("error")
                    )
                return

            time.sleep(POLL_INTERVAL)
            elapsed += POLL_INTERVAL

        self.logger.warning(
            "Document %s: poll timed out after %.0fs", document_id, MAX_WAIT
        )
