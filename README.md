# Day 26 — Multimodal 2: Voice Agent hỏi đáp

Track 3A / 3B · Voice model & agent

## Mục tiêu

Xây dựng một **voice agent hỏi đáp bằng tiếng Việt** chạy thời gian thực trên trình duyệt:

- nghe người dùng nói (STT), hiểu câu hỏi, trả lời bằng giọng nói (TTS);
- chỉ trả lời dựa trên **knowledge base** của bạn qua tool `search_knowledge` — không bịa;
- từ chối lịch sự khi câu hỏi nằm ngoài tài liệu;
- tinh chỉnh được giọng, model, độ trễ, ngắt lời bằng file `.env`, không cần sửa code.

Framework: [Pipecat](https://github.com/pipecat-ai/pipecat) (mã nguồn mở, Python). Lý do chọn và
so sánh với các lựa chọn khác: [`docs/01-framework-choice.md`](docs/01-framework-choice.md).

### Bức tranh tổng thể

```mermaid
flowchart LR
    MIC(["🎙️ Người dùng nói"]) --> VAD["⏱️ VAD<br/>đã nói xong chưa?"]
    VAD --> STT["📝 STT<br/>giọng nói → chữ"]
    STT --> LLM["🧠 LLM<br/>suy nghĩ + trả lời"]
    LLM --> TTS["🗣️ TTS<br/>chữ → giọng nói"]
    TTS --> SPK(["🔊 Người dùng nghe"])
    LLM <-->|"tool<br/>search_knowledge"| KB[("📚 knowledge/faq.md")]
    LLM -.->|"ghi lượt"| LOG[("logs/transcript-*.jsonl")]

    classDef io fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    classDef ai fill:#ede7f6,stroke:#5e35b1,color:#311b92
    classDef data fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class MIC,SPK io
    class VAD,STT,LLM,TTS ai
    class KB,LOG data
```

Âm thanh đi qua trình duyệt (WebRTC, `localhost:7860/client`) vào pipeline Pipecat. Bạn chỉ
cần sửa **`.env`** (tham số) và **`knowledge/faq.md`** (kiến thức).

### Một lượt hỏi đáp diễn ra thế nào

```mermaid
sequenceDiagram
    autonumber
    actor U as 🧑 Người dùng
    participant V as VAD
    participant S as STT
    participant L as LLM
    participant K as 📚 Knowledge base
    participant T as TTS

    U->>V: "Thư viện mở cửa mấy giờ?"
    Note over V: chờ im lặng VAD_STOP_SECS (0.6s)
    V->>S: đoạn âm thanh
    S->>L: "thư viện mở cửa mấy giờ"
    L->>K: search_knowledge("giờ mở cửa thư viện")
    K-->>L: found=true · "8h–21h các ngày trong tuần"
    L->>T: "Thư viện mở từ 8 giờ sáng đến 9 giờ tối."
    T-->>U: 🔊 phát giọng nói
    Note over U,T: Câu ngoài tài liệu → found=false → "Xin lỗi, mình chưa có thông tin này."
```

> Ví dụ đã điền đầy đủ (domain *Thư viện trường*) để tham khảo khi làm bài:
> [`docs/examples/`](docs/examples/README.md)

## 1. Cài đặt (≈ 5 phút)

Yêu cầu Python 3.11–3.14, trình duyệt Chrome/Edge có micro, và **một OpenAI API key**.

```bash
git clone https://github.com/VinUni-AI20k/K5-L3-Track3-Day26-Voice-Agent.git
cd K5-L3-Track3-Day26-Voice-Agent
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
cp .env.example .env
```

Mở `.env`, thay `OPENAI_API_KEY=sk-replace_me` bằng key thật. Các giá trị khác giữ mặc định.

Kiểm tra:

```bash
pytest -q                     # offline
voice-agent check --online    # validate .env + gọi thử API xác nhận key (không tốn token)
```

## 2. Chạy (≈ 1 phút)

```bash
voice-agent run
```

Mở <http://localhost:7860/client>, bấm **Connect**, cho phép micro và nói thử:
*"Voice agent là gì?"*, *"Làm sao để giảm độ trễ?"*, *"Giá vàng hôm nay bao nhiêu?"*.

Transcript mỗi phiên được ghi tại `logs/transcript-<session>.jsonl`. Log terminal in
`TTFB` của STT/LLM/TTS — dùng để điền bảng latency.

Lệnh offline hữu ích (không cần mic, không gọi API):

```bash
voice-agent ask "độ trễ là gì"     # xem tool search_knowledge trả gì
voice-agent eval                   # retrieval accuracy trên eval/questions.json
```

## 3. Tuỳ chỉnh bằng `.env`

| Nhóm | Biến | Ý nghĩa |
| --- | --- | --- |
| Agent | `AGENT_NAME`, `AGENT_PERSONA`, `AGENT_GREETING`, `AGENT_LANGUAGE` | Tên, tính cách, câu chào, ngôn ngữ |
| Kiến thức | `KNOWLEDGE_PATH`, `KB_TOP_K`, `KB_MIN_SCORE` | File tài liệu, số kết quả, ngưỡng "tìm thấy" |
| LLM | `LLM_PROVIDER` (`openai`/`anthropic`), `LLM_MODEL`, `LLM_BASE_URL`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS` | `LLM_BASE_URL` dùng cho endpoint tương thích OpenAI (Groq, OpenRouter, Ollama…) |
| STT | `STT_PROVIDER` (`openai`/`deepgram`), `STT_MODEL` | Nhận dạng giọng nói |
| TTS | `TTS_PROVIDER` (`openai`/`cartesia`), `TTS_MODEL`, `TTS_VOICE`, `TTS_SPEED`, `TTS_INSTRUCTIONS` | Giọng đọc |
| Turn-taking | `VAD_STOP_SECS`, `VAD_CONFIDENCE`, `ALLOW_INTERRUPTIONS` | Khi nào coi là nói xong, có cho ngắt lời không |

Cách chỉnh từng tham số và trade-off: [`docs/02-tuning.md`](docs/02-tuning.md).
Mọi giá trị được kiểm tra khi khởi động; sai sẽ báo lỗi rõ ràng thay vì chạy lỗi giữa chừng.

## 4. Cấu trúc repo

```text
src/voice_agent/
├── config.py      # đọc + validate .env (không import Pipecat)
├── knowledge.py   # parse knowledge/faq.md, tìm kiếm từ khoá có IDF, bỏ dấu tiếng Việt
├── tools.py       # tool search_knowledge cho function calling
├── prompts.py     # system prompt cho voice (ngắn, không markdown, bắt buộc grounding)
├── services.py    # factory STT / LLM / TTS / VAD theo provider
├── bot.py         # pipeline Pipecat + transcript
├── evaluation.py  # đánh giá retrieval offline
└── cli.py         # voice-agent check | ask | eval | run | submission-check
knowledge/faq.md   # tài liệu — bạn thay bằng domain của mình
eval/questions.json
ARCHITECTURE.md    # bạn hoàn thiện
docs/EVALUATION.md # bạn hoàn thiện
```

## 5. Bài tập

Làm nhóm hoặc cá nhân. Fork repo, giữ nguyên tên repo.

```mermaid
flowchart LR
    A["① Chạy baseline<br/><i>voice-agent run</i>"] --> B["② Chọn domain<br/><i>knowledge/faq.md ≥ 15 mục</i>"]
    B --> C["③ Bộ đánh giá<br/><i>eval ≥ 15 câu · ≥ 80%</i>"]
    C --> D["④ Tuning<br/><i>≥ 3 cấu hình, đo latency</i>"]
    D --> E["⑤ Đánh giá bằng giọng<br/><i>docs/EVALUATION.md</i>"]
    E --> F{"voice-agent<br/>submission-check"}
    F -->|"✓ tất cả đạt"| G(["📦 Nộp: repo + video demo"])
    F -->|"✗ còn mục chưa đạt"| B
    E -.->|"cộng điểm"| H["⑥ Nâng cao<br/><i>docs/advanced/</i>"]

    classDef step fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    classDef gate fill:#fff3e0,stroke:#fb8c00,color:#e65100
    classDef done fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    class A,B,C,D,E step
    class F gate
    class G,H done
```

1. **Chạy baseline.** Cài đặt, chạy, hỏi 5 câu. Ghi lại vấn đề quan sát được.
2. **Chọn domain.** Thay `knowledge/faq.md` bằng tài liệu thật của một domain (quy chế học vụ,
   FAQ sản phẩm, hướng dẫn thủ tục…), **tối thiểu 15 mục**. Đổi `AGENT_NAME`,
   `AGENT_PERSONA`, `AGENT_GREETING` cho phù hợp.
3. **Bộ đánh giá.** Viết lại `eval/questions.json`: tối thiểu 15 câu, trong đó ít nhất 3 câu ngoài
   phạm vi (`"expect": null`). Diễn đạt khác với heading (đồng nghĩa, không dấu, văn nói).
   `voice-agent eval` phải đạt ≥ 80%.
4. **Tuning.** Thử ít nhất 3 cấu hình (VAD, model, voice, max tokens…). Đo latency và chất lượng,
   ghi vào `ARCHITECTURE.md` mục 4.
5. **Đánh giá end-to-end.** Hỏi bằng giọng nói đủ bộ câu hỏi, điền `docs/EVALUATION.md` từ
   transcript trong `logs/`.
6. **Nâng cao (chọn ≥ 1, cộng điểm).** Xem [`docs/advanced/`](docs/advanced/).

`pytest` và CI sẽ fail nếu knowledge base sai định dạng, eval không khớp KB, hoặc có key
trong repo. Đây là điều kiện tối thiểu, không phải toàn bộ điểm.

## 6. Nộp bài

```bash
ruff check . && pytest -q
voice-agent submission-check
```

`submission-check` kiểm tra: `ARCHITECTURE.md` và `docs/EVALUATION.md` không còn `TODO`,
KB ≥ 15 mục, eval ≥ 15 câu (≥ 3 ngoài phạm vi), retrieval ≥ 80%, `.env` không bị commit.

Nộp: link repo (CI xanh) + video demo 1–2 phút (màn hình + tiếng) gồm ít nhất một câu trả lời
đúng, một câu ngoài phạm vi bị từ chối và một lần ngắt lời bot.

**Không** commit `.env`, API key, file ghi âm. Transcript chỉ đưa trích đoạn vào `EVALUATION.md`.

## Tiêu chí chấm

| Thành phần | Trọng số |
| --- | ---: |
| Agent chạy được end-to-end, demo đủ 3 tình huống | 25% |
| Grounding: trả lời đúng tài liệu, từ chối ngoài phạm vi, không bịa | 25% |
| Tuning có số liệu: ≥ 3 cấu hình, latency đo thực tế, kết luận có lý do | 20% |
| `ARCHITECTURE.md` + `EVALUATION.md` đầy đủ, khớp với code | 15% |
| Chất lượng repo: test/CI xanh, không lộ secret, commit rõ ràng | 15% |
| Bài nâng cao | +10% |

## Xử lý sự cố

| Triệu chứng | Cách xử lý |
| --- | --- |
| `voice-agent check --online` báo thiếu key / bị từ chối | Sửa `.env`, không để `sk-replace_me`; kiểm tra key còn credit |
| Trang mở được nhưng không nghe thấy gì | Cho phép micro; dùng `localhost` (không dùng IP) vì WebRTC cần secure context |
| Bot cắt lời khi bạn ngập ngừng | Tăng `VAD_STOP_SECS` (0.8–1.0) |
| Bot tự ngắt vì nghe tiếng loa của chính nó | Dùng tai nghe, hoặc `ALLOW_INTERRUPTIONS=false` |
| Bot nói "chưa có thông tin" với câu có trong tài liệu | `voice-agent ask "<câu>"` để xem điểm; hạ `KB_MIN_SCORE` hoặc thêm từ khoá vào heading |
| Lỗi 401 / 429 | Key sai hoặc hết quota |
| Cài `onnxruntime` lỗi | Dùng Python 3.11–3.13 |

## Video demo

- Link Google Drive video demo: <https://drive.google.com/drive/folders/1jeCrTBo_37Am40UynvC1pgTRpVKJz5zM?usp=sharing>
