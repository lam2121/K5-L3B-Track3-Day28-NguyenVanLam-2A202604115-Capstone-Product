"""Adapter anh_phieu bọc P-160 safety.redact cho raw_text OCR."""
from __future__ import annotations

from product import receipt as _base_receipt
from stretch.my_product._p160 import redact


def parse(blocks: list[dict]) -> dict:
    out = _base_receipt.parse(blocks)
    out["raw_text"] = [str(redact(line)) for line in out.get("raw_text", [])]
    return out
