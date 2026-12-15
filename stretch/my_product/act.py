"""Adapter act bọc P-160 safety.digest cho idempotency_key ổn định."""
from __future__ import annotations

from product import act as _base_act
from stretch.my_product._p160 import digest


def idempotency_key(case_id: str, decision: dict) -> str:
    return digest([case_id, decision["order_id"], decision["amount"], decision["outcome"]])[:24]


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    orig = _base_act.idempotency_key
    _base_act.idempotency_key = idempotency_key
    try:
        return _base_act.execute(case_id=case_id, decision=decision, server=server)
    finally:
        _base_act.idempotency_key = orig
