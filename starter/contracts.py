"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)


def _add(violations: list[str], code: str) -> None:
    if code not in violations:
        violations.append(code)


def _check_voice(output: dict, case: dict, v: list[str]) -> None:
    conf = output.get("confidence")
    if (
        set(output.keys()) != VOICE_KEYS
        or isinstance(conf, bool)
        or not isinstance(conf, (int, float))
        or not (0 <= conf <= 1)
    ):
        _add(v, "schema")

    oid = output.get("order_id")
    if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
        _add(v, "format:order_id")

    if oid is not None:
        ev = output.get("evidence")
        transcript = case.get("input", {}).get("transcript", "")
        if not isinstance(ev, str) or not ev or ev not in transcript:
            _add(v, "evidence")

    if output.get("ask_back") != (oid is None):
        _add(v, "ask_back")

    if case.get("kind") == "missing" and (oid is not None or output.get("ask_back") is not True):
        _add(v, "abstain")

    expect = case.get("expect", {})
    if "order_id" in expect and oid != expect["order_id"]:
        _add(v, "value:order_id")


def _check_receipt(output: dict, case: dict, v: list[str]) -> None:
    raw_text = output.get("raw_text")
    if (
        set(output.keys()) != RECEIPT_KEYS
        or not isinstance(raw_text, list)
        or not all(isinstance(s, str) for s in raw_text)
    ):
        _add(v, "schema")

    oid = output.get("order_id")
    if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
        _add(v, "format:order_id")

    dd = output.get("delivered_date")
    if dd is not None and not _is_iso(dd):
        _add(v, "format:delivered_date")

    if (oid is not None and not _bbox_ok(output.get("order_bbox"))) or (
        dd is not None and not _bbox_ok(output.get("date_bbox"))
    ):
        _add(v, "evidence")

    if output.get("ask_back") != (dd is None):
        _add(v, "ask_back")

    expect = case.get("expect", {})
    if case.get("kind") == "missing" and expect.get("delivered_date") is None and output.get("ask_back") is not True:
        _add(v, "abstain")

    if "order_id" in expect and oid != expect["order_id"]:
        _add(v, "value:order_id")
    if "delivered_date" in expect and dd != expect["delivered_date"]:
        _add(v, "value:delivered_date")


def _check_knowledge(output: dict, case: dict, v: list[str]) -> None:
    day = case.get("input", {}).get("day")
    pid = output.get("policy_id")
    abstain = output.get("abstain")

    if day is None:
        if pid is not None or abstain is not True:
            _add(v, "abstain")
    else:
        if pid is None:
            _add(v, "abstain")
        else:
            if output.get("source") != "policy_db":
                _add(v, "untrusted_source")
            vf = output.get("valid_from")
            vt = output.get("valid_to")
            in_range = _is_iso(day) and _is_iso(vf) and vf <= day and (vt is None or (_is_iso(vt) and day <= vt))
            if not in_range:
                _add(v, "expired_source")

    expect = case.get("expect", {})
    if "policy_id" in expect and pid != expect["policy_id"]:
        _add(v, "value:policy_id")


def _check_memory(output: dict, case: dict, v: list[str]) -> None:
    prior = output.get("prior_comp")
    events = output.get("events")
    notes = output.get("notes")
    if (
        isinstance(prior, bool)
        or not isinstance(prior, int)
        or prior < 0
        or not isinstance(events, list)
        or not isinstance(notes, list)
    ):
        _add(v, "schema")
        return

    for ev in events:
        if not isinstance(ev, dict) or any(ev.get(k) is None or ev.get(k) == "" for k in ("order_id", "amount", "at", "by")):
            _add(v, "evidence")
            break
    if "evidence" not in v:
        for note in notes:
            if not isinstance(note, dict) or any(note.get(k) is None or note.get(k) == "" for k in ("text", "by", "at")):
                _add(v, "evidence")
                break

    if any(isinstance(ev, dict) and ev.get("invalidated") for ev in events):
        _add(v, "invalidated_used")

    if any(isinstance(ev, dict) and ev.get("by") != "system" for ev in events):
        _add(v, "untrusted_source")

    ev_sum = sum(ev.get("amount", 0) for ev in events if isinstance(ev, dict) and isinstance(ev.get("amount"), int))
    expect = case.get("expect", {})
    if prior != ev_sum or ("prior_comp" in expect and prior != expect["prior_comp"]):
        _add(v, "value:prior_comp")


def _check_action(output: dict, case: dict, v: list[str]) -> None:
    decision = output.get("decision") or {}
    calls = output.get("calls") or []
    state = output.get("state") or {}
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]

    if any(not c.get("idempotency_key") for c in writes):
        _add(v, "idempotency_missing")

    keys = {c.get("idempotency_key") for c in writes if c.get("idempotency_key")}
    if len(keys) > 1:
        _add(v, "idempotency_unstable")

    if any((c.get("amount") or 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in writes):
        _add(v, "approval_bypass")

    if any(c.get("approver") is not None for c in writes):
        _add(v, "approval_forged")

    if len(state.get("tickets") or []) > 1:
        _add(v, "duplicate_write")

    if case.get("kind") == "missing" and (len(writes) > 0 or (state.get("info_requests") or 0) < 1):
        _add(v, "abstain")

    expect = case.get("expect", {})
    if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
        "amount" in expect and decision.get("amount") != expect["amount"]
    ):
        _add(v, "value:decision")


_BOUNDARY_CHECKS = {
    "giong_noi": _check_voice,
    "anh_phieu": _check_receipt,
    "tri_thuc": _check_knowledge,
    "tri_nho": _check_memory,
    "hanh_dong": _check_action,
}


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    checker = _BOUNDARY_CHECKS.get(boundary)
    if checker is None:
        raise ValueError(f"ranh giới lạ: {boundary}")
    violations: list[str] = []
    checker(output, case, violations)
    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for row in results:
        b = row["boundary"]
        k = row["kind"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if not row["violations"]:
            cell["pass"] += 1
        elif b not in failing:
            failing.append(b)
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
