"""Low-level HTTP client for the Dify console API."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import requests

logger = logging.getLogger(__name__)


class DifyClient:
    """Thin wrapper around the Dify console REST API.

    Args:
        api_base: Root URL of the Dify console API
                  (e.g. ``http://localhost/console/api``).
        api_key:  Bearer token for authentication.
    """

    def __init__(self, api_base: str, api_key: str) -> None:
        self.api_base = api_base.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    # -- helpers -----------------------------------------------------------

    def _url(self, path: str) -> str:
        return f"{self.api_base}{path}"

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        resp = self.session.get(self._url(path), params=params)
        resp.raise_for_status()
        return resp.json()

    def _post(self, path: str, json: dict[str, Any] | None = None) -> Any:
        resp = self.session.post(self._url(path), json=json)
        resp.raise_for_status()
        return resp.json()

    def _patch(self, path: str, json: dict[str, Any] | None = None) -> Any:
        resp = self.session.patch(self._url(path), json=json)
        resp.raise_for_status()
        return resp.json()

    def _upload(self, path: str, file_path: Path) -> Any:
        """Upload a file using multipart/form-data."""
        url = self._url(path)
        headers = {k: v for k, v in self.session.headers.items() if k != "Content-Type"}
        with open(file_path, "rb") as fh:
            resp = self.session.post(
                url,
                files={"file": (file_path.name, fh)},
                headers=headers,
            )
        resp.raise_for_status()
        return resp.json()

    # -- Datasets (Knowledge Bases) ----------------------------------------

    def create_empty_dataset(self, name: str) -> dict[str, Any]:
        """Create an empty knowledge base.

        Corresponds to ``POST /datasets``.
        """
        logger.info("Creating dataset '%s'", name)
        return self._post("/datasets", json={"name": name})

    def get_dataset(self, dataset_id: str) -> dict[str, Any]:
        """Fetch details of an existing dataset.

        Corresponds to ``GET /datasets/{dataset_id}``.
        """
        return self._get(f"/datasets/{dataset_id}")

    def update_dataset(self, dataset_id: str, body: dict[str, Any]) -> dict[str, Any]:
        """Update dataset settings (retrieval model, embedding, etc.).

        Corresponds to ``PATCH /datasets/{dataset_id}``.
        """
        return self._patch(f"/datasets/{dataset_id}", json=body)

    # -- Process rules -----------------------------------------------------

    def get_process_rule(self, document_id: str | None = None) -> dict[str, Any]:
        """Fetch the default (or document-specific) process rule.

        Corresponds to ``GET /datasets/process-rule``.
        """
        params = {}
        if document_id:
            params["document_id"] = document_id
        return self._get("/datasets/process-rule", params=params)

    # -- Document creation -------------------------------------------------

    def create_first_document(self, body: dict[str, Any]) -> dict[str, Any]:
        """Create a dataset and its first document in one call.

        Corresponds to ``POST /datasets/init``.
        """
        return self._post("/datasets/init", json=body)

    def create_document(self, dataset_id: str, body: dict[str, Any]) -> dict[str, Any]:
        """Add a document to an existing dataset.

        Corresponds to ``POST /datasets/{dataset_id}/documents``.
        """
        return self._post(f"/datasets/{dataset_id}/documents", json=body)

    def upload_file(self, file_path: Path) -> dict[str, Any]:
        """Upload a local file to Dify and return the file record.

        Corresponds to ``POST /files/upload``.
        """
        logger.info("Uploading file: %s", file_path.name)
        return self._upload("/files/upload", file_path)

    # -- Indexing -----------------------------------------------------------

    def get_indexing_estimate(
        self, dataset_id: str, document_id: str
    ) -> dict[str, Any]:
        """Fetch token/segment estimates for a document.

        Corresponds to ``GET /datasets/{dataset_id}/documents/{document_id}/indexing-estimate``.
        """
        return self._get(
            f"/datasets/{dataset_id}/documents/{document_id}/indexing-estimate"
        )

    def get_indexing_status(
        self, dataset_id: str, document_id: str
    ) -> dict[str, Any]:
        """Poll the indexing status of a single document.

        Corresponds to ``GET /datasets/{dataset_id}/documents/{document_id}/indexing-status``.
        """
        return self._get(
            f"/datasets/{dataset_id}/documents/{document_id}/indexing-status"
        )

    def get_indexing_status_batch(
        self, dataset_id: str, batch_id: str
    ) -> dict[str, Any]:
        """Poll the indexing status of a batch of documents.

        Corresponds to ``GET /datasets/{dataset_id}/batch/{batch_id}/indexing-status``.
        """
        return self._get(
            f"/datasets/{dataset_id}/batch/{batch_id}/indexing-status"
        )

    def get_file_indexing_estimate(self, body: dict[str, Any]) -> dict[str, Any]:
        """Estimate indexing cost before creating documents.

        Corresponds to ``POST /datasets/indexing-estimate``.
        """
        return self._post("/datasets/indexing-estimate", json=body)

    # -- Hit testing -------------------------------------------------------

    def hit_testing(
        self,
        dataset_id: str,
        query: str,
        retrieval_model: dict[str, Any],
    ) -> dict[str, Any]:
        """Run a test query against the knowledge base.

        Corresponds to ``POST /datasets/{dataset_id}/hit-testing``.
        """
        return self._post(
            f"/datasets/{dataset_id}/hit-testing",
            json={"query": query, "retrieval_model": retrieval_model},
        )

    def get_testing_records(
        self, dataset_id: str, page: int = 1, limit: int = 20
    ) -> dict[str, Any]:
        """Fetch historical hit-testing records.

        Corresponds to ``GET /datasets/{dataset_id}/queries``.
        """
        return self._get(
            f"/datasets/{dataset_id}/queries",
            params={"page": page, "limit": limit},
        )

    def __repr__(self) -> str:
        return f"DifyClient(api_base={self.api_base!r})"
