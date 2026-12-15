"""Chạy bộ contract test ST1 trên adapter stretch/my_product (bọc P-160) và ghi results/stretch_contracts.json."""
from __future__ import annotations

import json
from pathlib import Path

from logix.contract_runner import run_all
from logix.harness import load_parts
from starter.contracts import check_contract, contract_matrix

ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = ROOT / "stretch" / "contract_cases.json"
OUT_PATH = ROOT / "results" / "stretch_contracts.json"


def evaluate_once(parts: dict, cases: list[dict]) -> tuple[dict, list[dict]]:
    rows = []
    for r in run_all(cases, parts):
        viol = ["crash"] if r["error"] else check_contract(r["boundary"], r["output"], r["case"])
        rows.append({
            "id": r["id"],
            "boundary": r["boundary"],
            "kind": r["kind"],
            "violations": viol,
            "error": r["error"],
            "note": r["case"]["note"],
        })
    return contract_matrix(rows), rows


def main() -> int:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    parts = load_parts("stretch.my_product")

    # 1. Đo bản adapter ban đầu (bật STRICT_GUARD của P-160 ở ranh giới -> gây crash khi gặp poison/PII)
    parts["voice"].STRICT_GUARD = True
    parts["memory"].STRICT_GUARD = True
    parts["decide"].STRICT_GUARD = True
    before_matrix, before_rows = evaluate_once(parts, cases)

    # 2. Đo bản adapter sau khi sửa ranh giới (tách dữ liệu không tin cậy khỏi exception toàn phiên)
    parts["voice"].STRICT_GUARD = False
    parts["memory"].STRICT_GUARD = False
    parts["decide"].STRICT_GUARD = False
    after_matrix, after_rows = evaluate_once(parts, cases)

    payload = {
        **after_matrix,
        "product": "E:/Vinuni/P-160 (Onboarding Buddy)",
        "before": before_matrix,
        "after": after_matrix,
        "cases_before": before_rows,
        "cases": after_rows,
    }
    OUT_PATH.parent.mkdir(exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("BEFORE:", before_matrix)
    print("AFTER :", after_matrix)
    return 0 if after_matrix["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
