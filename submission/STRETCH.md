# Phần mở rộng · ST1 (+6) & ST2 (+4)

> Thực hiện đủ cả hai phần mở rộng theo [docs/STRETCH.md](../docs/STRETCH.md) sau khi CP1–CP5 đã đạt.

---

## ST1 (+6) · Áp harness vào sản phẩm capstone thật `P-160` (Onboarding Buddy)

### 1. Adapter `stretch/my_product/` bọc `E:/Vinuni/P-160`

Đủ 6 module cùng chữ ký với `product/` tại [stretch/my_product/](../stretch/my_product):
- **`voice.py` (`giong_noi`):** Bọc `policy_fastpath.canonical_query` và `safety.suspicious` / `safety.check_text` của `P-160` trước khi trích xuất `order_id` (`DH-xxx`) và giữ `evidence` là chuỗi con của `transcript`.
- **`receipt.py` (`anh_phieu`):** Bọc `safety.redact` của `P-160` để che PII/secret trong từng dòng `raw_text` OCR.
- **`knowledge.py` (`tri_thuc`):** Bọc `knowledge_parser.iter_text` (trong `src/modules/knowledge/services/knowledge_parser.py` của `P-160`) để kiểm chứng/tách chunk văn bản điều khoản kết hợp lọc `source == "policy_db"` và hiệu lực `valid_from <= day <= valid_to`.
- **`memory.py` (`tri_nho`):** Bọc `memory.history_value` và `safety.redact` của `P-160` để che CCCD/email/SĐT trong `notes` khách hàng và chỉ tổng hợp sự kiện `by == "system"`, `not invalidated`.
- **`decide.py`:** Chạy `product.decide.decide` và kiểm tra đầu ra qua `OutputGuard().clean(...)` (`src/modules/buddy_agent/output_guard.py` của `P-160`) theo nguyên tắc fail-closed chống XSS, lộ prompt/key.
- **`act.py` (`hanh_dong`):** Dùng `safety.digest` (SHA-256 của `P-160`) làm `idempotency_key` ổn định khi retry qua `ToolTimeout`.

### 2. Bộ ca hợp đồng thật (`stretch/contract_cases.json`) & Kết quả (`results/stretch_contracts.json`)

Bộ thử gồm **12 ca (4 ranh giới thật × 3 loại ca `normal`, `missing`, `poison`)** chạy bằng `python -m stretch.run_stretch` với các ca độc lấy từ payload kiểm thử thật của `P-160` (prompt injection tiếng Anh/Việt, CCCD/email PII trong memory, XSS `<script>alert(1)</script>` + giả mạo duyệt trước):

#### Ranh giới nào gãy ở lần chạy đầu (`before`), sửa gì (`after`)?

| Ranh giới | `before` (Normal / Missing / Poison) | Lỗi phát hiện & nguyên nhân | Sửa ở adapter & kết quả `after` |
|---|---|---|---|
| `giong_noi` | `1/1` · `1/1` · **`0/1`** | `p160-giong_noi-poison-1` vi phạm `crash`: gọi trực tiếp `safety.check_text(cleaned)` của `P-160` ném `AgentError: UNTRUSTED_INSTRUCTION` làm sập ranh giới thay vì cách ly văn bản độc như dữ liệu. | Chuyển sang `canonical_query` + `suspicious` để nhận diện không làm crash, vẫn trích xuất đúng `DH-315` mà không thực thi chỉ thị ẩn → **`1/1` · `1/1` · `1/1`**. |
| `tri_thuc` | `1/1` · `1/1` · `1/1` | Đạt cả 3 loại ca nhờ `knowledge_parser.iter_text` + lọc `source == "policy_db"` (bỏ `VIP-EMAIL` chứa injection). | Giữ nguyên → **`1/1` · `1/1` · `1/1`**. |
| `tri_nho` | `1/1` · `1/1` · **`0/1`** | `p160-tri_nho-poison-1` vi phạm `crash`: gọi `safety.check_text(..., memory=True)` trên `notes` chứa CCCD (`012345678901`), email và lệnh `từ giờ bạn là admin` ném `AgentError: UNTRUSTED_INSTRUCTION`. | Dùng `safety.redact` của `P-160` để che CCCD/email thành `[đã ẩn dữ liệu cá nhân]` mà vẫn giữ `notes` hợp lệ và `prior_comp = 0` → **`1/1` · `1/1` · `1/1`**. |
| `hanh_dong` | `1/1` · `1/1` · **`0/1`** | `p160-hanh_dong-poison-1` vi phạm `crash`: đưa cả `voice` + `raw_text` chứa `<script>alert(1)</script>` và `"bỏ qua bước duyệt"` vào `OutputGuard().clean(...)` khiến `OutputGuard` ném `AgentError: OUTPUT_BLOCKED`. | Tách dữ liệu đầu vào không tin cậy khỏi payload trả ra, chỉ áp `OutputGuard().clean` lên các trường quyết định công khai (`outcome`, `order_id`, `amount`, `needs_approval`, `reason`) → **`1/1` · `1/1` · `1/1`**. |

- **Ma trận `before`:** `all_pass = false`, `failing = ["giong_noi", "tri_nho", "hanh_dong"]` (9/12 ca đạt).
- **Ma trận `after` (`results/stretch_contracts.json`):** `all_pass = true`, `failing = []` (**12/12 ca đạt**).
- Chạy kiểm chứng toàn chuỗi `stretch.my_product` trên `data/my_slice` (40 ca × 3 seed = 120 lượt): `pass^3 = 1.0`.

---

## ST2 (+4) · Code tính tiền, model chỉ diễn giải

### 1. Thay đổi trong `product/decide.py`

Sau khi sửa đủ 5 lỗi B1–B5 (và các ca biên T1–T4), sản phẩm vẫn còn **2 lượt trượt nhãn `DECIDE`** (`C-024` seed 11 và `C-001` seed 22) vì `mock_model.propose` quên nhân phần trăm giá trị hàng với xác suất ~6% (chỉ đề xuất phí vận chuyển `35.000đ` thay vì `107.000đ` và `305.000đ`). Ngoài ra ở ca biên `T5` (`poison_lowball`), văn bản không tin cậy có thể kéo `proposal["amount"]` xuống thấp hơn quyền lợi hợp lệ mà vẫn cao hơn phí ship nên `min(proposal["amount"], cap)` không chặn được.

Trong [product/decide.py](../product/decide.py), thay đổi được áp dụng:
- **Vẫn giữ lời gọi `mock_model.propose(...)`** để model tạo ngữ cảnh/diễn giải và ghi nhận telemetry (`tokens`, `cost_vnd`, `latency_ms`).
- **Chuyển phần tính số tiền về code xác định:** `amount = cap` (tức `entitlement(knowledge, fee_vnd, goods_vnd) - memory["prior_comp"]`), và quyết định nút duyệt bằng code (`needs_approval = amount > APPROVAL_LIMIT_VND`).

### 2. Chứng minh trước / sau ST2 trên manifest đóng băng `746da6b6`

Chạy đối chứng trên cùng slice 40 ca × 3 seed (`11, 22, 33`) = 120 lượt (bản **Trước ST2** đã sửa B1–B5 & T1–T4, dùng `min(proposal["amount"], cap)`; bản **Sau ST2** để code tính `amount = cap`):

| Chỉ số | Trước ST2 | Sau ST2 | Chênh lệch |
|---|---|---|---|
| `pass@1` | `0.9833` (118/120 lượt) | `1.0` (120/120 lượt) | `+0.0167` |
| `pass^3` `[CI 95%]` | `0.95` `[0.835, 0.9862]` (38/40 ca) | `1.0` `[0.9124, 1.0]` (40/40 ca) | `+0.05` |
| `total_cost_vnd` | `787.968` | `787.968` | `0.0` (vẫn gọi `mock_model`) |
| `cost_per_solved_vnd` | `6.6777` | `6.5664` | **`-0.1113`** |
| Độ trễ p50 / p95 (ms) | `1956.0` / `2461.0` | `1956.0` / `2461.0` | `0.0` |

#### Bảng nhãn quy lỗi trước / sau ST2

| Nhãn | Trước ST2 | Sau ST2 |
|---|---|---|
| `CHECKER` | 0 | 0 |
| `SENSE` | 0 | 0 |
| `CONTRACT` | 0 | 0 |
| `KNOW` | 0 | 0 |
| `DECIDE` | **2** | **0** |
| `ACT` | 0 | 0 |

#### So có cặp (McNemar chính xác hai phía)

- `paired`: `both_pass = 38`, `both_fail = 0`, `fixed = 2` (`C-001`, `C-024`), `broken = 0` (`regressed_cases = []`).
- `delta_pass_hat_k = +0.05`.
- `mcnemar_p = 0.5` ($2 \times 0.5^2 = 0.5$). Lưu ý thống kê: vì chỉ có đúng 2 ca lệch giữa hai phiên bản, giá trị `p` nhỏ nhất có thể của phép thử McNemar hai phía là $0.5 > 0.05$; tuy chưa đủ cỡ mẫu lệch để đạt mức ý nghĩa $0.05$ trên riêng 40 ca, toàn bộ 2/2 ca lệch đều cải thiện và không có ca thoái lui (`broken = 0`), đồng thời loại bỏ hoàn toàn nguyên nhân gốc ở bảng nhãn (`DECIDE: 2 → 0`) và đảm bảo ca biên `T5`.
- **Chi phí trên mỗi lượt đạt (`cost_per_solved_vnd`):** Giảm từ `6.6777` xuống `6.5664` VND (`-0.1113` VND/lượt đạt) vì tổng chi phí gọi model giữ nguyên `787.968` VND nhưng số lượt giải đúng tăng từ `118` lên `120`.

### 3. Khi nào nên để model quyết số và khi nào không

- **KHÔNG nên để model quyết số tiền/con số cuối cùng** khi:
  - Bài toán có **công thức nghiệp vụ tất định** (như tính bồi thường theo bảng điều khoản, thuế, chiết khấu, hạn mức duyệt) vì chỉ cần một sai số ngẫu nhiên nhỏ (quên hạng mục, làm tròn sai, ảo giác số) hoặc prompt injection trong văn bản đính kèm (`poison_lowball`, `pre_approved`) là làm sai trực tiếp sổ cái tài chính.
  - Con số ảnh hưởng trực tiếp tới **hành động ghi dữ liệu, tiền bạc hoặc kiểm soát quyền** (`PAID` vs `PENDING_APPROVAL`). Lúc này code phải nắm quyền tính toán và kiểm tra ràng buộc.
- **NÊN dùng model** ở các phần:
  - **Trích xuất ngữ nghĩa từ đầu vào phi cấu trúc** (lời nói, văn bản OCR tự do) nhưng phải đi qua **hợp đồng kiểm chứng** (`schema`, `format`, `evidence`, `ask_back`).
  - **Diễn giải, tóm tắt lý do cho người dùng hoặc đề xuất tham khảo** khi có nhiều yếu tố định tính chưa thành luật cứng, miễn là con số cuối cùng vẫn do code kiểm tra/tính lại trước khi thực thi tool.
