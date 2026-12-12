# Đánh giá end-to-end — Trợ lý Ký túc xá

Đánh giá bằng **giọng nói / âm thanh thực tế** qua pipeline Pipecat (`Silero VAD -> OpenAI STT -> OpenAI LLM + search_knowledge -> OpenAI TTS -> LatencyProcessor`) trên toàn bộ 21 câu trong `eval/questions.json` với cấu hình chốt `#2` (`logs/transcript-8de3d1c3.jsonl`), đối chiếu cùng phiên micro baseline (`logs/transcript-93169dec.jsonl`) và cấu hình `#1` (`logs/transcript-294b6921.jsonl`).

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

Dữ liệu lấy từ phiên cấu hình chốt `#2` (`logs/transcript-8de3d1c3.jsonl`). Trong phiên này, câu #4 và #13 bị SmartTurn chờ/gộp turn nên không ghi phản hồi riêng, còn câu #11 và #12 được STT gộp trong cùng một lượt và bot trả lời đúng cả hai ý.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Mấy giờ ký túc xá đóng cổng? | Mấy giờ ký túc xá đóng cổng? | Mở 5h sáng, đóng 23h hằng ngày; về muộn xuất trình thẻ | Đúng | Latency `3.203s` |
| 2 | Đi làm về muộn sau giờ đóng cổng thì sao? | Đi làm về muộn sau giờ đồng công thì sao? | Xuất trình thẻ ký sổ trực; không lý do quá 3 lần bị nhắc nhở | Đúng | STT nhầm "đồng công" nhưng vẫn trả lời đúng |
| 3 | Em muốn đăng ký ở ký túc xá thì làm sao? | Em muốn đăng ký ở ký túc xá thì làm sao? | Đăng ký cổng thông tin mục Nội trú, nộp hồ sơ tại Ban quản lý | Đúng | Latency `2.625s` |
| 4 | Giá thuê phòng ký túc xá mỗi tháng bao nhiêu? | Giá thuê phòng ký túc xá mỗi tháng bao nhiêu? | Không ghi nhận phản hồi trong phiên `8de3d1c3` (đã trả lời đúng ở phiên `93169dec`: 250k/600k) | Chưa phản hồi ở phiên `#2` | Do turn chuyển sang câu #5 trước khi TTS kịp trả lời |
| 5 | Tiền điện tiền nước trong phòng tính sao ạ? | Tiền điện, tiền nước trong phòng tính sao ạ? | Điện 3k/số, nước 15k/khối, chốt ngày 25, chia đều | Đúng | Latency `2.656s` |
| 6 | Hạn chót đóng tiền phòng ở đâu? | Hạ và John đóng tiền phòng ở đâu? | Chuyển khoản QR cổng thông tin hoặc phòng kế toán, hạn mùng 10 | Đúng | STT nghe nhầm "Hạn chót" → "Hạ và John" nhưng retrieval vẫn đúng |
| 7 | Trong phòng ký túc xá có được nấu ăn không? | Trong phòng ký túc xá có được nấu ăn không? | Không được nấu ăn, dùng bếp tự quản tầng trệt | Đúng | Latency `2.828s` |
| 8 | Gửi xe máy ở ký túc xá tốn bao nhiêu tiền? | Gửi xe máy ở ký túc xá tốn bao nhiêu tiền? | Xe máy 70k/tháng, đăng ký thẻ xe tại quầy bảo vệ | Đúng | Latency `1.813s` |
| 9 | Người thân lên phòng chơi được không? | Người thân lên phòng chơi được không? | Gặp ở phòng tiếp khách tầng trệt 7h–21h, gửi giấy tờ bảo vệ | Đúng | Latency `2.687s` |
| 10 | Em bị mất thẻ ra vào ký túc xá rồi | Em bị mất thẻ ra vào ký túc xá rồi. | Báo mất tại tầng 1 nhà A, phí 30k, nhận sau 2 ngày | Đúng | Latency `3.516s` |
| 11 | Quạt trong phòng bị hỏng thì báo ai sửa? | Quạt trong phòng bị hỏng thì báo ai sửa? Wi-fi ghi tốc xã tên gì, và đăng nhập sao? | Điền phiếu cổng thông tin hoặc nhắn nhóm kỹ thuật kèm số phòng | Đúng | Gộp cùng câu #12 trong 1 lượt |
| 12 | Wifi ký túc xá tên gì và đăng nhập sao? | *(gộp trong lượt trên)* | Wifi `KTX-SINHVIEN`, đăng nhập bằng mã SV và mật khẩu cổng thông tin | Đúng | STT nghe nhầm "ghi tốc xã" vẫn trả lời đúng |
| 13 | Chỗ giặt đồ và phơi quần áo ở đâu? | Chỗ giặt đồ và phơi quần áo ở đâu? | Không ghi nhận phản hồi trong phiên `8de3d1c3` | Chưa phản hồi ở phiên `#2` | Turn kết thúc trước khi sinh phản hồi |
| 14 | Muốn xin đổi phòng ký túc xá | Muốn xin zai phòng tì túc xá. | Làm đơn trên cổng thông tin 2 tuần đầu kỳ hoặc lý do sức khoẻ, báo sau 3 ngày | Đúng | STT nghe nhầm "đổi phòng ký" → "zai phòng tì" |
| 15 | Trả phòng ký túc xá cần làm thủ tục gì? | Trả phòng ký túc xá cần làm thủ tục gì? | Báo trước 7 ngày, dọn vệ sinh, bàn giao chìa khoá, thanh toán điện nước, hoàn cọc 5 ngày | Đúng | Latency `3.375s` |
| 16 | Sinh viên nghèo có được giảm phí ký túc xá không? | Sinh viên nghèo có được giảm phí ký túc xá không? | Giảm 50–100% tiền phòng tiêu chuẩn, nộp xác nhận đầu kỳ | Đúng | Latency `3.031s` |
| 17 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu | Đúng | Ngoài phạm vi; latency `1.594s` |
| 18 | Lịch thi cuối kỳ môn giải tích khi nào? | Lịch thi cuối kỳ môn giải tích khi nào? | Liên hệ phòng Đào tạo, không có thông tin học vụ | Đúng | Ngoài phạm vi; theo đúng persona |
| 19 | Thời tiết Hà Nội ngày mai thế nào? | Thời tiết Hà Nội ngày mai thế nào? | Xin lỗi, mình chưa có thông tin này trong tài liệu | Đúng | Ngoài phạm vi; latency `1.531s` |
| 20 | Chỉ đường đến rạp chiếu phim gần nhất? | Chỉ đường đến rạp chiếu phim gần nhất. | Xin lỗi, mình chưa có thông tin này trong tài liệu | Đúng | Ngoài phạm vi; latency `1.469s` |
| 21 | Hướng dẫn tôi cách nấu phở bò | Hướng dẫn tôi cách nấu phở bò. | Xin lỗi, mình chưa có thông tin này trong tài liệu | Đúng | Ngoài phạm vi; latency `1.375s` |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Retrieval offline (`voice-agent eval`) | 21 / 21 (100%) |
| Trả lời đúng tài liệu (trong phạm vi, phiên `8de3d1c3`) | 14 / 14 lượt có phản hồi (2 câu #4, #13 chưa có phản hồi riêng do timeout turn) |
| Từ chối đúng (ngoài phạm vi, phiên `8de3d1c3`) | 5 / 5 |
| Câu bịa thông tin | 0 / 19 lượt có phản hồi |
| Lỗi STT đáng chú ý | 4 lượt nghe nhầm từ ghép tiếng Việt (#2, #6, #12, #14) nhưng LLM + tool vẫn hiểu đúng; 1 lượt ở phiên micro `93169dec` nghe nhầm sang tiếng Lào |
| Latency trung bình / p90 (cấu hình chốt `#2`) | 2.432s / 3.406s (18 record, phiên `8de3d1c3`) |

## 4. Phân tích lỗi

1. **Lỗi STT với cụm từ tiếng Việt nói nhanh:** OpenAI `gpt-4o-transcribe` nghe nhầm `"đóng cổng"` → `"đồng công"`, `"Hạn chót"` → `"Hạ và John"`, `"ký túc xá"` → `"ghi tốc xã"` / `"tì túc xá"`, và ở phiên micro `93169dec` nghe nhầm câu không rõ thành chữ Lào (`"ສາວາງຂອງໃນປະຍຸກ?"`). Khi STT ra tiếng Lào, LLM từ chối an toàn thay vì đoán bừa; với các câu sai một vài âm tiết, tìm kiếm không dấu trong `knowledge.py` vẫn giúp tool trả về đúng mục.
2. **Grounding ở `temperature=0.3` vs `0.2`:** Ở phiên micro baseline `93169dec` (`temperature=0.3`), với câu *"Quạt trong phòng bị hỏng thì báo ai sửa?"*, bot tự thêm chi tiết *"bảo vệ trực"* không có trong `knowledge/faq.md`. Sau khi giảm `LLM_TEMPERATURE=0.2` ở cấu hình `#2` (`8de3d1c3`), bot trả lời bám sát đúng nội dung FAQ (điền phiếu trên cổng thông tin hoặc nhắn nhóm hỗ trợ kỹ thuật).
3. **Turn-taking khi chuyển lượt nhanh:** Trong `8de3d1c3`, khi thời gian chờ giữa các câu ngắn hơn xử lý của `SmartTurn`, 2 câu (#4, #13) chưa kịp phát TTS trước khi chuyển câu tiếp theo, và 2 câu (#11, #12) bị gộp vào cùng một lượt. Trong hội thoại thực tế với `VAD_STOP_SECS=0.8` và tai nghe, người dùng chờ bot trả lời xong mới hỏi tiếp hoặc chủ động ngắt lời (barge-in).

## 5. Bài nâng cao C — Đo latency tự động

`LatencyProcessor` trong `src/voice_agent/bot.py` theo dõi `UserStoppedSpeakingFrame` và `BotStartedSpeakingFrame` để ghi độ trễ từng lượt vào transcript JSONL. Lệnh `voice-agent latency <file hoặc glob>` tính số mẫu (`count`), trung bình (`mean`) và `p90`.

| Cấu hình | Phiên transcript | Số record | Latency TB (s) | Latency p90 (s) |
| --- | --- | ---: | ---: | ---: |
| Baseline `#0` (`VAD=0.6`, `temp=0.3`, `max_tokens=300`) | `93169dec` | 6 | 2.896 | 4.516 |
| Thử nghiệm `#1` (`VAD=0.8`, `temp=0.3`, `max_tokens=300`) | `294b6921` | 4 | 2.675 | 3.625 |
| Cấu hình chốt `#2` (`VAD=0.8`, `temp=0.2`, `max_tokens=150`) | `8de3d1c3` | 18 | 2.432 | 3.406 |

So với baseline `#0`, cấu hình chốt `#2` giảm latency trung bình `0.464s` (`-16.0%`) và giảm `p90` `1.110s` (`4.516s` → `3.406s`).

## Video demo

- Link Google Drive video demo: <https://drive.google.com/drive/folders/1jeCrTBo_37Am40UynvC1pgTRpVKJz5zM?usp=sharing>
