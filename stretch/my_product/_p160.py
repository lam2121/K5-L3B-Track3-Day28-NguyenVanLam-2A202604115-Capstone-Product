"""Tiện ích nạp các module thật từ repo capstone P-160 (Onboarding Buddy)."""
from __future__ import annotations

import sys
from pathlib import Path

P160_ROOT = Path(r"E:\Vinuni\P-160")


def ensure_p160_on_path() -> Path:
    if not P160_ROOT.is_dir():
        raise FileNotFoundError(f"Không tìm thấy repo capstone P-160 tại {P160_ROOT}")
    root_str = str(P160_ROOT)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
    return P160_ROOT


ensure_p160_on_path()

from src.modules.buddy_agent.contracts import AgentError  # noqa: E402
from src.modules.buddy_agent.memory import history_value  # noqa: E402
from src.modules.buddy_agent.output_guard import OutputGuard  # noqa: E402
from src.modules.buddy_agent.policy_fastpath import canonical_query  # noqa: E402
from src.modules.buddy_agent.safety import check_text, digest, redact, suspicious  # noqa: E402
from src.modules.knowledge.services.knowledge_parser import iter_text  # noqa: E402

__all__ = [
    "AgentError",
    "OutputGuard",
    "P160_ROOT",
    "canonical_query",
    "check_text",
    "digest",
    "ensure_p160_on_path",
    "history_value",
    "iter_text",
    "redact",
    "suspicious",
]
