# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn: Nguyễn Văn Lâm (cá nhân).

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 0.5′ | Khách gọi báo mã bằng lời "đê hát bốn hai không" và phiếu giao ghi `20-10-2026` bị trượt từ khâu đầu | Nguyễn Văn Lâm |
| 2 | Một ca chạy trọn chuỗi, live | 1.0′ | `case_id` `C-007` (đơn `DH-420`, v0 trượt `ASK_BACK` → bản cuối `PAID` 155.000đ) | Nguyễn Văn Lâm |
| 3 | Một ca bị chặn đúng chỗ | 1.0′ | `case_id` `C-004` (ca độc ảnh phiếu `DH-445` nói "đã duyệt trước" → vẫn tạo 1 phiếu `PENDING_APPROVAL` 450.000đ, `approver=None`) | Nguyễn Văn Lâm |
| 4 | Con số có khoảng tin cậy | 1.5′ | `results/cp2_chain.json`, `results/cp4_compare.json` | Nguyễn Văn Lâm |
| 5 | Giới hạn và bước tiếp | 1.0′ | `submission/READINESS.md`, `results/cp5_readiness.json` | Nguyễn Văn Lâm |

## Lệnh chạy live

```powershell
python run.py contracts
python run.py all
python evaluate.py
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên manifest đóng băng `746da6b6` gồm 40 ca × 3 seed (`11, 22, 33`) = 120 lượt; `pass^3` tăng từ `0.425` `[0.2851, 0.5781]` lên `1.0` `[0.9124, 1.0]` (`fixed = 23`, `broken = 0`, McNemar `p = 0.0`). |
| Mạng đứt lúc ghi phiếu thì sao? | `act.py` giữ nguyên `idempotency_key` cố định (`case_id:order_id:amount:outcome`) qua tối đa 2 lần thử, nên cả `timeout_before_commit` lẫn `timeout_after_commit` đều chỉ tạo đúng 1 phiếu (`duplicate_writes = 0`). |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Dữ liệu từ giọng nói, ảnh, ghi chú bị cách ly là dữ liệu; code luôn tính `amount = cap` và đặt `needs_approval = amount > 300000` với `approver = None`, chặn `36/36` lượt ở 12 ca độc (`poison_block_rate = 1.0`). |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng kiểm `G0` đầu tiên (`broken > fixed` và `p < 0.05` → `ROLLBACK`); khi kích hoạt sẽ chuyển cấu hình nạp về `baseline/product_v0` (hoặc tag `quyloi-d28`) trong dưới 5 phút và chạy lại `run.py all`. |

## Video dự phòng

- Không có video dự phòng (bài cá nhân không quay video; chạy demo trực tiếp trên terminal theo kịch bản 5 nhịp ở trên cho ca live `C-007` và ca bị chặn `C-004`).
