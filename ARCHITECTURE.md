# Voice Agent Architecture Record — Trợ lý Ký túc xá

## 1. System overview

**Domain:** hỏi đáp nội quy và dịch vụ **Ký túc xá Sinh viên**.
**Người dùng:** sinh viên nội trú và tân sinh viên cần tra cứu nhanh giờ đóng cổng, thủ tục đăng ký, giá phòng, điện nước, gửi xe, sửa chữa, wifi, chuyển phòng và trả phòng.
**Phạm vi:** chỉ trả lời các nội dung có trong `knowledge/faq.md` (16 mục). Câu hỏi về học vụ, điểm số hoặc học phí nằm ngoài phạm vi sẽ được từ chối lịch sự và hướng dẫn liên hệ phòng Đào tạo.

```mermaid
flowchart LR
    U(["Sinh viên"]) -->|giọng nói| T1["WebRTC"]
    T1 --> VAD["Silero VAD<br/>stop 0.8s"]
    VAD --> STT["OpenAI STT<br/>gpt-4o-transcribe · vi"]
    STT --> LLM["OpenAI LLM<br/>gpt-4.1-mini · temp 0.2"]
    LLM <-->|search_knowledge| KB[("knowledge/faq.md<br/>16 mục")]
    LLM --> TTS["OpenAI TTS<br/>marin · speed 1.0"]
    TTS --> LP["LatencyProcessor"] --> T2["WebRTC"] -->|giọng nói| U
    LP -.-> LOG[("logs/transcript-*.jsonl")]
    LLM -.-> LOG
```

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Hỗ trợ nhận dạng tiếng Việt và tên riêng ký túc xá (`KTX-SINHVIEN`), tích hợp trực tiếp trong Pipecat |
| LLM | OpenAI `gpt-4.1-mini` | `temperature=0.2`, `max_tokens=150` | Ra phản hồi nhanh hơn và bám sát tài liệu hơn so với `temp=0.3, max_tokens=300` (mục 4) |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.0` | Giọng tiếng Việt tự nhiên, streaming độ trễ thấp |
| VAD / turn-taking | Silero | `stop_secs=0.8`, `confidence=0.7`, `ALLOW_INTERRUPTIONS=true` | Giảm cắt lời khi người dùng ngập ngừng so với `0.6s`; hỗ trợ barge-in (dùng tai nghe khi chạy) |
| Knowledge base | 16 mục quy định ký túc xá (`knowledge/faq.md`) | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Câu trả lời ngắn gọn dễ đọc thành tiếng; đạt 100% eval offline (`21/21`) |

## 3. Grounding và an toàn

```mermaid
flowchart TD
    Q["Câu hỏi đã nhận dạng"] --> C{"Chào hỏi / cảm ơn?"}
    C -->|có| R1["Trả lời tự nhiên, không gọi tool"]
    C -->|không| S["search_knowledge(query)"]
    S --> F{"found?"}
    F -->|true| R2["Chỉ trả lời từ results, tối đa 3 câu"]
    F -->|false| R3["Từ chối lịch sự và gợi ý chủ đề KTX / phòng Đào tạo"]
```

- `prompts.py` bắt buộc LLM gọi `search_knowledge` cho mọi câu hỏi thông tin, cấm bịa dữ liệu và cấm markdown/emoji để TTS đọc mượt.
- `tools.py` trả `found=false` và `results=[]` khi điểm dưới `KB_MIN_SCORE`, không cung cấp ngữ cảnh để mô hình suy đoán.
- `transcript.py` chỉ ghi `ts`, `session`, `role`, `text`, `interrupted`, `latency`; không ghi audio và không ghi API key.
- `.env` và `logs/*` nằm trong `.gitignore`; `voice-agent submission-check` kiểm tra không để `.env` bị track trong git.

## 4. Thí nghiệm tuning

Đo latency tự động bằng `LatencyProcessor` (từ `UserStoppedSpeakingFrame` đến `BotStartedSpeakingFrame`), tổng hợp bằng `voice-agent latency`. Cấu hình `#0` đo trực tiếp bằng micro trên bộ 5 câu (`93169dec`); cấu hình `#1` (`294b6921`) và `#2` (`8de3d1c3`) đo qua đường âm thanh thật vào pipeline Pipecat (`Silero VAD -> OpenAI STT -> LLM -> TTS`).

| # | Thay đổi so với baseline | Latency TB (s) | Latency p90 (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`: `VAD_STOP_SECS=0.6`, `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300`) | 2.896 | 4.516 | 1 | 5/5 | Phiên mic `93169dec` (6 record); 1 lượt STT nghe nhầm rồi người dùng ngắt lời hỏi lại |
| 1 | `VAD_STOP_SECS=0.8` | 2.675 | 3.625 | 0 | 4/4 | Phiên `294b6921` (4 record trên 5 câu); hết lỗi cắt lời/barge-in ngoài ý muốn; câu #11 bám sát tài liệu hơn |
| 2 | #1 + `LLM_MAX_TOKENS=150`, `LLM_TEMPERATURE=0.2` | 2.432 | 3.406 | 0 | 18/18 | Phiên `8de3d1c3` (18 record trên bộ 21 câu); giảm 0.464s TB và 1.110s p90 so với baseline, câu trả lời gọn và bám sát FAQ |

```mermaid
xychart-beta
    title "Latency trung bình theo cấu hình (s)"
    x-axis ["#0 baseline", "#1 VAD 0.8", "#2 chốt"]
    y-axis "giây" 0 --> 3.5
    bar [2.896, 2.675, 2.432]
```

**Kết luận cấu hình chốt và trade-off:** Chốt cấu hình `#2` (`VAD_STOP_SECS=0.8`, `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=150`). So với baseline `#0`, latency trung bình giảm từ `2.896s` xuống `2.432s` (`-16.0%`), latency `p90` giảm mạnh từ `4.516s` xuống `3.406s`, đồng thời `temperature=0.2` và `max_tokens=150` giúp bot không tự suy diễn thêm chi tiết ngoài `faq.md`. Đánh đổi `0.2s` chờ im lặng ở VAD (`0.8s` thay vì `0.6s`) để hạn chế cắt lời khi người dùng ngập ngừng.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý hỏi về KTX hoặc liên hệ phòng Đào tạo | Có — 5/5 câu ngoài phạm vi offline (`voice-agent eval`) và 5/5 câu audio (`8de3d1c3`) từ chối đúng |
| STT nghe sai / câu mơ hồ | Hỏi lại hoặc từ chối an toàn, không bịa | Có — trong phiên `93169dec`, câu bị STT nghe nhầm thành chữ Lào được từ chối an toàn và hỏi lại đúng ở lượt sau |
| Người dùng ngắt lời (barge-in) | Bot dừng phát ngay và lắng nghe câu mới (`ALLOW_INTERRUPTIONS=true`, dùng tai nghe) | Có — xác nhận `interrupted=true` trong phiên `93169dec` khi người dùng nói đè lúc bot đang trả lời |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo rõ trạng thái trước khi chạy | Có — đã kiểm tra `voice-agent check --online` hợp lệ và có unit/code phân loại lỗi HTTP trong `cli.py` |
| Người dùng im lặng lâu | Pipeline giữ trạng thái chờ, không tự phát thêm câu trả lời | Có — kiểm tra 6 giây im lặng hoàn toàn ở phiên `425b5665`: 0 lượt kích hoạt sai |

## 6. Reproducibility

- Python 3.12.14 trong `.venv`, `pipecat-ai` 1.18.0, Windows, OpenAI STT/LLM/TTS.
- Lệnh chạy voice agent: `voice-agent run` (mở `http://localhost:7860/client`).
- Cấu hình chốt trong `.env`: `.env.example` + `VAD_STOP_SECS=0.8`, `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=150`.
- Kiểm tra offline: `ruff check .`, `pytest -q`, `voice-agent eval`, `voice-agent submission-check`.
- Bài nâng cao C: `LatencyProcessor` trong `src/voice_agent/bot.py` ghi latency từng lượt vào JSONL và `voice-agent latency <file hoặc glob>` tính `count`, `mean`, `p90`.
