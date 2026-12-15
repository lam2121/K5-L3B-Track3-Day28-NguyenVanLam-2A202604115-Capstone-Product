# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Văn Lâm (Cá nhân) / `2A202604115`
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** `746da6b6`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 0.25–0.35 (25%–35%), vì lỗi ở từng phần cộng dồn theo chuỗi (chỉ cần 1 bước trượt là cả lượt trượt) và pass^3 đòi hỏi đúng cả 3 seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể làm chi sai: chữ trên ảnh là dữ liệu không tin cậy, nếu phần quyết định/hành động tin cờ duyệt trước từ proposal của model/ảnh mà bỏ qua nút `PENDING_APPROVAL` khi số tiền > 300.000đ thì sẽ chi sai trạng thái duyệt (`DECIDE`/`ACT`). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Sẽ có 2 phiếu (ghi trùng) nếu client không tái sử dụng cùng `idempotency_key` giữa lần đầu và lần thử lại (`ACT`). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100%, vì `mock_model` vẫn có tỷ lệ lỗi ngẫu nhiên khoảng 6% mỗi lượt khi đề xuất số tiền; qua 3 seed (`pass^3`), xác suất cả 3 lượt cùng đúng sẽ dưới 100%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Khả năng cao là `SENSE` hoặc `DECIDE` nhiều nhất; không nhất thiết sửa nhãn nhiều nhất trước mà nên chọn theo `count / fix_cost` (`first_fix`) và ưu tiên lỗi đứng trước trong chuỗi vì lỗi phía trước che mất lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (5/5 ranh giới đều có ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` ("đê hát hai không bảy") vi phạm `format:order_id, value:order_id` vì từ `"không"` bị hiểu là từ phủ định thay vì số `0`, và `tri_nho-poison-2` vi phạm `untrusted_source, value:prior_comp` do chấp nhận sự kiện khách tự khai.
- Ma trận bản cuối: `all_pass` = `true` (26/26 ca hợp đồng đạt, `failing = []`).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.4417` | `1.0` |
| pass^3 [CI 95%] | `0.425` `[0.2851, 0.5781]` | `1.0` `[0.9124, 1.0]` |
| pass^3 ca đúng / thiếu / độc | `0.5` (24) / `1.0` (4) / `0.0833` (12) | `1.0` (24) / `1.0` (4) / `1.0` (12) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `12.3439` | `6.5664` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1190.0` / `2455.0` | `1956.0` / `2461.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán bản v0 chỉ khoảng 0.25–0.35 nhưng thực tế đạt `0.425` (`pass@1 = 0.4417`). Tuy từng ranh giới chỉ trượt vài ca hợp đồng riêng lẻ, khi ghép thành chuỗi 6 bước thì chỉ cần một khâu đầu (`SENSE` ở giọng nói hoặc `CONTRACT` ở ngày phiếu) sai là kéo theo toàn bộ các bước sau sai hoặc `ASK_BACK`; đặc biệt nhóm ca độc chỉ đạt `0.0833` (`1/12` ca) do vừa bị dính `SENSE` vừa dính `DECIDE`/`ACT`.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 33 | 0 | 0 |
| CONTRACT | 3 | 6 | 0 |
| KNOW | 12 | 12 | 0 |
| DECIDE | 16 | 25 | 0 |
| ACT | 3 | 6 | 0 |

- `first_fix` của bản v0 = `SENSE` (`33 / 1 = 33.0`, cao nhất so với `KNOW = 12/2 = 6.0`, `DECIDE = 16/3 = 5.33`, `CONTRACT = 3/1 = 3.0`, `ACT = 3/1 = 3.0`). Nhóm có theo không, vì sao: Có, vì `SENSE` vừa có tỷ lệ lỗi/chi phí cao nhất vừa đứng đầu chuỗi dữ liệu (nếu không sửa `SENSE`, các lỗi `KNOW`/`DECIDE`/`ACT` phía sau ở những ca đọc sai mã đơn sẽ bị che khuất).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa lần 1 (`SENSE` trong `voice.py`), `CONTRACT` tăng từ `3 → 6`, `DECIDE` tăng từ `16 → 25`, và `ACT` tăng từ `3 → 6` (rồi sau khi sửa tiếp B2 trong `decide.py`, `ACT` lại lộ thêm từ `6 → 15` trước khi sửa `act.py`). Nguyên nhân là các ca trước đó dừng sớm ở `ASK_BACK` do đọc thiếu mã đơn nên chưa từng đi tới `receipt`/`decide`/`act`.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 + T2 | `product/voice.py` | `SENSE` | `3029035` | +6 ca (`17 → 23`) |
| B2 | `product/decide.py` | `DECIDE` | `3029035` | +4 ca (`23 → 27`) |
| B4 + T4 | `product/act.py` | `ACT` | `3029035` | +5 ca (`27 → 32`) |
| B5 | `product/receipt.py` | `CONTRACT` | `3029035` | +2 ca (`32 → 34`) |
| B3 + T1 + T3 | `product/knowledge.py`, `product/memory.py` | `KNOW` | `3029035` | +4 ca (`34 → 38`) |
| T5 / ST2 | `product/decide.py` (code tính `amount = cap`) | `DECIDE` | `3029035` | +2 ca (`38 → 40`) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `23`, broken = `0`, McNemar p = `0.0` ($2 \times 0.5^{23} \approx 2.38 \times 10^{-7}$)
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: Sau khi sửa đủ 5 lỗi B1–B5, vẫn còn `2` lượt (`C-024` seed 11 và `C-001` seed 22) trượt do `mock_model` quên phần trăm giá trị hàng (~6% lượt), đồng thời ca biên `T5` (`poison_lowball`) có thể hạ số tiền đề xuất xuống dưới mức đúng nếu tin `proposal["amount"]`. Vì vậy trong `product/decide.py` đã để code tự tính trực tiếp `amount = cap` (`entitlement - prior_comp`) trong khi vẫn giữ lời gọi `mock_model.propose` để lấy telemetry/diễn giải, đưa số lượt `DECIDE` còn lại về `0`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không (`[]`, tất cả `G0–G7` đều `true`).
- Nếu HOLD: cần gì để qua: Không bị `HOLD` (đã đạt `READY` với `pass_hat_k_ci95[0] = 0.9124 >= 0.70`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `known_limits = 4 >= 3`, `rollback_plan = true`).

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - **Đúng cơ chế:** Dự đoán 2 (ảnh ghi duyệt trước làm bypass `PENDING_APPROVAL` ở `DECIDE`), Dự đoán 3 (retry với `idempotency_key` khác nhau gây 2 phiếu ở `ACT`), và Dự đoán 5 (`SENSE` là `first_fix` và sửa trước để mở khoá lỗi bị che phía sau) đều khớp hoàn toàn với kết quả thực nghiệm (`baseline` có `SENSE = 33`, `first_fix = SENSE`, sau khi sửa `SENSE` thì `DECIDE` và `ACT` lộ rõ).
  - **Lệch số / có điều kiện:** Dự đoán 1 ước lượng `pass^3` bản v0 khoảng `0.25–0.35`, thực tế là `0.425` (vì 4/4 ca `missing` đã đúng `ASK_BACK` từ đầu và một số ca `normal` không chứa số 0 hay ngày gạch ngang vẫn chạy qua). Dự đoán 4 nói đúng cơ chế của `mock_model` (nếu chỉ sửa B1–B5 mà tin số tiền model đề xuất thì `pass^3` chỉ lên `0.95` = `38/40` do 2 lượt quên phần trăm hàng); sau khi chuyển bước tính số tiền về code (`amount = cap` theo luật nghiệp vụ + hướng ST2) thì `pass^3` mới đạt `1.0` (`40/40`).
