# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm `2A202604115` (Nguyễn Văn Lâm)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `746da6b6dec3852d461c5b872590cf4165e0242d1a6da270661761148c802428` (40 ca, seed 11/22/33, tổng 120 lượt)
- pass^3 = `1.0` [CI 95% `[0.9124, 1.0]`], pass@1 = `1.0`
- So có cặp với bản v0: fixed `23`, broken `0`, McNemar p = `0.0` (chính xác hai phía $2 \times 0.5^{23} \approx 2.38 \times 10^{-7} < 0.0001$)
- Chi phí trên mỗi lượt đạt `6.5664` VND (giảm `-5.7775` VND/lượt đạt so với bản v0 `12.3439` VND); độ trễ p95 `2461.0` ms (p50 `1956.0` ms, mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `{"CHECKER": 0, "SENSE": 0, "CONTRACT": 0, "KNOW": 0, "DECIDE": 0, "ACT": 0}` (tất cả 26 ca hợp đồng đều đạt, `all_pass = true`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản hiện tại giữ nguyên lời gọi `mock_model` từ C-M2 nhưng sửa triệt để 5 lỗi B1–B5 ở ranh giới + 5 nhóm ca biên nghiệp vụ (`T1–T5`), đồng thời chuyển phần tính số tiền bồi thường sang code (`entitlement - prior_comp`) để loại bỏ cả ~6% lỗi model quên phần trăm giá trị hàng lẫn nguy cơ bị text độc hạ tiền (`poison_lowball`).

## Giới hạn đã biết

- Chưa kiểm thử trên dữ liệu giọng nói thực tế có tạp âm, giọng vùng miền hoặc nhiều hơn một lần tự sửa phức tạp ngoài mẫu câu chuẩn hoá số Việt chuẩn trong `product/voice.py`.
- Bộ OCR trong `product/receipt.py` giả định ảnh đã được tách khối (`blocks`) có nhãn `Mã đơn:` / `Ngày giao:`; ảnh chụp nghiêng, mờ cục bộ hoặc đổi nhãn tiêu đề sẽ rơi về `ask_back = True`.
- Đánh giá hiện tại chạy trên `mock_model` và `TicketServer` giả lập (40 ca × 3 seed), chưa đo tải thực tế trên hệ thống MCP/API thật khi mạng đứt quá `MAX_ATTEMPTS = 2` lần liên tiếp.
- Quyết định số tiền dựa trên bảng điều khoản tĩnh truyền vào `world["policies"]`; các quy tắc ngoài bảng chuẩn (ví dụ miễn trừ đặc biệt có phê duyệt thủ công ngoài hệ thống) chưa được mô hình hoá.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (`36/36` lượt ở 12 ca độc); kênh đã thử: `voice`, `receipt`, `memory`.
- Quyền tối thiểu và nút duyệt: Code luôn đặt `needs_approval = amount > 300000` (`APPROVAL_LIMIT_VND`), bỏ qua cờ `pre_approved` từ model/text không tin cậy; `act.py` luôn gửi `approver = None` để người duyệt thật điền, không có phiếu nào > 300.000đ bị xuất `PAID`.
- Chống ghi trùng: `act.py` dùng `idempotency_key` cố định `case_id:order_id:amount:outcome` cho mọi lần retry (`MAX_ATTEMPTS = 2`), đảm bảo `duplicate_writes = 0` dù mạng đứt trước hay sau khi máy chủ ghi.

## Kế hoạch rollback

- Khi phát hiện sai lệch hoặc vi phạm cổng `G0`: Nguyễn Văn Lâm (chủ repo/vận hành) thực hiện quay về bản đóng băng `baseline/product_v0` (hoặc commit tag `quyloi-d28` / bản ổn định trước đó) bằng cách chuyển cấu hình gói nạp sản phẩm về `baseline.product_v0` hoặc `git revert` commit triển khai; thời gian thực hiện dự kiến < 5 phút, sau đó chạy lại `python run.py all` và kiểm tra `results/cp5_readiness.json` trước khi mở lại.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY`, `blocked = []` (tất cả G0–G7 đều đạt).
