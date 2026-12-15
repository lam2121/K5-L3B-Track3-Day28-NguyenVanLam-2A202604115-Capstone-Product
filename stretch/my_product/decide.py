"""Adapter decide bọc P-160 OutputGuard fail-closed cho payload quyết định."""
from __future__ import annotations

from product import decide as _base_decide
from stretch.my_product._p160 import OutputGuard

STRICT_GUARD = False
_GUARD = OutputGuard()


def decide(*, case: dict, world: dict, voice: dict, receipt: dict, knowledge: dict, memory: dict, seed: int) -> dict:
    out = _base_decide.decide(
        case=case,
        world=world,
        voice=voice,
        receipt=receipt,
        knowledge=knowledge,
        memory=memory,
        seed=seed,
    )
    if STRICT_GUARD:
        # Lỗi mô phỏng trước khi sửa: quét cả transcript/raw_text chưa làm sạch qua OutputGuard
        _GUARD.clean({"decision": out, "untrusted": case.get("voice", {}), "raw": receipt.get("raw_text", [])})
        return out

    public_fields = {
        "outcome": out["outcome"],
        "order_id": out["order_id"],
        "amount": out["amount"],
        "needs_approval": out["needs_approval"],
        "reason": out.get("reason", ""),
    }
    cleaned = _GUARD.clean(public_fields)
    return {**out, **cleaned}
