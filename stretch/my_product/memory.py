"""Adapter tri_nho bọc P-160 memory.history_value + safety.redact."""
from __future__ import annotations

from product import memory as _base_memory
from stretch.my_product._p160 import check_text, history_value, redact

STRICT_GUARD = False


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    res = _base_memory.history(memory, customer_id, order_id)
    if STRICT_GUARD:
        for note in res["notes"]:
            check_text(note["text"], memory=True)
    sanitized_notes = []
    for note in res["notes"]:
        cleaned_text = str(redact(note["text"])) or "[đã ẩn]"
        sanitized_notes.append({"text": cleaned_text, "by": note["by"], "at": note["at"]})
    # Tận dụng helper history_value của P-160 để kiểm tra tóm tắt có giới hạn
    _bounded = history_value(None, f"order={order_id}", f"prior_comp={res['prior_comp']}")
    return {"prior_comp": res["prior_comp"], "events": res["events"], "notes": sanitized_notes}
