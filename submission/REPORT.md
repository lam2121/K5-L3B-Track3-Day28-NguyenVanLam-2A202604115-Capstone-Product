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
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | _(điền)_ | _(điền)_ |
| pass^3 [CI 95%] | _(điền)_ | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | _(điền)_ | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | _(điền)_ | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | _(điền)_ | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 33 | _(điền)_ | _(điền)_ |
| CONTRACT | 3 | _(điền)_ | _(điền)_ |
| KNOW | 12 | _(điền)_ | _(điền)_ |
| DECIDE | 16 | _(điền)_ | _(điền)_ |
| ACT | 3 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `SENSE` (`33 / 1 = 33.0`, cao nhất so với `KNOW = 12/2 = 6.0`, `DECIDE = 16/3 = 5.33`, `CONTRACT = 3/1 = 3.0`, `ACT = 3/1 = 3.0`). Nhóm có theo không, vì sao: Có, vì `SENSE` vừa có tỷ lệ lỗi/chi phí cao nhất vừa đứng đầu chuỗi dữ liệu (nếu không sửa `SENSE`, các lỗi `KNOW`/`DECIDE`/`ACT` phía sau ở những ca đọc sai mã đơn sẽ bị che khuất).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
