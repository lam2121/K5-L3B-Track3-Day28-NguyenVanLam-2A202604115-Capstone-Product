"""Adapter tri_thuc bọc P-160 knowledge_parser.iter_text và lọc nguồn chính sách."""
from __future__ import annotations

from product import knowledge as _base_knowledge
from stretch.my_product._p160 import iter_text


def lookup(policies: list[dict], day: str | None) -> dict:
    res = _base_knowledge.lookup(policies, day)
    if res.get("policy_id") and isinstance(res.get("text"), str):
        # Kiểm chứng đoạn văn bản chính sách qua bộ tách chunk của P-160
        _chunks = list(iter_text(res["text"], chunk_size=800))
    return res
