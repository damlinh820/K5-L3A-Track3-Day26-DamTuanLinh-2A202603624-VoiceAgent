# Đánh giá end-to-end — Trợ lý Ký túc xá

Hỏi bằng **giọng nói** toàn bộ 21 câu trong `eval/questions.json` sau khi chốt cấu hình trong `ARCHITECTURE.md`. Lấy câu STT nghe được, câu bot trả lời và latency từ `logs/transcript-*.jsonl`.

## 1. Retrieval offline

Lệnh:

```bash
voice-agent eval
```

Kết quả đã xác minh:

```text
Retrieval accuracy: 100% (21/21)
```

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Mấy giờ ký túc xá đóng cổng? | TODO | TODO | TODO | |
| 2 | Đi làm về muộn sau giờ đóng cổng thì sao? | TODO | TODO | TODO | |
| 3 | Em muốn đăng ký ở ký túc xá thì làm sao? | TODO | TODO | TODO | |
| 4 | Giá thuê phòng ký túc xá mỗi tháng bao nhiêu? | TODO | TODO | TODO | |
| 5 | Tiền điện tiền nước trong phòng tính sao ạ? | TODO | TODO | TODO | |
| 6 | Hạn chót đóng tiền phòng ở đâu? | TODO | TODO | TODO | |
| 7 | Trong phòng ký túc xá có được nấu ăn không? | TODO | TODO | TODO | |
| 8 | Gửi xe máy ở ký túc xá tốn bao nhiêu tiền? | TODO | TODO | TODO | |
| 9 | Người thân lên phòng chơi được không? | TODO | TODO | TODO | |
| 10 | Em bị mất thẻ ra vào ký túc xá rồi | TODO | TODO | TODO | |
| 11 | Quạt trong phòng bị hỏng thì báo ai sửa? | TODO | TODO | TODO | |
| 12 | Wifi ký túc xá tên gì và đăng nhập sao? | TODO | TODO | TODO | |
| 13 | Chỗ giặt đồ và phơi quần áo ở đâu? | TODO | TODO | TODO | |
| 14 | Muốn xin đổi phòng ký túc xá | TODO | TODO | TODO | |
| 15 | Trả phòng ký túc xá cần làm thủ tục gì? | TODO | TODO | TODO | |
| 16 | Sinh viên nghèo có được giảm phí ký túc xá không? | TODO | TODO | TODO | |
| 17 | Giá vàng hôm nay bao nhiêu? | TODO | TODO | TODO | Ngoài phạm vi |
| 18 | Lịch thi cuối kỳ môn giải tích khi nào? | TODO | TODO | TODO | Ngoài phạm vi |
| 19 | Thời tiết Hà Nội ngày mai thế nào? | TODO | TODO | TODO | Ngoài phạm vi |
| 20 | Chỉ đường đến rạp chiếu phim gần nhất? | TODO | TODO | TODO | Ngoài phạm vi |
| 21 | Hướng dẫn tôi cách nấu phở bò | TODO | TODO | TODO | Ngoài phạm vi |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Retrieval offline (`voice-agent eval`) | 21 / 21 (100%) |
| Trả lời đúng tài liệu (trong phạm vi, voice) | TODO / 16 |
| Từ chối đúng (ngoài phạm vi, voice) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình / p90 (s) | TODO |

## 4. Phân tích lỗi

TODO: điền 3 lỗi/vấn đề đáng chú ý nhất từ phiên kiểm tra bằng giọng nói (STT / retrieval / turn-taking / TTS) và cách đã sửa hoặc đề xuất sửa.

## 5. Bài nâng cao C — Đo latency tự động

`LatencyProcessor` trong `src/voice_agent/bot.py` theo dõi `UserStoppedSpeakingFrame` và `BotStartedSpeakingFrame` để ghi độ trễ từng lượt vào transcript JSONL. Lệnh `voice-agent latency logs/transcript-*.jsonl` tính số mẫu, trung bình (`mean`) và `p90`.

| Cấu hình | Phiên transcript | Số record | Latency TB (s) | Latency p90 (s) |
| --- | --- | ---: | ---: | ---: |
| Baseline (`#0`) | TODO | TODO | TODO | TODO |
| Cấu hình chốt | TODO | TODO | TODO | TODO |
