# Voice Agent Architecture Record — Trợ lý Ký túc xá

## 1. System overview

**Domain:** hỏi đáp nội quy và dịch vụ **Ký túc xá Sinh viên**.
**Người dùng:** sinh viên nội trú và tân sinh viên cần tra cứu nhanh giờ đóng cổng, thủ tục đăng ký, giá phòng, điện nước, gửi xe, sửa chữa, wifi, chuyển phòng và trả phòng.
**Phạm vi:** chỉ trả lời các nội dung có trong `knowledge/faq.md` (16 mục). Câu hỏi về học vụ, điểm số hoặc học phí nằm ngoài phạm vi sẽ được từ chối lịch sự và hướng dẫn liên hệ phòng Đào tạo.

```mermaid
flowchart LR
    U(["Sinh viên"]) -->|giọng nói| T1["WebRTC"]
    T1 --> VAD["Silero VAD<br/>stop 0.6s"]
    VAD --> STT["OpenAI STT<br/>gpt-4o-transcribe · vi"]
    STT --> LLM["OpenAI LLM<br/>gpt-4.1-mini · temp 0.3"]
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
| LLM | OpenAI `gpt-4.1-mini` | `temperature=0.3`, `max_tokens=300` (mặc định; sẽ tinh chỉnh ở mục 4) | Phản hồi nhanh, hỗ trợ function calling ổn định |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.0` | Giọng tiếng Việt tự nhiên, streaming độ trễ thấp |
| VAD / turn-taking | Silero | `stop_secs=0.6`, `confidence=0.7`, `ALLOW_INTERRUPTIONS=true` | Cấu hình baseline cho hội thoại tự nhiên, hỗ trợ ngắt lời (dùng tai nghe khi chạy) |
| Knowledge base | 16 mục quy định ký túc xá (`knowledge/faq.md`) | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Câu trả lời ngắn gọn dễ đọc thành tiếng; đạt 100% eval offline (21/21) |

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

Đo latency tự động bằng `LatencyProcessor` (từ `UserStoppedSpeakingFrame` đến `BotStartedSpeakingFrame`), tổng hợp bằng `voice-agent latency logs/transcript-*.jsonl`. Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Latency p90 (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`: `VAD_STOP_SECS=0.6`, `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300`) | TODO | TODO | TODO | TODO | TODO |
| 1 | `VAD_STOP_SECS=0.8` | TODO | TODO | TODO | TODO | TODO |
| 2 | #1 + `LLM_MAX_TOKENS=150`, `LLM_TEMPERATURE=0.2` | TODO | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO (cập nhật sau khi đo trực tiếp qua mic).

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý hỏi về KTX hoặc liên hệ phòng Đào tạo | Đã kiểm tra offline 5/5 câu (`voice-agent eval`); voice TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn để xác nhận ý người dùng | TODO (kiểm tra qua mic) |
| Người dùng ngắt lời (barge-in) | Bot dừng phát ngay và lắng nghe câu mới (`ALLOW_INTERRUPTIONS=true`, dùng tai nghe) | TODO (kiểm tra qua mic + video demo) |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo rõ trạng thái trước khi chạy | Đã cài đặt phân loại lỗi trong `cli.py` (`ping_provider`) |
| Người dùng im lặng lâu | Pipeline giữ trạng thái chờ, không tự phát thêm câu trả lời | TODO (kiểm tra qua mic) |

## 6. Reproducibility

- Python 3.11–3.13 (hoặc môi trường `.venv` cài `pip install -e ".[dev]"`), `pipecat-ai`, chạy local trên `http://localhost:7860/client`.
- Lệnh chạy voice agent: `voice-agent run`
- Kiểm tra offline: `ruff check .`, `pytest -q`, `voice-agent eval`, `voice-agent submission-check`
- Bài nâng cao C: `LatencyProcessor` trong `src/voice_agent/bot.py` ghi latency từng lượt vào JSONL và `voice-agent latency <file hoặc glob>` tính `count`, `mean`, `p90`.
