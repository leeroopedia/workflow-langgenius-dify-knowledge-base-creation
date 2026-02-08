"""Step 1 — Data Source Selection.

Creates the knowledge base dataset and uploads / references the chosen
data source (file upload, Notion import, or web crawl).
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from src.steps.base import PipelineStep

logger = logging.getLogger(__name__)


class DataSourceStep(PipelineStep):
    """Select and prepare the data source for the knowledge base."""

    @property
    def name(self) -> str:
        return "Data Source Selection"

    def run(self, context: dict[str, Any]) -> dict[str, Any]:
        cfg = context["config"]["data_source"]
        ds_type = cfg["type"]
        dataset_name = context.get("dataset_name", "My Knowledge Base")

        self.logger.info("Data source type: %s", ds_type)

        # Create an empty dataset first
        dataset = self.client.create_empty_dataset(dataset_name)
        context["dataset_id"] = dataset["id"]
        context["dataset"] = dataset
        self.logger.info("Created dataset %s (id=%s)", dataset_name, dataset["id"])

        # Prepare file IDs for file-based sources
        if ds_type == "upload_file":
            file_ids = self._upload_files(cfg.get("files", []))
            context["file_ids"] = file_ids
            context["data_source"] = {
                "type": ds_type,
                "info_list": {
                    "data_source_type": ds_type,
                    "file_info_list": {"file_ids": file_ids},
                },
            }
        elif ds_type == "notion_import":
            notion_cfg = cfg.get("notion", {})
            context["data_source"] = {
                "type": ds_type,
                "info_list": {
                    "data_source_type": ds_type,
                    "notion_info_list": [
                        {
                            "workspace_id": notion_cfg.get("workspace_id", ""),
                            "pages": [
                                {"page_id": pid, "type": "page"}
                                for pid in notion_cfg.get("page_ids", [])
                            ],
                        }
                    ],
                },
            }
        elif ds_type == "website_crawl":
            web_cfg = cfg.get("website", {})
            context["data_source"] = {
                "type": ds_type,
                "info_list": {
                    "data_source_type": ds_type,
                    "website_info_list": {
                        "provider": web_cfg.get("provider", "firecrawl"),
                        "urls": web_cfg.get("urls", []),
                    },
                },
            }
        else:
            raise ValueError(f"Unknown data source type: {ds_type}")

        return context

    def _upload_files(self, file_paths: list[str]) -> list[str]:
        """Upload local files and return their server-side IDs."""
        file_ids: list[str] = []
        for fp in file_paths:
            path = Path(fp)
            if not path.exists():
                self.logger.warning("File not found, skipping: %s", fp)
                continue
            result = self.client.upload_file(path)
            file_ids.append(result["id"])
            self.logger.info("Uploaded %s → %s", path.name, result["id"])
        return file_ids
