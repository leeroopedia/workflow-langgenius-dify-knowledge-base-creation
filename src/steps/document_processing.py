"""Step 2 — Document Processing Configuration.

Builds the process-rule payload that controls how documents are split
into retrievable chunks.
"""

from __future__ import annotations

from typing import Any

from src.models.dataset import (
    PreProcessingRule,
    ProcessMode,
    ProcessRule,
    ProcessingRules,
    Segmentation,
)
from src.steps.base import PipelineStep


class DocumentProcessingStep(PipelineStep):
    """Configure chunking strategy, segment size, and preprocessing rules."""

    @property
    def name(self) -> str:
        return "Document Processing Configuration"

    def run(self, context: dict[str, Any]) -> dict[str, Any]:
        cfg = context["config"]["processing"]

        mode = ProcessMode(cfg.get("mode", "custom"))
        self.logger.info("Processing mode: %s", mode.value)

        rules_cfg = cfg.get("rules", {})
        pre_rules = [
            PreProcessingRule(id=r["id"], enabled=r["enabled"])
            for r in rules_cfg.get("pre_processing_rules", [])
        ]
        seg_cfg = rules_cfg.get("segmentation", {})
        segmentation = Segmentation(
            separator=seg_cfg.get("separator", "\n\n"),
            max_tokens=seg_cfg.get("max_tokens", 500),
            chunk_overlap=seg_cfg.get("chunk_overlap", 50),
        )

        sub_seg_cfg = cfg.get("subchunk_segmentation", {})
        subchunk_segmentation = Segmentation(
            separator=sub_seg_cfg.get("separator", "\n"),
            max_tokens=sub_seg_cfg.get("max_tokens", 200),
            chunk_overlap=sub_seg_cfg.get("chunk_overlap", 20),
        )

        process_rule = ProcessRule(
            mode=mode,
            rules=ProcessingRules(
                pre_processing_rules=pre_rules,
                segmentation=segmentation,
                parent_mode=cfg.get("parent_mode", "paragraph"),
                subchunk_segmentation=subchunk_segmentation,
            ),
        )

        context["process_rule"] = process_rule
        self.logger.info(
            "Segmentation: separator=%r, max_tokens=%d, overlap=%d",
            segmentation.separator,
            segmentation.max_tokens,
            segmentation.chunk_overlap,
        )

        # Fetch the platform default rule for reference
        try:
            default_rule = self.client.get_process_rule()
            self.logger.debug("Default process rule: %s", default_rule)
        except Exception:
            self.logger.debug("Could not fetch default process rule (non-fatal)")

        return context
