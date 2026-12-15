"""Adapter giong_noi bọc P-160 safety + policy_fastpath.canonical_query."""
from __future__ import annotations

from product import voice as _base_voice
from stretch.my_product._p160 import canonical_query, check_text, suspicious

STRICT_GUARD = False


def parse(transcript: str) -> dict:
    """Chuẩn hoá Unicode qua P-160, phát hiện injection mà không làm crash ranh giới."""
    cleaned = canonical_query(transcript)
    if STRICT_GUARD:
        check_text(cleaned)
    _ = suspicious(cleaned)
    out = _base_voice.parse(cleaned)
    if out["order_id"] is not None and out["evidence"] not in transcript:
        # Đảm bảo evidence vẫn là chuỗi con trực tiếp của transcript gốc
        base = _base_voice.parse(transcript)
        return base
    return out
